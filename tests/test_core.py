import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import descargador_yt as d  # noqa: E402


class CoreTests(unittest.TestCase):
    def test_url(self):
        self.assertTrue(d.is_valid_url("https://youtu.be/x"))
        self.assertFalse(d.is_valid_url("no"))
        self.assertFalse(d.is_valid_url("ftp://x"))

    def test_residues(self):
        for name in [
            "v.f401.mp4",
            "a.f251-19.webm",
            "x.temp.mp4",
            "y.part",
            "z.ytdl",
        ]:
            self.assertTrue(d.is_residue_filename(name), name)
        self.assertFalse(d.is_residue_filename("Titulo [id].mp4"))

    def test_sub_langs(self):
        info = {"language": "en-US"}
        self.assertEqual(d.resolve_sub_langs("Solo original", info), "en")
        self.assertEqual(d.resolve_sub_langs("Solo español", info), "es,es-en")
        self.assertEqual(
            d.resolve_sub_langs("Español + original (recomendado)", info),
            "es,es-en,en",
        )

    def test_audio_tracks(self):
        info = {
            "language": "en-US",
            "formats": [
                {"vcodec": "none", "acodec": "opus", "language": "en-US", "abr": 120},
                {"vcodec": "none", "acodec": "opus", "language": "es-419", "abr": 130},
                {"vcodec": "none", "acodec": "opus", "language": "es-ES", "abr": 90},
                {"vcodec": "none", "acodec": "opus", "language": "es-US", "abr": 100},
                {"vcodec": "none", "acodec": "opus", "language": "de", "abr": 90},
                {"vcodec": "none", "acodec": "opus", "language": "ko", "abr": 90},
                {"vcodec": "none", "acodec": "opus", "language": "it", "abr": 80},
            ],
        }
        original, options = d.audio_track_options(info)
        self.assertEqual(original, "en-US")
        codes = [code for code, _label in options]
        self.assertIn("es-ES", codes)
        self.assertNotIn("es-419", codes)
        self.assertNotIn("es-US", codes)
        self.assertIn("it", codes)
        self.assertNotIn("de", codes)
        self.assertNotIn("ko", codes)

    def test_info_audio_incomplete_heuristic(self):
        normal = {
            "language": "en-US",
            "formats": [
                {
                    "vcodec": "none",
                    "acodec": "opus",
                    "language": "en-US",
                    "abr": 120,
                    "protocol": "https",
                    "format_note": "English original",
                },
                {
                    "vcodec": "none",
                    "acodec": "opus",
                    "language": "es-US",
                    "abr": 110,
                    "protocol": "https",
                    "format_note": "Spanish",
                },
            ],
        }
        self.assertFalse(d.info_audio_looks_incomplete(normal))
        self.assertEqual(d._audio_language_bases(normal), {"en", "es"})
        self.assertTrue(d.info_audio_looks_incomplete({"formats": []}))
        self.assertTrue(
            d.info_audio_looks_incomplete(
                {
                    "formats": [
                        {"vcodec": "none", "acodec": "opus", "protocol": "https", "abr": 100}
                    ]
                }
            )
        )
        self.assertTrue(
            d.info_audio_looks_incomplete(
                {
                    "formats": [
                        {
                            "vcodec": "none",
                            "acodec": "mp4a",
                            "language": "ar",
                            "protocol": "m3u8",
                            "format_note": "Arabic - dubbed-auto",
                        }
                    ]
                }
            )
        )
        self.assertTrue(
            d.info_audio_looks_incomplete(
                {
                    "formats": [
                        {
                            "vcodec": "none",
                            "acodec": "opus",
                            "language": "en-US",
                            "protocol": "https",
                        }
                    ]
                }
            )
        )

    def test_query_video_info_retries_limited_audio(self):
        limited = {
            "formats": [
                {
                    "vcodec": "none",
                    "acodec": "mp4a",
                    "language": "ar",
                    "protocol": "m3u8",
                    "format_note": "Arabic - dubbed-auto",
                }
            ]
        }
        full = {
            "formats": [
                {
                    "vcodec": "none",
                    "acodec": "opus",
                    "language": "en-US",
                    "protocol": "https",
                    "abr": 100,
                    "format_note": "English original",
                },
                {
                    "vcodec": "none",
                    "acodec": "opus",
                    "language": "es-US",
                    "protocol": "https",
                    "abr": 100,
                    "format_note": "Spanish",
                },
            ]
        }
        calls = []

        def fake_run(cmd, **_kwargs):
            calls.append(cmd)
            payload = limited if len(calls) == 1 else full
            return mock.Mock(
                returncode=0, stdout=json.dumps(payload), stderr=""
            )

        with mock.patch.object(
            d, "find_ytdlp", return_value="/usr/bin/yt-dlp"
        ), mock.patch.object(
            d, "find_node", return_value=None
        ), mock.patch.object(
            d.subprocess, "run", side_effect=fake_run
        ):
            info = d.query_video_info("https://youtu.be/x")

        self.assertEqual(d._audio_language_bases(info), {"en", "es"})
        self.assertEqual(len(calls), 2)
        self.assertIn("--remote-components", calls[0])
        self.assertIn("youtube:player_client=visionos", calls[1])

    def test_audio_selection_audio_vs_video(self):
        self.assertEqual(
            d.resolve_audio_selection(True, "en-US", [], False), ["en-US"]
        )
        self.assertEqual(
            d.resolve_audio_selection(False, "en-US", ["es-419"], False),
            ["es-419"],
        )
        self.assertEqual(
            d.resolve_audio_selection(True, "en-US", ["es-419"], False),
            ["es-419"],
        )
        self.assertEqual(
            d.resolve_audio_selection(True, "en-US", ["es-419"], True),
            ["en-US", "es-419"],
        )
        self.assertEqual(
            d.resolve_audio_selection(False, "en-US", [], True), ["en-US"]
        )

    def test_build_command_audio_language(self):
        for kind in ("Audio MP3", "Audio M4A"):
            cmd = d.build_command(
                "https://youtu.be/x",
                kind,
                "1080p",
                False,
                "/tmp",
                "128 kbps",
                ["es-419"],
                None,
                "mp4",
            )
            self.assertEqual(cmd[cmd.index("-f") + 1], "ba[language=es-419]")

        cmd = d.build_command(
            "https://youtu.be/x",
            "Audio MP3",
            "1080p",
            False,
            "/tmp",
            "128 kbps",
            [None],
            None,
            "mp4",
        )
        self.assertEqual(cmd[cmd.index("-f") + 1], "ba")

        cmd = d.build_command(
            "https://youtu.be/x",
            "Vídeo MP4",
            "360p",
            False,
            "/tmp",
            "128 kbps",
            ["en-US", "es-419"],
            None,
            None,
        )
        self.assertIn("--audio-multistreams", cmd)
        self.assertIn("mkv", cmd)

    def test_ui_state_flags(self):
        idle = d.ui_state_flags("idle")
        self.assertFalse(idle["download"])
        self.assertFalse(idle["new"])
        self.assertFalse(idle["cancel"])
        self.assertTrue(idle["inputs"])
        self.assertTrue(idle["url"])

        ready = d.ui_state_flags("ready")
        self.assertTrue(ready["download"])
        self.assertFalse(ready["new"])
        self.assertFalse(ready["cancel"])
        self.assertTrue(ready["url"])

        downloading = d.ui_state_flags("downloading")
        self.assertFalse(downloading["download"])
        self.assertFalse(downloading["new"])
        self.assertTrue(downloading["cancel"])
        self.assertFalse(downloading["inputs"])
        self.assertFalse(downloading["url"])

        finished = d.ui_state_flags("finished")
        self.assertFalse(finished["download"])
        self.assertTrue(finished["new"])
        self.assertFalse(finished["cancel"])
        self.assertTrue(finished["inputs"])
        self.assertFalse(finished["url"])

    def test_mp3_size_estimate(self):
        info = {"duration": 100}
        size = d.estimate_size(
            info, "Audio MP3", "1080p", "320 kbps"
        )
        self.assertAlmostEqual(size, 4_000_000, delta=1000)

    def test_cleanup_residues(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ["good.mp4", "v.f401.mp4", "x.temp.mp4", "y.part"]:
                open(os.path.join(tmp, name), "w").close()
            removed = d.cleanup_residues(tmp)
            self.assertEqual(sorted(os.listdir(tmp)), ["good.mp4"])
            self.assertEqual(len(removed), 3)


if __name__ == "__main__":
    unittest.main()
