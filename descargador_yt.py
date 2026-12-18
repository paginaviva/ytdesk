#!/usr/bin/env python3
"""YtDesk: descargador de YouTube con yt-dlp y GUI GTK3.

Solo usa la biblioteca estándar y PyGObject (gi), ya presentes en el sistema.
"""

import collections
import json
import logging
import os
import re
import shlex
import shutil
import signal
import subprocess
import tempfile
import threading
from logging.handlers import RotatingFileHandler
from urllib.parse import urlparse

import gi

gi.require_version("Gtk", "3.0")
from gi.repository import Gdk, GLib, Gtk, Pango  # noqa: E402

APP_NAME = "YtDesk"
APP_VERSION = "0.5.4"
APP_TITLE = "{} v{}".format(APP_NAME, APP_VERSION)
PROJECT_DIR = os.path.dirname(os.path.abspath(__file__))
ICON_NAME = "applications-multimedia"
DEFAULT_DIR = os.path.expanduser("~/Descargas/descargador-yt")
CONFIG_DIR = PROJECT_DIR
CONFIG_PATH = os.path.join(CONFIG_DIR, "config.json")
LEGACY_CONFIG_PATHS = [
    os.path.join(
        os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")),
        "ytdesk",
        "config.json",
    ),
    os.path.join(
        os.environ.get("XDG_CONFIG_HOME", os.path.expanduser("~/.config")),
        "descargador-yt",
        "config.json",
    ),
]
LOG_DIR = os.path.join(PROJECT_DIR, "logs")
LOG_PATH = os.path.join(LOG_DIR, "ytdesk.log")

logger = logging.getLogger("ytdesk")

TYPES = ["Vídeo MP4", "Audio M4A", "Audio MP3"]
RESOLUTIONS = {
    "Mejor disponible (4K/8K si existe)": None,
    "2160p (4K)": 2160,
    "1440p (2K)": 1440,
    "1080p": 1080,
    "720p": 720,
    "480p": 480,
    "360p": 360,
}
DEFAULT_RESOLUTION = "1080p"

MP3_QUALITIES = {
    "Máxima (VBR ~V0)": "0",
    "320 kbps": "320K",
    "256 kbps": "256K",
    "192 kbps": "192K",
    "128 kbps": "128K",
}
DEFAULT_MP3_QUALITY = "Máxima (VBR ~V0)"

SUBTITLE_OPTIONS = [
    "Español + original (recomendado)",
    "Solo español",
    "Solo original",
]
DEFAULT_SUBTITLES = SUBTITLE_OPTIONS[0]

LANGUAGE_NAMES = {
    "es": "Español",
    "en": "Inglés",
    "fr": "Francés",
    "de": "Alemán",
    "it": "Italiano",
    "pt": "Portugués",
    "nl": "Neerlandés",
    "ru": "Ruso",
    "ja": "Japonés",
    "ko": "Coreano",
    "zh": "Chino",
    "ar": "Árabe",
    "hi": "Hindi",
    "ca": "Catalán",
    "gl": "Gallego",
    "eu": "Euskera",
    "bn": "Bangla",
    "id": "Indonesio",
    "ml": "Malayalam",
    "pa": "Punjabi",
    "pl": "Polaco",
    "ta": "Tamil",
    "uk": "Ucraniano",
    "mr": "Maratí",
    "te": "Telugu",
    "gu": "Guyaratí",
    "kn": "Canaré",
}


def setup_logging():
    """Configura el log rotativo una sola vez."""
    if logger.handlers:
        return
    os.makedirs(LOG_DIR, exist_ok=True)
    handler = RotatingFileHandler(
        LOG_PATH, maxBytes=1_000_000, backupCount=3, encoding="utf-8"
    )
    handler.setFormatter(
        logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    )
    logger.addHandler(handler)
    logger.setLevel(logging.INFO)


def _tool_version(cmd):
    try:
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=10
        )
        return result.stdout.strip().splitlines()[0] if result.stdout.strip() else "?"
    except (OSError, subprocess.SubprocessError, IndexError):
        return "?"


def log_environment():
    logger.info("=== %s v%s ===", APP_NAME, APP_VERSION)
    ytdlp = find_ytdlp()
    if ytdlp:
        logger.info("yt-dlp %s (%s)", _tool_version([ytdlp, "--version"]), ytdlp)
    else:
        logger.error("yt-dlp no encontrado")
    ffmpeg = shutil.which("ffmpeg")
    logger.info("ffmpeg %s (%s)", _tool_version([ffmpeg, "-version"]) if ffmpeg else "NO", ffmpeg or "NO")
    node = find_node()
    logger.info("node %s (%s)", _tool_version([node, "--version"]) if node else "NO", node or "NO")


def find_ytdlp():
    candidates = [
        os.path.expanduser("~/.local/bin/yt-dlp"),
        shutil.which("yt-dlp"),
        "/usr/bin/yt-dlp",
    ]
    for path in candidates:
        if path and os.path.isfile(path) and os.access(path, os.X_OK):
            return path
    return None


def find_node():
    path = shutil.which("node")
    if path:
        return path
    nvm_root = os.path.expanduser("~/.nvm/versions/node")
    if os.path.isdir(nvm_root):
        for entry in sorted(os.listdir(nvm_root), reverse=True):
            candidate = os.path.join(nvm_root, entry, "bin", "node")
            if os.path.isfile(candidate) and os.access(candidate, os.X_OK):
                return candidate
    return None


def is_valid_url(text):
    try:
        parsed = urlparse(text.strip())
    except ValueError:
        return False
    return parsed.scheme in ("http", "https") and bool(parsed.netloc)


def resolve_dest_dir(path):
    """Descarta carpetas temporales o vacías y cae a la carpeta por defecto."""
    if not path:
        return DEFAULT_DIR
    try:
        real = os.path.realpath(path)
    except OSError:
        return DEFAULT_DIR
    tmp = os.path.realpath(tempfile.gettempdir())
    if real == tmp or real.startswith(tmp + os.sep):
        return DEFAULT_DIR
    return path


RESIDUE_RE = re.compile(r"\.f\d+(?:-\d+)?\.", re.IGNORECASE)


def is_residue_filename(name):
    lower = name.lower()
    if lower.endswith((".part", ".ytdl", ".temp")):
        return True
    if ".temp." in lower:
        return True
    return bool(RESIDUE_RE.search(name))


def cleanup_residues(dest_dir):
    """Elimina restos de descargas (fragmentos, .part, .temp, .ytdl)."""
    removed = []
    try:
        entries = os.listdir(dest_dir)
    except OSError:
        return removed
    for name in entries:
        path = os.path.join(dest_dir, name)
        if os.path.isfile(path) and is_residue_filename(name):
            try:
                os.remove(path)
                removed.append(name)
            except OSError:
                pass
    return removed


EXPECTED_EXT = {
    "Vídeo MP4": (".mp4", ".mkv"),
    "Audio M4A": (".m4a",),
    "Audio MP3": (".mp3",),
}

SUBTITLE_EXT = (".vtt", ".srt", ".ass", ".ssa", ".ttml", ".json3")


def subtitle_stream_count(path):
    ffprobe = shutil.which("ffprobe") or "ffprobe"
    try:
        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-select_streams",
                "s",
                "-show_entries",
                "stream=index",
                "-of",
                "csv=p=0",
                path,
            ],
            capture_output=True,
            text=True,
            timeout=30,
        )
    except (OSError, subprocess.SubprocessError):
        return 0
    return len([line for line in result.stdout.splitlines() if line.strip()])


def remove_sidecars(dest_dir, names):
    """Borra los subtítulos sueltos una vez incrustados en el vídeo."""
    removed = []
    for name in names:
        if name.lower().endswith(SUBTITLE_EXT):
            path = os.path.join(dest_dir, name)
            try:
                os.remove(path)
                removed.append(name)
            except OSError:
                pass
    return removed


def probe_media(path):
    """Devuelve el JSON de ffprobe (formato + streams) o None si es ilegible."""
    ffprobe = shutil.which("ffprobe") or "ffprobe"
    try:
        result = subprocess.run(
            [
                ffprobe,
                "-v",
                "error",
                "-print_format",
                "json",
                "-show_format",
                "-show_streams",
                path,
            ],
            capture_output=True,
            text=True,
            timeout=60,
        )
        if result.returncode != 0:
            return None
        return json.loads(result.stdout)
    except (OSError, subprocess.SubprocessError, ValueError):
        return None


def duration_tolerance(expected):
    return max(2.0, abs(expected) * 0.01)


def decode_test(path, kind, duration):
    """Decodifica audio completo o cabeza+cola del vídeo para detectar corrupción."""
    ffmpeg = shutil.which("ffmpeg") or "ffmpeg"
    commands = []
    if kind == "Vídeo MP4":
        commands.append(
            [ffmpeg, "-v", "error", "-ss", "0", "-t", "10", "-i", path, "-f", "null", "-"]
        )
        if duration and duration > 20:
            start = max(0.0, duration - 10.0)
            commands.append(
                [
                    ffmpeg,
                    "-v",
                    "error",
                    "-ss",
                    "{:.2f}".format(start),
                    "-t",
                    "10",
                    "-i",
                    path,
                    "-f",
                    "null",
                    "-",
                ]
            )
    else:
        commands.append([ffmpeg, "-v", "error", "-i", path, "-f", "null", "-"])

    for cmd in commands:
        try:
            result = subprocess.run(
                cmd, capture_output=True, text=True, timeout=900
            )
        except (OSError, subprocess.SubprocessError) as exc:
            return False, str(exc)
        if result.returncode != 0 or result.stderr.strip():
            detail = result.stderr.strip()[-300:] or "ffmpeg error"
            return False, detail
    return True, ""


def verify_outputs(
    paths, kind, expected_duration=None, expected_audio=1, expect_subs=False
):
    """Verificación estricta: existencia, duración, pistas y decodificación.

    Devuelve (ok, errors, warnings, metrics). La falta de subtítulos se trata
    como aviso, no como fallo, para no descartar un vídeo válido por límites
    de YouTube.
    """
    errors = []
    warnings = []
    metrics = []
    for path in paths:
        name = os.path.basename(path)
        if not os.path.isfile(path) or os.path.getsize(path) == 0:
            errors.append("{}: no existe o está vacío".format(name))
            continue
        probe = probe_media(path)
        if not probe:
            errors.append("{}: ilegible con ffprobe".format(name))
            continue

        streams = probe.get("streams") or []
        fmt = probe.get("format") or {}
        try:
            dur = float(fmt.get("duration") or 0)
        except (TypeError, ValueError):
            dur = 0.0
        video = sum(1 for s in streams if s.get("codec_type") == "video")
        audio = sum(1 for s in streams if s.get("codec_type") == "audio")
        subs = sum(1 for s in streams if s.get("codec_type") == "subtitle")
        metrics.append(
            {
                "file": name,
                "duration": dur,
                "video": video,
                "audio": audio,
                "subs": subs,
                "size": os.path.getsize(path),
            }
        )

        if expected_duration:
            tol = duration_tolerance(expected_duration)
            if dur <= 0 or abs(dur - expected_duration) > tol:
                errors.append(
                    "{}: duración {:.2f}s no coincide con {:.2f}s (±{:.1f}s)".format(
                        name, dur, expected_duration, tol
                    )
                )

        if kind == "Vídeo MP4":
            if video < 1:
                errors.append("{}: sin pista de vídeo".format(name))
            if audio < expected_audio:
                errors.append(
                    "{}: pistas de audio {} < {}".format(name, audio, expected_audio)
                )
            if expect_subs and subs < 1:
                warnings.append("{}: sin subtítulos incrustados".format(name))
        else:
            if audio < 1:
                errors.append("{}: sin pista de audio".format(name))
            if video > 0:
                errors.append("{}: contiene vídeo inesperado".format(name))

        ok, detail = decode_test(path, kind, dur)
        if not ok:
            errors.append("{}: decodificación fallida: {}".format(name, detail))

    return (not errors), errors, warnings, metrics


def _format_duration(seconds):
    try:
        total = int(seconds)
    except (TypeError, ValueError):
        return "?"
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def _format_size(nbytes):
    if not nbytes:
        return None
    mb = nbytes / (1024 * 1024)
    if mb >= 1024:
        return f"{mb / 1024:.1f} GB"
    if mb >= 1:
        return f"{mb:.0f} MB"
    return f"{nbytes / 1024:.0f} KB"


def estimate_size(info, kind, resolution, mp3_quality=DEFAULT_MP3_QUALITY):
    formats = info.get("formats") or []

    def size(fmt):
        return fmt.get("filesize") or fmt.get("filesize_approx") or 0

    duration = info.get("duration") or 0
    if kind == "Audio MP3":
        quality = MP3_QUALITIES.get(mp3_quality, "0")
        if quality.endswith("K"):
            kbps = int(quality[:-1])
        else:
            kbps = 245
        return int(kbps * 1000 / 8 * duration) or None

    if kind == "Audio M4A":
        audios = [
            fmt
            for fmt in formats
            if fmt.get("vcodec") == "none" and fmt.get("acodec") not in (None, "none")
        ]
        if not audios:
            return None
        best = max(audios, key=lambda f: (size(f), f.get("abr") or 0))
        return size(best) or None

    height = RESOLUTIONS.get(resolution)
    videos = [
        fmt
        for fmt in formats
        if fmt.get("vcodec") not in (None, "none") and fmt.get("acodec") == "none"
    ]
    if height:
        videos = [f for f in videos if (f.get("height") or 0) <= height]
    if videos:
        video = max(videos, key=lambda f: (f.get("height") or 0, size(f)))
        audios = [
            fmt
            for fmt in formats
            if fmt.get("vcodec") == "none" and fmt.get("acodec") not in (None, "none")
        ]
        audio = max(audios, key=size) if audios else None
        total = size(video) + (size(audio) if audio else 0)
        return total or None

    progressive = [
        fmt
        for fmt in formats
        if fmt.get("vcodec") not in (None, "none")
        and fmt.get("acodec") not in (None, "none")
    ]
    if height:
        progressive = [f for f in progressive if (f.get("height") or 0) <= height]
    if progressive:
        best = max(progressive, key=lambda f: (f.get("height") or 0, size(f)))
        return size(best) or None
    return None


def audio_languages(info):
    """Idiomas de audio alternativos presentes en los formatos del vídeo."""
    best = {}
    for fmt in info.get("formats") or []:
        if fmt.get("vcodec") != "none" or fmt.get("acodec") in (None, "none"):
            continue
        code = fmt.get("language")
        if not code:
            continue
        code = str(code)
        abr = fmt.get("abr") or 0
        if code not in best or abr > best[code]:
            best[code] = abr
    result = []
    for code in best:
        base = code.split("-")[0].lower()
        label = LANGUAGE_NAMES.get(base, code)
        result.append((code, label))
    return sorted(result, key=lambda item: item[1])


def original_language(info):
    """Deduce el idioma original del vídeo a partir de los metadatos."""
    if not info:
        return None
    lang = info.get("language")
    if lang:
        return str(lang).split("-")[0]
    formats = info.get("formats") or []
    for fmt in formats:
        code = fmt.get("language")
        if code:
            return str(code).split("-")[0]
    auto = info.get("automatic_captions") or {}
    bases = [key for key in auto if "-" not in key]
    if "en" in bases:
        return "en"
    if bases:
        return bases[0]
    subs = info.get("subtitles") or {}
    if subs:
        return str(list(subs)[0]).split("-")[0]
    return None


ISO639_2 = {
    "es": "spa",
    "en": "eng",
    "fr": "fra",
    "de": "deu",
    "it": "ita",
    "pt": "por",
    "nl": "nld",
    "ru": "rus",
    "ja": "jpn",
    "ko": "kor",
    "zh": "zho",
    "ar": "ara",
    "hi": "hin",
    "ca": "cat",
    "gl": "glg",
    "eu": "eus",
    "bn": "ben",
    "id": "ind",
    "ml": "mal",
    "pa": "pan",
    "pl": "pol",
    "ta": "tam",
    "uk": "ukr",
}


def audio_track_options(info):
    """Devuelve (codigo_original, [(codigo, etiqueta)]) agrupando por idioma base."""
    allowed_bases = {"es", "ca", "gl", "pt", "en", "it"}
    preferred_codes = {"es": "es-ES"}
    original_base = (original_language(info) or "").split("-")[0].lower()
    best = {}
    for fmt in info.get("formats") or []:
        if fmt.get("vcodec") != "none" or fmt.get("acodec") in (None, "none"):
            continue
        code = fmt.get("language")
        if not code:
            continue
        code = str(code)
        base = code.split("-")[0].lower()
        note = (fmt.get("format_note") or "").lower()
        score = (fmt.get("abr") or 0) + (1000 if "original" in note else 0)
        if code == preferred_codes.get(base):
            score += 500
        if base not in best or score > best[base][0]:
            best[base] = (score, code, LANGUAGE_NAMES.get(base, code))

    original_code = best.get(original_base, (0, None, None))[1]
    options = []
    for base, (score, code, label) in sorted(
        best.items(), key=lambda item: item[1][2]
    ):
        if base == original_base or base not in allowed_bases:
            continue
        options.append((code, label))
    return original_code, options


def resolve_audio_selection(original_active, original_code, checked_codes, is_video):
    """Devuelve la lista efectiva de pistas de audio seleccionadas.

    En vídeo se permiten varias pistas. En audio (MP3/M4A) solo una: si hay
    algún idioma alternativo marcado se usa ese; si no, la pista original.
    """
    checked = list(checked_codes or [])
    if is_video:
        codes = []
        if original_active:
            codes.append(original_code)
        codes.extend(checked)
        if not codes:
            codes = [original_code]
        return codes
    if checked:
        return [checked[0]]
    return [original_code]


def audio_size_for_language(info, code):
    best = 0
    for fmt in info.get("formats") or []:
        if fmt.get("vcodec") != "none" or fmt.get("acodec") in (None, "none"):
            continue
        if code and str(fmt.get("language")) != str(code):
            continue
        size = fmt.get("filesize") or fmt.get("filesize_approx") or 0
        best = max(best, size)
    return best


def retag_audio_tracks(path, tracks):
    """Reescribe etiquetas de idioma/título de las pistas sin recodificar."""
    if not tracks:
        return True, "sin pistas que etiquetar"
    ffmpeg = shutil.which("ffmpeg") or "ffmpeg"
    ext = os.path.splitext(path)[1]
    tmp = path + ".retag" + ext
    cmd = [ffmpeg, "-y", "-v", "error", "-i", path, "-map", "0", "-c", "copy"]
    for index, (code, label) in enumerate(tracks):
        base = (code or "").split("-")[0].lower()
        lang = ISO639_2.get(base, base or "und")
        cmd += ["-metadata:s:a:{}".format(index), "language=" + lang]
        if ext.lower() == ".mkv":
            cmd += ["-metadata:s:a:{}".format(index), "title=" + label]
        else:
            cmd += ["-metadata:s:a:{}".format(index), "handler_name=" + label]
    cmd.append(tmp)
    try:
        result = subprocess.run(cmd, capture_output=True, text=True, timeout=1800)
    except (OSError, subprocess.SubprocessError) as exc:
        return False, str(exc)
    if result.returncode != 0:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False, result.stderr.strip()[-300:] or "ffmpeg error"
    try:
        os.replace(tmp, path)
    except OSError as exc:
        try:
            os.remove(tmp)
        except OSError:
            pass
        return False, str(exc)
    return True, ""


def resolve_sub_langs(option, info):
    """Construye los códigos exactos de subtítulos (evita comodines masivos)."""
    original = original_language(info)
    codes = []
    if option.startswith("Solo español"):
        codes.append("es")
        if original:
            codes.append("es-" + original)
    elif option.startswith("Solo original"):
        codes.append(original or "es")
    else:
        codes.append("es")
        if original:
            codes.append("es-" + original)
        codes.append(original or "en")
    unique = []
    for code in codes:
        if code and code not in unique:
            unique.append(code)
    return ",".join(unique)


def _audio_language_bases(info):
    bases = set()
    for fmt in info.get("formats") or []:
        if fmt.get("vcodec") != "none" or fmt.get("acodec") in (None, "none"):
            continue
        code = fmt.get("language")
        if code:
            bases.add(str(code).split("-")[0].lower())
    return bases


def info_audio_looks_incomplete(info):
    """Detecta respuestas de audio sospechosamente limitadas o atípicas."""
    if not info:
        return True
    audio = [
        fmt
        for fmt in info.get("formats") or []
        if fmt.get("vcodec") == "none" and fmt.get("acodec") not in (None, "none")
    ]
    if not audio:
        return True
    if not any(fmt.get("language") for fmt in audio):
        return True
    if all((fmt.get("protocol") or "") != "https" for fmt in audio):
        return True
    if all(not fmt.get("abr") for fmt in audio):
        return True
    for fmt in audio:
        note = (fmt.get("format_note") or "").lower()
        if "dubbed-auto" in note or "untested" in note:
            return True
    return False


def query_video_info(url, timeout=45):
    ytdlp = find_ytdlp()
    if not ytdlp:
        raise RuntimeError("No se encontró el ejecutable yt-dlp.")
    base_cmd = [
        ytdlp,
        "-J",
        "--no-warnings",
        "--no-playlist",
        "--remote-components",
        "ejs:github",
    ]
    node = find_node()
    if node:
        base_cmd += ["--js-runtimes", "node:" + node]

    def run(extra_args=None):
        cmd = list(base_cmd) + list(extra_args or []) + [url]
        result = subprocess.run(
            cmd, capture_output=True, text=True, timeout=timeout
        )
        if result.returncode != 0:
            raise RuntimeError(result.stderr.strip()[-300:] or "yt-dlp error")
        return json.loads(result.stdout)

    try:
        info = run()
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "Consulta de info falló con clientes por defecto (%s); "
            "reintentando con visionos",
            exc,
        )
        return run(
            ["--extractor-args", "youtube:player_client=visionos"]
        )

    if info_audio_looks_incomplete(info):
        logger.info(
            "Info con formatos de audio limitados o atípicos "
            "(pistas=%s); reintentando con visionos",
            sorted(_audio_language_bases(info)),
        )
        try:
            retry = run(
                ["--extractor-args", "youtube:player_client=visionos"]
            )
        except Exception as exc:  # noqa: BLE001
            logger.warning("Reintento de info con visionos falló: %s", exc)
            return info
        if len(_audio_language_bases(retry)) >= len(
            _audio_language_bases(info)
        ):
            return retry
    return info


def build_command(
    url,
    kind,
    resolution,
    include_playlist,
    dest_dir,
    mp3_quality=DEFAULT_MP3_QUALITY,
    audio_langs=None,
    sub_langs=None,
    container=None,
):
    ytdlp = find_ytdlp()
    if not ytdlp:
        raise RuntimeError("No se encontró el ejecutable yt-dlp.")

    if isinstance(audio_langs, str):
        audio_langs = [audio_langs]
    if not audio_langs:
        audio_langs = [None]
    if kind != "Vídeo MP4":
        audio_langs = audio_langs[:1]

    selectors = [
        "ba[language={}]".format(code) if code else "ba"
        for code in audio_langs
    ]
    audio_expr = "+".join(selectors)
    multi_audio = len(selectors) > 1
    if multi_audio:
        logger.info("Multi-audio activado: %s", selectors)

    cmd = [
        ytdlp,
        "--newline",
        "--no-color",
        "--remote-components",
        "ejs:github",
        "--retries",
        "10",
        "--fragment-retries",
        "10",
        "--retry-sleep",
        "3",
        "--paths",
        dest_dir,
        "--output",
        "%(title)s [%(id)s].%(ext)s",
    ]

    node = find_node()
    if node:
        cmd += ["--js-runtimes", "node:" + node]

    cmd.append("--yes-playlist" if include_playlist else "--no-playlist")

    if kind == "Vídeo MP4":
        height = RESOLUTIONS.get(resolution)
        if container not in ("mp4", "mkv"):
            container = "mkv" if multi_audio else "mp4"
        if height:
            fmt = f"bv*[height<={height}]+{audio_expr}/b[height<={height}]"
        else:
            fmt = f"bv*+{audio_expr}/b"
        cmd += ["-f", fmt, "--merge-output-format", container]
        if container == "mp4":
            cmd += ["--remux-video", "mp4"]
        if multi_audio:
            cmd += ["--audio-multistreams"]
        if sub_langs:
            cmd += [
                "--write-subs",
                "--write-auto-subs",
                "--embed-subs",
                "--sub-langs",
                sub_langs,
                "--sleep-subtitles",
                "1",
                "--sleep-requests",
                "0.5",
                "--ignore-errors",
            ]
    elif kind == "Audio M4A":
        cmd += ["-f", selectors[0], "-x", "--audio-format", "m4a"]
    elif kind == "Audio MP3":
        quality = MP3_QUALITIES.get(mp3_quality, "0")
        cmd += [
            "-f",
            selectors[0],
            "-x",
            "--audio-format",
            "mp3",
            "--audio-quality",
            quality,
        ]
    else:
        raise ValueError("Tipo de descarga no válido: " + str(kind))

    cmd.append(url.strip())
    return cmd


def load_config():
    for path in [CONFIG_PATH] + LEGACY_CONFIG_PATHS:
        try:
            with open(path, "r", encoding="utf-8") as fh:
                data = json.load(fh)
            if isinstance(data, dict):
                return data
        except (OSError, ValueError):
            continue
    return {}


def save_config(data):
    try:
        os.makedirs(CONFIG_DIR, exist_ok=True)
        with open(CONFIG_PATH, "w", encoding="utf-8") as fh:
            json.dump(data, fh, ensure_ascii=False, indent=2)
    except OSError:
        pass


PLAYLIST_LABEL = "Incluir lista de reproducción completa"
_CSS_INSTALLED = False


def ui_state_flags(state):
    """Devuelve qué controles se activan en cada estado de la interfaz."""
    return {
        "download": state == "ready",
        "cancel": state == "downloading",
        "new": state == "finished",
        "inputs": state != "downloading",
        "url": state in ("idle", "ready"),
    }


def bold_label(text):
    label = Gtk.Label(xalign=0)
    label.set_markup("<b>{}</b>".format(GLib.markup_escape_text(text)))
    return label


def install_css():
    global _CSS_INSTALLED
    if _CSS_INSTALLED:
        return
    provider = Gtk.CssProvider()
    provider.load_from_data(
        b"""
        .green-action {
            background-color: #2e7d32;
            background-image: none;
            color: #ffffff;
        }
        .green-action:hover {
            background-color: #388e3c;
        }
        .green-action:active {
            background-color: #1b5e20;
        }
        """
    )
    screen = Gdk.Screen.get_default()
    if screen is not None:
        Gtk.StyleContext.add_provider_for_screen(
            screen, provider, Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION
        )
    _CSS_INSTALLED = True


class DownloaderApp(Gtk.Window):
    def __init__(self):
        super().__init__(title=APP_TITLE)
        self.set_wmclass(APP_NAME.lower(), APP_NAME)
        self.set_icon_name(ICON_NAME)
        self.set_default_size(680, 640)
        self.set_border_width(12)
        self.process = None
        self.cancelled = False
        self.current_dest = None
        self._info_url = None
        self._info_data = None
        self._info_seq = 0
        self._pre_files = set()
        self._download_kind = None
        self._already_downloaded = False
        self._expect_subs = False
        self._expected_audio = 1
        self._already_file = None
        self._audio_tracks = []
        self._container = None
        self._audio_updating = False
        self._info_loading = False
        self._has_finished = False
        self.result_state = None
        self.ui_state = "idle"
        self._tail = collections.deque(maxlen=200)
        install_css()

        config = load_config()
        self.last_dir = resolve_dest_dir(config.get("dest_dir", DEFAULT_DIR))
        last_type = config.get("type", TYPES[0])
        last_res = config.get("resolution", DEFAULT_RESOLUTION)
        last_mp3 = config.get("mp3_quality", DEFAULT_MP3_QUALITY)
        last_subs = config.get("subtitles", DEFAULT_SUBTITLES)
        last_playlist = bool(config.get("playlist", False))

        self._build_ui()
        if last_type in TYPES:
            self.type_combo.set_active(TYPES.index(last_type))
        if last_res in RESOLUTIONS:
            self.res_combo.set_active(list(RESOLUTIONS).index(last_res))
        if last_mp3 in MP3_QUALITIES:
            self.mp3_combo.set_active(list(MP3_QUALITIES).index(last_mp3))
        if last_subs in SUBTITLE_OPTIONS:
            self.sub_combo.set_active(SUBTITLE_OPTIONS.index(last_subs))
        self.playlist_check.set_active(last_playlist)
        self._update_folder_label()
        self._update_option_sensitivity()
        self._set_ui_state("idle")

        self.connect("destroy", self._on_destroy)

    def _build_ui(self):
        outer = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=10)
        self.add(outer)

        grid = Gtk.Grid(column_spacing=10, row_spacing=8)
        outer.pack_start(grid, False, False, 0)

        url_label = bold_label("URL:")
        grid.attach(url_label, 0, 0, 1, 1)
        self.url_entry = Gtk.Entry()
        self.url_entry.set_hexpand(True)
        self.url_entry.set_placeholder_text(
            "https://www.youtube.com/watch?v=..."
        )
        self.url_entry.connect("activate", self._on_url_activate)
        self.url_entry.connect("focus-out-event", self._on_url_focus_out)
        self.url_entry.connect("changed", self._on_url_changed)
        grid.attach(self.url_entry, 1, 0, 1, 1)

        self.info_label = Gtk.Label(label="", xalign=0)
        self.info_label.set_line_wrap(True)
        self.info_label.set_line_wrap_mode(Pango.WrapMode.WORD_CHAR)
        self.info_label.set_lines(3)
        self.info_label.set_ellipsize(Pango.EllipsizeMode.END)
        self.info_label.set_selectable(True)
        self.info_label.set_hexpand(True)
        grid.attach(self.info_label, 0, 1, 2, 1)

        self.playlist_check = Gtk.CheckButton(label=PLAYLIST_LABEL)
        self.playlist_check.connect("toggled", self._on_playlist_toggled)
        grid.attach(self.playlist_check, 1, 2, 1, 1)

        type_label = bold_label("Tipo de descarga:")
        grid.attach(type_label, 0, 3, 1, 1)
        self.type_combo = Gtk.ComboBoxText()
        for item in TYPES:
            self.type_combo.append_text(item)
        self.type_combo.set_active(0)
        self.type_combo.connect("changed", self._on_type_changed)
        grid.attach(self.type_combo, 1, 3, 1, 1)

        res_label = bold_label("Resolución:")
        grid.attach(res_label, 0, 4, 1, 1)
        self.res_combo = Gtk.ComboBoxText()
        for item in RESOLUTIONS:
            self.res_combo.append_text(item)
        self.res_combo.set_active(list(RESOLUTIONS).index(DEFAULT_RESOLUTION))
        self.res_combo.set_tooltip_text(
            "Calidad de descarga en vídeo. Solo se aplica a Vídeo MP4."
        )
        self.res_combo.connect("changed", lambda *_: self._render_info())
        grid.attach(self.res_combo, 1, 4, 1, 1)

        mp3_label = bold_label("Calidad MP3:")
        grid.attach(mp3_label, 0, 5, 1, 1)
        self.mp3_combo = Gtk.ComboBoxText()
        for item in MP3_QUALITIES:
            self.mp3_combo.append_text(item)
        self.mp3_combo.set_active(list(MP3_QUALITIES).index(DEFAULT_MP3_QUALITY))
        self.mp3_combo.set_tooltip_text(
            "Tasa de bits del MP3. Solo se aplica a Audio MP3."
        )
        self.mp3_combo.connect("changed", lambda *_: self._render_info())
        grid.attach(self.mp3_combo, 1, 5, 1, 1)

        self.audio_label = bold_label("Pistas de audio:")
        grid.attach(self.audio_label, 0, 6, 1, 1)
        self.audio_scroller = Gtk.ScrolledWindow()
        self.audio_scroller.set_policy(Gtk.PolicyType.NEVER, Gtk.PolicyType.AUTOMATIC)
        self.audio_scroller.set_size_request(-1, 160)
        self.audio_list = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=2)
        self.audio_scroller.add(self.audio_list)
        self.audio_scroller.set_tooltip_text(
            "Marca una o varias pistas. Con más de una se genera MKV."
        )
        self.audio_checks = {}
        self.audio_original_check = None
        self.audio_original_code = None
        self._reset_audio_langs()
        grid.attach(self.audio_scroller, 1, 6, 1, 1)

        subs_label = bold_label("Subtítulos:")
        grid.attach(subs_label, 0, 7, 1, 1)
        self.sub_combo = Gtk.ComboBoxText()
        for item in SUBTITLE_OPTIONS:
            self.sub_combo.append_text(item)
        self.sub_combo.set_active(SUBTITLE_OPTIONS.index(DEFAULT_SUBTITLES))
        self.sub_combo.set_tooltip_text(
            "Se descargan y se incrustan siempre en el vídeo MP4."
        )
        grid.attach(self.sub_combo, 1, 7, 1, 1)

        folder_label = bold_label("Carpeta:")
        grid.attach(folder_label, 0, 8, 1, 1)
        folder_box = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        self.folder_display = Gtk.Label(label="", xalign=0)
        self.folder_display.set_ellipsize(Pango.EllipsizeMode.MIDDLE)
        self.folder_display.set_hexpand(True)
        folder_box.pack_start(self.folder_display, True, True, 0)
        self.folder_button = Gtk.Button(label="Elegir…")
        self.folder_button.connect("clicked", self._choose_folder)
        folder_box.pack_start(self.folder_button, False, False, 0)
        grid.attach(folder_box, 1, 8, 1, 1)

        actions = Gtk.Box(orientation=Gtk.Orientation.HORIZONTAL, spacing=8)
        outer.pack_start(actions, False, False, 0)
        self.download_button = Gtk.Button(label="Descargar")
        self.download_button.connect("clicked", lambda *_: self._start_download())
        actions.pack_start(self.download_button, False, False, 0)
        self.cancel_button = Gtk.Button(label="Cancelar")
        self.cancel_button.set_sensitive(False)
        self.cancel_button.connect("clicked", self._cancel_download)
        actions.pack_start(self.cancel_button, False, False, 0)

        self.new_button = Gtk.Button(label="Nueva descarga")
        self.new_button.connect("clicked", self._new_download)
        actions.pack_start(self.new_button, False, False, 0)

        self.log_button = Gtk.Button(label="Abrir log")
        self.log_button.set_tooltip_text(LOG_PATH)
        self.log_button.connect("clicked", self._open_log)
        actions.pack_start(self.log_button, False, False, 0)

        self.progress = Gtk.ProgressBar()
        self.progress.set_show_text(True)
        outer.pack_start(self.progress, False, False, 0)

        scroller = Gtk.ScrolledWindow()
        scroller.set_hexpand(True)
        scroller.set_vexpand(True)
        scroller.set_policy(Gtk.PolicyType.AUTOMATIC, Gtk.PolicyType.AUTOMATIC)
        self.log_view = Gtk.TextView()
        self.log_view.set_editable(False)
        self.log_view.set_cursor_visible(False)
        self.log_view.set_monospace(True)
        self.log_view.set_wrap_mode(Gtk.WrapMode.WORD_CHAR)
        self.log_buffer = self.log_view.get_buffer()
        scroller.add(self.log_view)
        outer.pack_start(scroller, True, True, 0)

        self.status_label = Gtk.Label(label="Listo.", xalign=0)
        outer.pack_start(self.status_label, False, False, 0)

    def _on_type_changed(self, *_):
        self._update_option_sensitivity()
        self._enforce_audio_selection_mode()
        self._render_info()

    def _update_option_sensitivity(self):
        idle = self.ui_state != "downloading"
        kind = self.type_combo.get_active_text()
        self.res_combo.set_sensitive(idle and kind == "Vídeo MP4")
        self.mp3_combo.set_sensitive(idle and kind == "Audio MP3")
        self.sub_combo.set_sensitive(idle and kind == "Vídeo MP4")
        self.audio_scroller.set_sensitive(idle)
        audio_text = (
            "Pistas de audio:" if kind == "Vídeo MP4" else "Pista de audio:"
        )
        self.audio_label.set_markup(
            "<b>{}</b>".format(GLib.markup_escape_text(audio_text))
        )

    def _set_green(self, button, active):
        context = button.get_style_context()
        if active:
            context.add_class("green-action")
        else:
            context.remove_class("green-action")

    def _set_ui_state(self, state):
        self.ui_state = state
        flags = ui_state_flags(state)
        self.download_button.set_sensitive(flags["download"])
        self._set_green(self.download_button, flags["download"])
        self.new_button.set_sensitive(flags["new"])
        self._set_green(self.new_button, flags["new"])
        self.cancel_button.set_sensitive(flags["cancel"])
        self.url_entry.set_sensitive(flags["url"])
        self.type_combo.set_sensitive(flags["inputs"])
        self.folder_button.set_sensitive(flags["inputs"])
        self.playlist_check.set_sensitive(flags["inputs"])
        self._update_option_sensitivity()

    def _set_result_state(self, result):
        self.result_state = result
        self.info_label.set_opacity(0.75 if result else 1.0)
        if self._info_data:
            self._render_info()

    def _on_playlist_toggled(self, check):
        label = check.get_child()
        if label is None:
            return
        if check.get_active():
            label.set_markup(
                "<b>{}</b>".format(GLib.markup_escape_text(PLAYLIST_LABEL))
            )
        else:
            label.set_text(PLAYLIST_LABEL)

    def _on_url_activate(self, *_):
        if self.ui_state == "ready":
            self._start_download()
        else:
            self._request_info()

    def _on_url_changed(self, entry):
        if self.process is not None or self.ui_state == "downloading":
            return
        url = entry.get_text().strip()
        if url == self._info_url:
            return
        self._info_url = None
        self._info_data = None
        self._info_loading = False
        self._set_result_state(None)
        self.info_label.set_text("")
        self._reset_audio_langs()
        self._set_ui_state("finished" if self._has_finished else "idle")

    def _on_url_focus_out(self, *_):
        self._request_info()
        return False

    def _request_info(self):
        if self.process is not None:
            return
        url = self.url_entry.get_text().strip()
        if not is_valid_url(url):
            self._info_url = None
            self._info_data = None
            self._info_loading = False
            self.info_label.set_text("")
            self._reset_audio_langs()
            self._set_ui_state("finished" if self._has_finished else "idle")
            return
        if url == self._info_url and (
            self._info_loading or self._info_data is not None
        ):
            return
        self._info_url = url
        self._info_data = None
        self._info_loading = True
        self._reset_audio_langs()
        self._set_ui_state("finished" if self._has_finished else "idle")
        self._info_seq += 1
        seq = self._info_seq
        self.info_label.set_text("Consultando información del vídeo…")
        thread = threading.Thread(
            target=self._fetch_info, args=(url, seq), daemon=True
        )
        thread.start()

    def _clear_audio_checks(self):
        for child in self.audio_list.get_children():
            self.audio_list.remove(child)
        self.audio_checks = {}
        self.audio_original_check = None
        self.audio_original_code = None

    def _reset_audio_langs(self):
        self._clear_audio_checks()
        check = Gtk.CheckButton(label="Original / predeterminado")
        check.set_active(True)
        check.connect("toggled", self._on_audio_check_toggled, None)
        self.audio_list.pack_start(check, False, False, 0)
        self.audio_original_check = check
        self.audio_list.show_all()
        self._enforce_audio_selection_mode()

    def _populate_audio_langs(self, info):
        current = {
            code for code, chk in self.audio_checks.items() if chk.get_active()
        }
        original_active = (
            self.audio_original_check.get_active()
            if self.audio_original_check
            else True
        )
        self._clear_audio_checks()
        original_code, options = audio_track_options(info)
        self.audio_original_code = original_code
        check = Gtk.CheckButton(label="Original / predeterminado")
        check.set_active(original_active)
        check.connect("toggled", self._on_audio_check_toggled, None)
        self.audio_list.pack_start(check, False, False, 0)
        self.audio_original_check = check
        for code, label in options:
            item = Gtk.CheckButton(label="{} ({})".format(label, code))
            item.set_active(code in current)
            item.connect("toggled", self._on_audio_check_toggled, code)
            self.audio_list.pack_start(item, False, False, 0)
            self.audio_checks[code] = item
        self.audio_list.show_all()
        self._enforce_audio_selection_mode()

    def _any_audio_active(self):
        if self.audio_original_check and self.audio_original_check.get_active():
            return True
        return any(chk.get_active() for chk in self.audio_checks.values())

    def _on_audio_check_toggled(self, widget, code):
        if self._audio_updating:
            return
        is_video = self.type_combo.get_active_text() == "Vídeo MP4"
        if not is_video and widget.get_active():
            self._audio_updating = True
            try:
                if code is None:
                    for chk in self.audio_checks.values():
                        chk.set_active(False)
                else:
                    if self.audio_original_check:
                        self.audio_original_check.set_active(False)
                    for other_code, chk in self.audio_checks.items():
                        if other_code != code:
                            chk.set_active(False)
            finally:
                self._audio_updating = False
        if not self._any_audio_active():
            self._audio_updating = True
            try:
                if self.audio_original_check:
                    self.audio_original_check.set_active(True)
                else:
                    widget.set_active(True)
            finally:
                self._audio_updating = False
        self._update_audio_summary()

    def _enforce_audio_selection_mode(self):
        if self.type_combo.get_active_text() == "Vídeo MP4":
            self._update_audio_summary()
            return
        active_alt = [
            code for code, chk in self.audio_checks.items() if chk.get_active()
        ]
        original_active = bool(
            self.audio_original_check and self.audio_original_check.get_active()
        )
        if active_alt and not original_active:
            keep_code = active_alt[0]
            keep_original = False
        else:
            keep_code = None
            keep_original = True
        self._audio_updating = True
        try:
            if self.audio_original_check:
                self.audio_original_check.set_active(keep_original)
            for code, chk in self.audio_checks.items():
                chk.set_active((not keep_original) and code == keep_code)
        finally:
            self._audio_updating = False
        self._update_audio_summary()

    def _selected_audio_codes(self):
        original_active = bool(
            self.audio_original_check and self.audio_original_check.get_active()
        )
        checked = [
            code for code, chk in self.audio_checks.items() if chk.get_active()
        ]
        is_video = self.type_combo.get_active_text() == "Vídeo MP4"
        return resolve_audio_selection(
            original_active, self.audio_original_code, checked, is_video
        )

    def _update_audio_summary(self):
        kind = self.type_combo.get_active_text()
        if kind == "Vídeo MP4":
            count = len(self._selected_audio_codes())
            if count > 1:
                self.audio_scroller.set_tooltip_text(
                    "{} pistas seleccionadas: se generará MKV.".format(count)
                )
            else:
                self.audio_scroller.set_tooltip_text(
                    "Marca una o varias pistas. Con más de una se genera MKV."
                )
        else:
            self.audio_scroller.set_tooltip_text(
                "Elige una pista de audio para el archivo final."
            )

    def _fetch_info(self, url, seq):
        try:
            info = query_video_info(url)
            original, options = audio_track_options(info)
            logger.info(
                "Info vídeo: url=%s original=%s pistas_detectadas=%s opciones=%s",
                url,
                original,
                [code for code, _label in audio_languages(info)],
                [code for code, _label in options],
            )
            GLib.idle_add(self._apply_info, url, seq, info, None)
        except Exception as exc:  # noqa: BLE001
            logger.warning("No se pudo consultar info de %s: %s", url, exc)
            GLib.idle_add(self._apply_info, url, seq, None, str(exc))

    def _apply_info(self, url, seq, info, error):
        if seq != self._info_seq:
            return
        if self.url_entry.get_text().strip() != url:
            return
        self._info_loading = False
        if error or not info:
            self._info_url = None
            self._info_data = None
            self._set_result_state(None)
            self._reset_audio_langs()
            self.info_label.set_text("No se pudo obtener la información del vídeo.")
            self._set_ui_state("finished" if self._has_finished else "idle")
            return
        self._set_result_state(None)
        self._info_data = info
        self._has_finished = False
        self._populate_audio_langs(info)
        self._render_info()
        self._set_ui_state("ready")

    def _render_info(self):
        info = self._info_data
        if not info:
            return
        kind = self.type_combo.get_active_text()
        resolution = self.res_combo.get_active_text()
        mp3_quality = self.mp3_combo.get_active_text()
        size = estimate_size(info, kind, resolution, mp3_quality)
        title = info.get("title") or "?"
        channel = info.get("uploader") or info.get("channel") or "?"
        duration = _format_duration(info.get("duration"))
        rest = [channel, duration]
        if size:
            rest.append("~" + _format_size(size))
        rest_markup = " · ".join(GLib.markup_escape_text(part) for part in rest)
        title_escaped = GLib.markup_escape_text(title)
        color = {
            "success": "#2e7d32",
            "error": "#c62828",
        }.get(self.result_state)
        if color:
            title_markup = (
                '<b><span foreground="{}">{}</span></b>'.format(
                    color, title_escaped
                )
            )
        else:
            title_markup = "<b>{}</b>".format(title_escaped)
        self.info_label.set_markup(
            "{} · {}".format(title_markup, rest_markup)
        )
        self.info_label.set_tooltip_text(title)

    def _update_folder_label(self):
        self.folder_display.set_text(self.last_dir)
        self.folder_display.set_tooltip_text(self.last_dir)

    def _choose_folder(self, *_):
        dialog = Gtk.FileChooserDialog(
            title="Seleccionar carpeta de descarga",
            transient_for=self,
            action=Gtk.FileChooserAction.SELECT_FOLDER,
        )
        dialog.add_buttons(
            "Cancelar",
            Gtk.ResponseType.CANCEL,
            "Seleccionar",
            Gtk.ResponseType.OK,
        )
        if os.path.isdir(self.last_dir):
            dialog.set_current_folder(self.last_dir)
        response = dialog.run()
        if response == Gtk.ResponseType.OK:
            path = dialog.get_filename()
            if path:
                self.last_dir = path
                self._update_folder_label()
        dialog.destroy()

    def _append_log(self, line):
        end = self.log_buffer.get_end_iter()
        self.log_buffer.insert(end, line + "\n")
        mark = self.log_buffer.create_mark(None, self.log_buffer.get_end_iter(), False)
        self.log_view.scroll_mark_onscreen(mark)

    def _set_progress(self, fraction):
        self.progress.set_fraction(max(0.0, min(1.0, fraction)))
        self.progress.set_text(f"{fraction * 100:.1f} %")

    def _set_processing(self):
        self.progress.set_fraction(1.0)
        self.progress.set_text("Procesando…")
        self.status_label.set_text("Mezclando/convirtiendo el archivo final…")

    def _set_status(self, text):
        self.status_label.set_text(text)

    def _mark_already_downloaded(self, path=None):
        self._already_downloaded = True
        if path:
            self._already_file = path

    def _start_download(self):
        if self.process is not None or self.ui_state != "ready":
            return
        url = self.url_entry.get_text().strip()
        if not is_valid_url(url):
            self._show_error("Introduce una URL http(s) válida.")
            return

        kind = self.type_combo.get_active_text()
        resolution = self.res_combo.get_active_text()
        mp3_quality = self.mp3_combo.get_active_text()
        selected_audio = self._selected_audio_codes()
        subtitle_option = self.sub_combo.get_active_text()
        include_playlist = self.playlist_check.get_active()
        dest_dir = self.last_dir

        audio_tracks = []
        for code in selected_audio:
            if code is None:
                audio_tracks.append(
                    (self.audio_original_code or "und", "Original")
                )
            else:
                base = (code or "").split("-")[0].lower()
                audio_tracks.append(
                    (code, LANGUAGE_NAMES.get(base, code))
                )
        multi_audio = kind == "Vídeo MP4" and len(audio_tracks) > 1
        container = "mkv" if multi_audio else "mp4"

        sub_langs = None
        if kind == "Vídeo MP4":
            sub_langs = resolve_sub_langs(subtitle_option, self._info_data)
        self._expect_subs = bool(sub_langs) and kind == "Vídeo MP4"

        try:
            os.makedirs(dest_dir, exist_ok=True)
        except OSError as exc:
            self._show_error(f"No se pudo crear la carpeta:\n{exc}")
            return

        try:
            cmd = build_command(
                url,
                kind,
                resolution,
                include_playlist,
                dest_dir,
                mp3_quality,
                selected_audio,
                sub_langs,
                container,
            )
        except (RuntimeError, ValueError) as exc:
            self._show_error(str(exc))
            return

        if self._info_data:
            need = estimate_size(
                self._info_data, kind, resolution, mp3_quality
            ) or 0
            if multi_audio:
                for code, _label in audio_tracks[1:]:
                    need += audio_size_for_language(self._info_data, code)
            try:
                free = shutil.disk_usage(dest_dir).free
            except OSError:
                free = None
            if need and free is not None:
                margin = int(need * 1.2) + 50 * 1024 * 1024
                if free < margin:
                    message = (
                        "Espacio insuficiente en disco.\n"
                        "Necesario aproximado: {}\nDisponible: {}".format(
                            _format_size(margin), _format_size(free)
                        )
                    )
                    logger.error(message.replace("\n", " "))
                    self._show_error(message)
                    return

        save_config(
            {
                "dest_dir": dest_dir,
                "type": kind,
                "resolution": resolution,
                "mp3_quality": mp3_quality,
                "subtitles": subtitle_option,
                "playlist": include_playlist,
            }
        )

        self.log_buffer.set_text("")
        self._tail.clear()
        logger.info(
            "Descarga: url=%s tipo=%s resolucion=%s audios=%s subtitulos=%s contenedor=%s playlist=%s destino=%s",
            url,
            kind,
            resolution,
            audio_tracks,
            sub_langs or "-",
            container,
            include_playlist,
            dest_dir,
        )
        logger.info("Comando: %s", shlex.join(cmd))
        self.progress.set_fraction(0.0)
        self.progress.set_text("")
        self._has_finished = False
        self._set_ui_state("downloading")
        self.status_label.set_text("Descargando…")
        self.cancelled = False
        self.current_dest = dest_dir
        self._download_kind = kind
        self._already_downloaded = False
        self._already_file = None
        self._expected_audio = len(audio_tracks) if kind == "Vídeo MP4" else 1
        self._audio_tracks = audio_tracks
        self._container = container
        try:
            self._pre_files = set(os.listdir(dest_dir))
        except OSError:
            self._pre_files = set()
        self._append_log("Ejecutando: " + " ".join(cmd))

        thread = threading.Thread(target=self._worker, args=(cmd,), daemon=True)
        thread.start()

    def _worker(self, cmd):
        try:
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1,
                start_new_session=True,
            )
        except OSError as exc:
            logger.error("No se pudo ejecutar yt-dlp: %s", exc)
            GLib.idle_add(self._on_finished, None, str(exc))
            return

        assert self.process.stdout is not None
        for line in self.process.stdout:
            line = line.rstrip("\n")
            if not line:
                continue
            self._tail.append(line)
            GLib.idle_add(self._append_log, line)
            if line.startswith("ERROR"):
                logger.error("yt-dlp: %s", line)
            elif line.startswith("WARNING"):
                logger.warning("yt-dlp: %s", line)
            if "has already been downloaded" in line:
                match_already = re.search(
                    r"\[download\]\s+(.+?) has already been downloaded", line
                )
                GLib.idle_add(
                    self._mark_already_downloaded,
                    match_already.group(1) if match_already else None,
                )
            if line.lstrip().startswith(
                ("[Merger]", "[ExtractAudio]", "[VideoRemuxer]", "[Fixup")
            ):
                logger.info("Fase: %s", line)
                GLib.idle_add(self._set_processing)
            match = re.search(r"(\d{1,3}(?:\.\d+)?)%", line)
            if match:
                try:
                    GLib.idle_add(self._set_progress, float(match.group(1)) / 100.0)
                except ValueError:
                    pass

        returncode = self.process.wait()
        GLib.idle_add(self._on_finished, returncode, None)

    def _on_finished(self, returncode, error):
        self.process = None
        dest = self.current_dest
        kind = self._download_kind
        new_outputs = []
        new_files = []
        if dest and kind in EXPECTED_EXT:
            try:
                current = set(os.listdir(dest))
            except OSError:
                current = set()
            new_files = sorted(current - self._pre_files)
            exts = EXPECTED_EXT[kind]
            new_outputs = [
                name
                for name in new_files
                if not is_residue_filename(name) and name.lower().endswith(exts)
            ]

        self.cancel_button.set_sensitive(False)
        success = False
        logger.info(
            "Fin descarga: rc=%s cancelado=%s error=%s archivos_nuevos=%s",
            returncode,
            self.cancelled,
            bool(error),
            new_outputs,
        )

        if error:
            logger.error("Error de descarga: %s", error)
            logger.error("Últimas líneas de yt-dlp:\n%s", "\n".join(self._tail))
            self.status_label.set_text(
                "Error: " + error + " No se limpiaron los archivos."
            )
            self._show_error(error)
        elif self.cancelled:
            removed = cleanup_residues(dest) if dest else []
            logger.warning("Descarga cancelada por el usuario")
            self.status_label.set_text("Descarga cancelada. Residuos eliminados.")
            if removed:
                self._append_log(
                    "Residuos eliminados: {} archivo(s).".format(len(removed))
                )
        elif returncode == 0:
            expected_duration = None
            if self._info_data:
                try:
                    expected_duration = float(
                        self._info_data.get("duration") or 0
                    ) or None
                except (TypeError, ValueError):
                    expected_duration = None
            paths = (
                [os.path.join(dest, name) for name in new_outputs] if dest else []
            )
            if not paths and self._already_downloaded and self._already_file:
                paths = [self._already_file]

            warnings = []
            if paths:
                ok, bad, warnings, metrics = verify_outputs(
                    paths,
                    kind,
                    expected_duration,
                    self._expected_audio,
                    self._expect_subs,
                )
                logger.info(
                    "Verificación: ok=%s esperado=%s tolerancia=%s métricas=%s",
                    ok,
                    ("{:.2f}s".format(expected_duration) if expected_duration else "-"),
                    (
                        "{:.1f}s".format(duration_tolerance(expected_duration))
                        if expected_duration
                        else "-"
                    ),
                    metrics,
                )
                if ok:
                    success = True
                    logger.info(
                        "Verificación correcta: %s",
                        [item["file"] for item in metrics],
                    )
                else:
                    logger.error("Verificación fallida: %s", bad)
                    logger.error(
                        "Últimas líneas de yt-dlp:\n%s", "\n".join(self._tail)
                    )
                    self.status_label.set_text(
                        "Error: el archivo no supera la verificación. "
                        "No se limpiaron los archivos."
                    )
                    self._append_log("Archivos no válidos: " + "; ".join(bad))
            elif self._already_downloaded:
                success = True
                logger.info("Archivo ya descargado previamente (sin ruta)")
            else:
                logger.error(
                    "No se encontró archivo final. Tail:\n%s", "\n".join(self._tail)
                )
                self.status_label.set_text(
                    "Error: no se encontró el archivo final. "
                    "No se limpiaron los archivos."
                )

            if success:
                if (
                    kind == "Vídeo MP4"
                    and self._audio_tracks
                    and paths
                ):
                    for path in paths:
                        ok_tag, detail = retag_audio_tracks(
                            path, self._audio_tracks
                        )
                        if ok_tag:
                            logger.info(
                                "Etiquetas de audio corregidas en %s: %s",
                                path,
                                self._audio_tracks,
                            )
                        else:
                            warnings.append(
                                "{}: no se pudieron etiquetar las pistas ({})".format(
                                    os.path.basename(path), detail
                                )
                            )
                            logger.error(
                                "Fallo al etiquetar pistas en %s: %s", path, detail
                            )
                removed = cleanup_residues(dest) if dest else []
                sidecars = remove_sidecars(dest, new_files) if dest else []
                self.progress.set_fraction(1.0)
                self.progress.set_text("100 %")
                if warnings:
                    self.status_label.set_text(
                        "Descarga completada y verificada, con avisos."
                    )
                    self._append_log("Avisos: " + "; ".join(warnings))
                else:
                    self.status_label.set_text(
                        "Descarga completada y verificada. Archivo listo."
                    )
                if removed:
                    self._append_log(
                        "Residuos eliminados: {} archivo(s).".format(len(removed))
                    )
                if sidecars:
                    self._append_log(
                        "Subtítulos incrustados; archivos sueltos eliminados: {}.".format(
                            len(sidecars)
                        )
                    )
        else:
            logger.error(
                "yt-dlp terminó con código %s. Tail:\n%s",
                returncode,
                "\n".join(self._tail),
            )
            self.status_label.set_text(
                f"Error: yt-dlp terminó con código {returncode}. "
                "No se limpiaron los archivos."
            )

        self._append_log("=== FIN DE LA DESCARGA ===")
        if success:
            result = "success"
        elif self.cancelled:
            result = "cancel"
        else:
            result = "error"
        self.cancelled = False
        self.current_dest = None
        self._pre_files = set()
        self._download_kind = None
        self._already_downloaded = False
        self._expect_subs = False
        self._expected_audio = 1
        self._already_file = None
        self._audio_tracks = []
        self._container = None
        self._set_result_state(result)
        self._has_finished = True
        self._set_ui_state("finished")

    def _new_download(self, *_):
        if self.process is not None:
            return
        removed = cleanup_residues(self.last_dir)
        self._has_finished = False
        self.url_entry.set_text("")
        self.log_buffer.set_text("")
        self.progress.set_fraction(0.0)
        self.progress.set_text("")
        self.info_label.set_text("")
        self._info_url = None
        self._info_data = None
        self._set_result_state(None)
        self._reset_audio_langs()
        if removed:
            self.status_label.set_text(
                "Listo. Residuos eliminados: {} archivo(s).".format(len(removed))
            )
        else:
            self.status_label.set_text("Listo para una nueva descarga.")
        self._set_ui_state("idle")
        self.url_entry.grab_focus()

    def _signal_process(self, sig):
        proc = self.process
        if proc is None:
            return
        try:
            os.killpg(os.getpgid(proc.pid), sig)
        except (ProcessLookupError, PermissionError, OSError):
            try:
                proc.send_signal(sig)
            except OSError:
                pass

    def _cancel_download(self, *_):
        if self.process is not None:
            self.cancelled = True
            self.status_label.set_text("Cancelando y limpiando residuos…")
            self._signal_process(signal.SIGTERM)
            GLib.timeout_add(4000, self._force_kill)

    def _force_kill(self):
        if self.process is not None:
            self._signal_process(signal.SIGKILL)
        return False

    def _open_log(self, *_):
        target = LOG_PATH if os.path.isfile(LOG_PATH) else LOG_DIR
        try:
            os.makedirs(LOG_DIR, exist_ok=True)
            subprocess.Popen(["xdg-open", target])
        except OSError as exc:
            logger.error("No se pudo abrir el log: %s", exc)
            self._show_error("No se pudo abrir el log:\n{}".format(exc))

    def _show_error(self, message):
        dialog = Gtk.MessageDialog(
            transient_for=self,
            modal=True,
            message_type=Gtk.MessageType.ERROR,
            buttons=Gtk.ButtonsType.OK,
            text=message,
        )
        dialog.run()
        dialog.destroy()

    def _on_destroy(self, *_):
        if self.process is not None:
            self._signal_process(signal.SIGTERM)
        save_config(
            {
                "dest_dir": self.last_dir,
                "type": self.type_combo.get_active_text(),
                "resolution": self.res_combo.get_active_text(),
                "mp3_quality": self.mp3_combo.get_active_text(),
                "subtitles": self.sub_combo.get_active_text(),
                "playlist": self.playlist_check.get_active(),
            }
        )
        Gtk.main_quit()


def main():
    setup_logging()
    log_environment()
    Gtk.Window.set_default_icon_name(ICON_NAME)
    try:
        app = DownloaderApp()
        app.show_all()
        Gtk.main()
    except Exception:
        logger.exception("Fallo no controlado en la aplicación")
        raise


if __name__ == "__main__":
    main()
