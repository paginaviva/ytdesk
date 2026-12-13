import os
import sys
import tempfile
import unittest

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
