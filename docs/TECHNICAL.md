# Documentación técnica de YtDesk

## 1. Arquitectura

YtDesk es una aplicación de un solo archivo (`descargador_yt.py`) con tres capas:

1. **Interfaz GTK3**: ventana, controles, progreso, log en pantalla y diálogos.
2. **Lógica de descarga**: construye y ejecuta el comando de `yt-dlp` en un hilo, sin bloquear la UI.
3. **Verificación y postproceso**: comprueba el archivo final, corrige etiquetas de audio y limpia residuos.

No usa dependencias Python externas: solo biblioteca estándar y PyGObject (`gi`).

## 2. Flujo de una descarga

1. Al salir del campo URL se ejecuta `yt-dlp -J` para obtener metadatos.
2. `_start_download()` valida la entrada, comprueba espacio libre y construye el comando.
3. `_worker()` lanza `yt-dlp` con `start_new_session=True` y lee su salida línea a línea.
4. Al terminar, `_on_finished()`:
   - localiza los archivos nuevos;
   - verifica duración, pistas y decodificación;
   - reetiqueta pistas de audio si es vídeo;
   - limpia residuos solo si la verificación es correcta;
   - actualiza el estado y el log.

## 2.1. Estados de la interfaz

La UI usa una máquina de estados simple (`ui_state`) y la función pura `ui_state_flags()`:

| Estado | Descargar | Cancelar | Nueva descarga | URL | Resto de entradas |
|---|---|---|---|---|---|
| `idle` | No | No | No | Sí | Sí |
| `ready` | Sí (verde) | No | No | Sí | Sí |
| `downloading` | No | Sí | No | No | No |
| `finished` | No | No | Sí (verde) | No | Sí |

- `ready` se alcanza cuando la consulta de metadatos devuelve el título y se muestra en `info_label`.
- `downloading` se activa en `_start_download()`; `finished` al final de `_on_finished()` (éxito, error o cancelación).
- El verde se aplica con la clase CSS `green-action`, añadida solo al botón activo.
- El título del vídeo se muestra con markup Pango (`<b>…</b>`); el resto de datos va en texto normal. El label permite hasta 3 líneas.
- El checkbox de lista usa el `Gtk.Label` interno para alternar negrita al marcarse.
- `result_state` (`None`, `success`, `error`, `cancel`) colorea el título en `_render_info()`: verde en éxito, rojo en error; la etiqueta se atenúa con `set_opacity(0.75)`. En cancelación solo se atenúa.
- Al finalizar, `_on_finished()` conserva `info_label` y la URL (deshabilitada). `_new_download()` limpia ambos y vuelve a `idle`.

## 3. Comando de yt-dlp

Opciones comunes:

- `--newline`, `--no-color`;
- `--remote-components ejs:github` (solver JS remoto);
- `--retries 10`, `--fragment-retries 10`, `--retry-sleep 3`;
- `--js-runtimes node:<ruta>` si hay node;
- `-P <destino> -o "%(title)s [%(id)s].%(ext)s"`.

Vídeo:

```text
-f "bv*[height<=N]+ba[language=xx]+ba[language=yy]/b[height<=N]"
--merge-output-format mp4|mkv
[--remux-video mp4]
[--audio-multistreams]        (si hay más de una pista)
```

Audio:

```text
-f "ba[language=xx]" -x --audio-format m4a
-f "ba[language=xx]" -x --audio-format mp3 --audio-quality <valor>
```

Subtítulos (solo vídeo):

```text
--write-subs --write-auto-subs --embed-subs
--sub-langs es,es-en,en
--sleep-subtitles 1 --sleep-requests 0.5 --ignore-errors
```

Se usan códigos exactos de subtítulos para evitar descargar cientos de traducciones automáticas.

## 4. Verificación

`verify_outputs(paths, kind, expected_duration, expected_audio, expect_subs)`:

- `probe_media()`: `ffprobe -print_format json -show_format -show_streams`.
- Duración: `abs(actual - esperada) <= max(2 s, 1 %)`.
- Pistas: vídeo ≥ 1, audio ≥ esperadas; audio solo: 1 pista de audio y 0 de vídeo.
- Subtítulos ausentes: aviso, no error (para no descartar un vídeo válido por límites de YouTube).
- `decode_test()`: audio completo; vídeo primeros y últimos 10 s con `ffmpeg -f null -`.

La falta de subtítulos se registra como aviso; cualquier fallo de duración, pistas o decodificación es error y conserva los archivos.

## 5. Multi-audio y etiquetas

- `query_video_info()` ejecuta `yt-dlp -J --no-warnings --no-playlist --remote-components ejs:github` (y `--js-runtimes node:<ruta>` si existe node). Si la consulta falla o `info_audio_looks_incomplete()` detecta una respuesta limitada/atípica (sin pistas con idioma, solo m3u8/HLS, sin `abr`, o notas `dubbed-auto`/`untested`), reintenta con `--extractor-args "youtube:player_client=visionos"` y conserva la respuesta con más idiomas de audio.
- `audio_track_options()` agrupa por idioma base y limita a Español, Catalán, Gallego, Portugués, Inglés e Italiano. Prefiere `es-ES` cuando existe.
- La UI usa casillas (`Gtk.CheckButton`) en un `Gtk.ScrolledWindow` de 160 px de alto, suficiente para mostrar todas las opciones admitidas sin desplazamiento.
- `resolve_audio_selection()` decide la selección efectiva:
  - vídeo: multiselección (original + alternativas);
  - audio (MP3/M4A): una sola pista (el idioma alternativo marcado o, si no, el original).
- En audio, los toggles de las casillas son mutuamente excluyentes; al cambiar el tipo se ajusta la selección. `_on_audio_check_toggled` evita dejar cero pistas activas.
- Con varias pistas de vídeo se añade `--audio-multistreams` y se genera MKV.
- Para audio se usa `-f "ba[language=<código>]"` o `ba` si es original sin código.
- `retag_audio_tracks()` rehace el contenedor con `-c copy` y fija `language` y `title`/`handler_name` por pista, sin recodificar.

## 6. Logging y diagnóstico

- `logging.RotatingFileHandler` en `logs/ytdesk.log` (1 MB × 3).
- Registra entorno (yt-dlp, ffmpeg, node), comandos, fases, métricas de verificación y errores con cola de yt-dlp.
- Cada consulta de información registra `original`, `pistas_detectadas` y `opciones` de audio para diagnosticar variaciones de YouTube.
- La UI mantiene además un buffer de las últimas líneas en pantalla.

## 7. Configuración

- `config.json` en el directorio del proyecto.
- Claves: `dest_dir`, `type`, `resolution`, `mp3_quality`, `subtitles`, `playlist`.
- `resolve_dest_dir()` descarta rutas temporales o vacías y usa `~/Descargas/descargador-yt`.

## 8. Versionado

- `APP_VERSION` en el código y título de ventana.
- `CHANGELOG.md` con historial.
- Etiquetas Git y releases en GitHub.

## 9. Pruebas

```bash
python3 -m unittest discover -s tests -v
```

Cubren URL, residuos, subtítulos, agrupación de idiomas, estimación de tamaño y limpieza.

## 10. Limitaciones

- YouTube puede limitar peticiones (403/429); los reintentos y el solver reducen el impacto.
- Audio Opus dentro de MP4/MKV: VLC lo reproduce; otros reproductores antiguos pueden no.
- En listas de reproducción, la verificación por elemento depende de los metadatos disponibles.
- `--ignore-errors` permite que un fallo de subtítulos no aborte el vídeo; la verificación estricta evita dar por bueno un archivo inválido.
