# YtDesk

[![Versión](https://img.shields.io/github/v/release/paginaviva/ytdesk?label=versi%C3%B3n&color=blue)](https://github.com/paginaviva/ytdesk/releases)
[![Licencia: MIT](https://img.shields.io/badge/licencia-MIT-green.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.12%2B-blue.svg)](https://www.python.org/)
[![GTK3](https://img.shields.io/badge/GUI-GTK3-4a86cf.svg)](#)
[![Linux](https://img.shields.io/badge/plataforma-Linux-lightgrey.svg)](#)
[![yt-dlp](https://img.shields.io/badge/motor-yt--dlp-red.svg)](https://github.com/yt-dlp/yt-dlp)

**YtDesk** es un descargador de vídeo y audio de YouTube con interfaz de escritorio GTK3, pensado para Linux y construido sobre `yt-dlp` y `ffmpeg`.

- Descarga vídeo en MP4 (o MKV cuando hay varias pistas de audio).
- Extrae audio en M4A o MP3 con calidad seleccionable.
- Conserva **varias pistas de audio** (doblajes) con etiquetas correctas, seleccionables en VLC.
- Descarga e **incrusta subtítulos** en el vídeo.
- **Verifica** duración, pistas e integridad antes de dar la descarga por válida.
- Registro de fallos en log rotativo para diagnóstico.

## Características

- Interfaz GTK3 nativa, sin dependencias Python adicionales.
- Metadatos al pegar la URL: título, canal, duración y tamaño aproximado.
- Resoluciones: máxima disponible, 2160p, 1440p, 1080p, 720p, 480p y 360p.
- Audio: M4A sin recodificar o MP3 a VBR/320/256/192/128 kbps.
- Elección de pista de audio (original o idioma alternativo disponible) también al extraer M4A y MP3.
- Pistas de audio alternativas limitadas a Español, Catalán, Gallego, Portugués, Inglés e Italiano.
- Multi-audio con `--audio-multistreams` y corrección de etiquetas de idioma/título sin recodificar.
- Subtítulos en Español + original, solo español o solo original, siempre incrustados.
- Verificación estricta: duración frente al original (`max(2 s, 1 %)`), pistas esperadas y decodificación real.
- Limpieza automática de residuos solo si la verificación es correcta.
- Log rotativo en `logs/ytdesk.log` y botón **Abrir log**.

## Requisitos

- Linux con GTK3 y PyGObject (`python3-gi`).
- Python 3.10 o superior (probado con 3.12).
- [`yt-dlp`](https://github.com/yt-dlp/yt-dlp) actualizado.
- `ffmpeg` y `ffprobe`.
- Un runtime JavaScript: `node` o `deno` (yt-dlp lo usa para los retos de YouTube).

## Instalación rápida

Consulta [INSTALL](INSTALL) para el detalle. Resumen:

```bash
git clone https://github.com/paginaviva/ytdesk.git
cd ytdesk
python3 descargador_yt.py
```

No requiere `pip install`: solo biblioteca estándar y PyGObject del sistema.

## Uso

1. Pega la URL en el campo superior.
2. Elige tipo, resolución, pistas de audio y subtítulos.
3. Selecciona la carpeta y pulsa **Descargar**.
4. Espera la verificación: el estado final indica si el archivo es válido.

Guía completa: [docs/USER_GUIDE.md](docs/USER_GUIDE.md).

## Verificación e integridad

Cada descarga se comprueba antes de darla por válida:

- el archivo existe, no está vacío y `ffprobe` lo lee;
- la duración coincide con la del vídeo original;
- están las pistas esperadas (vídeo/audio, número de audios, subtítulos);
- el archivo decodifica sin errores (audio completo; vídeo: cabeza y cola).

Si falla, se muestra el error, **no se limpian los archivos** y queda registrado en el log.

## Multi-audio y subtítulos

- Al elegir más de una pista de audio se genera **MKV**, con cada pista etiquetada por idioma y título.
- VLC (incluido VLC para Android) permite cambiar entre las pistas.
- Los subtítulos se incrustan en el vídeo y los archivos sueltos (`.vtt`, `.srt`) se eliminan.

## Log y diagnóstico

- Log rotativo: `logs/ytdesk.log` (1 MB × 3).
- Incluye versión, herramientas, URL, opciones, comando, fases, métricas de verificación y errores con las últimas líneas de `yt-dlp`.

## Estructura del proyecto

```text
descargador_yt.py   Aplicación (GUI + lógica)
README.md           Presentación
INSTALL             Instalación
CHANGELOG.md        Historial de versiones
LICENSE             Licencia MIT
docs/               Guía de usuario, documentación técnica y notas
packaging/          Plantilla de lanzador .desktop
tests/              Pruebas automáticas (unittest)
```

## Documentación

- [Instalación](INSTALL)
- [Guía de usuario](docs/USER_GUIDE.md)
- [Documentación técnica](docs/TECHNICAL.md)
- [Validación v0.4.0](docs/VALIDATION.md)
- [Historial de cambios](CHANGELOG.md)
- [Roadmap](docs/ROADMAP.md)
- [Contribuir](CONTRIBUTING.md)
- [Seguridad](SECURITY.md)

## Aviso legal

YtDesk es software libre. Descargar contenido de YouTube puede incumplir sus términos de servicio y, según el contenido y el país, la normativa de propiedad intelectual. Usa la aplicación únicamente con contenido sobre el que tengas derechos o permiso, y no redistribuyas lo descargado. El proyecto no aloja ni distribuye contenido.

## Licencia

MIT. Consulta [LICENSE](LICENSE).
