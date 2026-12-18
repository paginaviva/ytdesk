# Changelog

## [0.5.4] - 2026-12-18

### Corregido
- Detección intermitente de pistas de audio: la consulta de información usa ahora las mismas opciones de JavaScript/EJS que la descarga (`--remote-components ejs:github`).
- Si la respuesta de formatos de audio es limitada o atípica (sin idiomas, solo HLS/m3u8, sin `abr` o con notas `dubbed-auto`/`untested`), se reintenta la consulta con el cliente `visionos`; también se reintenta si falla la consulta por defecto.
- La lista de pistas de audio amplía su altura visible para mostrar todas las opciones sin necesidad de desplazarse.

### Añadido
- El log registra las pistas de audio detectadas y las opciones mostradas para cada vídeo.
- Pruebas de la heurística de detección incompleta.

## [0.5.3] - 2026-12-15

### Cambiado
- Al finalizar la descarga, el título del vídeo permanece visible, atenuado: en verde si fue correcta y en rojo si falló.
- La URL permanece visible al finalizar, con el campo deshabilitado.
- El botón «Nueva descarga» elimina tanto el título como la URL.
- En cancelación el título queda atenuado sin color (ni verde ni rojo).

### Notas
- Numeración continuada en 0.5.3; 0.5.2 no se publicó.

## [0.5.1] - 2026-12-15

### Cambiado
- Checkbox «Incluir lista de reproducción completa» movido justo después del título del vídeo y antes del campo de tipo.
- Campo «Tipo» renombrado a «Tipo de descarga».
- Nombres de todos los campos en negrita (URL, Tipo de descarga, Resolución, Calidad MP3, Pista(s) de audio, Subtítulos y Carpeta).

### Documentación
- Guía de usuario actualizada con el nuevo orden y la nomenclatura.

## [0.5.0] - 2026-12-15

### Cambiado
- Reordenada la interfaz: el nombre del vídeo aparece justo debajo de la URL y antes del checkbox de lista.
- Título del vídeo en negrita (hasta 3 líneas con canal, duración y tamaño).
- Checkbox «Incluir lista de reproducción completa» en negrita al marcarse y normal al desmarcarse.

### Añadido
- Máquina de estados de botones: Descargar se activa en verde al mostrar el título y se deshabilita al terminar; Nueva descarga se activa en verde al finalizar.
- Estados: inicial, listo, descargando y finalizado; solo un botón de acción habilitado a la vez.
- Pruebas unitarias de `ui_state_flags()`.

### Documentación
- Guía de usuario y documentación técnica actualizadas con la nueva interfaz y estados.

## [0.4.0] - 2026-12-13

### Añadido
- Selección de pista de audio (original o idioma alternativo disponible) al extraer **Audio MP3** y **Audio M4A**.
- En audio la selección es única (un archivo por descarga); en vídeo se mantiene la multiselección.

### Mejorado
- La UI cambia entre «Pistas de audio» (vídeo) y «Pista de audio» (audio) y ajusta la selección al cambiar de tipo.
- Nueva función `resolve_audio_selection()` y pruebas unitarias para selección y comandos de audio con idioma.

### Verificado
- MP3 en español y en inglés del mismo vídeo multi-audio: duración correcta, verificación OK y PCM distinto (pistas realmente distintas).
- M4A en español: verificación OK con `ba[language=es-419]`.
- Prueba real de usuario con selección de español (`es-US`) en vídeo multi-audio: verificación OK y sin residuos.
- Nota de validación en `docs/VALIDATION.md`.

## [0.3.4] - 2026-12-13

### Documentación
- Añadido `CONTRIBUTING.md` con pautas de contribución.
- Añadido `SECURITY.md` con canal privado mediante GitHub Security Advisories.
- Informe de selección sanitizado (sin referencias internas).
- README con enlaces a contribución y seguridad.

### Notas
- Mismo código funcional que 0.3.3; esta versión publica la documentación actualizada.

## [0.3.3] - 2026-12-13

### Cambiado
- Ruta de descargas por defecto portable: `~/Descargas/descargador-yt` mediante `os.path.expanduser`.
- Documentación de publicación: `INSTALL`, guía de usuario, documentación técnica, roadmap, licencia MIT y plantilla de lanzador.

## [0.3.2] - 2026-12-13

### Cambiado
- Lista de «Pistas de audio» limitada a Español, Catalán, Gallego, Portugués, Inglés e Italiano, como casillas de verificación.
- Se prefiere el código `es-ES` cuando está disponible.

### Corregido
- Icono coherente en escritorio y dock: `WM_CLASS`/`StartupWMClass` = `YtDesk` y mismo icono de tema (`applications-multimedia`).

### Verificado
- MKV multi-audio con pistas `eng`/Inglés y `spa`/Español: contenido distinto (MD5), ambas decodifican y VLC inicia reproducción con cada idioma.

## [0.3.1] - 2026-12-13

### Corregido
- Etiquetas de idioma del audio en vídeos de una sola pista (antes quedaban como `eng`; ahora se reetiquetan con el idioma descargado, p. ej. `spa`).
- Validado sobre una copia del MP4 real: `eng` → `spa` / `Español`.

### Mejorado
- El log de verificación incluye ahora la duración esperada y la tolerancia aplicada.

## [0.3.0] - 2026-12-13

### Añadido
- Nombre de aplicación **YtDesk** y versión visible en el título.
- Log rotativo en `logs/ytdesk.log` dentro del proyecto y botón **Abrir log**.
- Registro de entorno (yt-dlp, ffmpeg, node), comando ejecutado, fases, métricas y errores.
- Solver JavaScript remoto (`--remote-components ejs:github`) y reintentos de red.
- Comprobación de espacio libre antes de descargar.
- Verificación estricta: duración frente al original (`max(2 s, 1 %)`), pistas esperadas y decodificación real.
- Selección múltiple de pistas de audio, `--audio-multistreams` y salida MKV cuando hay varias.
- Corrección de etiquetas de idioma/título de las pistas de audio sin recodificar.
- Documentación (`README.md`) y este `CHANGELOG.md`.

### Corregido
- MP3 truncados o fallidos por retos JS de YouTube sin solver.
- Descargas dadas por válidas sin comprobar duración ni integridad.
- Etiquetas de audio incorrectas en archivos multi-audio.
- Configuración y log consolidados dentro del proyecto; se eliminan los directorios antiguos en `~/.config` y `~/.local/share`.

### Notas
- Los subtítulos se incrustan siempre en vídeo; los archivos sueltos se eliminan.
- Si la verificación falla, no se limpian los archivos y se registra el fallo.
- VLC Android reproduce correctamente MKV con varias pistas de audio.
