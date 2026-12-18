# Guía de usuario de YtDesk

## 1. Abrir la aplicación

Desde una terminal:

```bash
python3 descargador_yt.py
```

O con el lanzador de escritorio, si lo has instalado (ver [INSTALL](../INSTALL)).

## 2. Interfaz

La ventana se organiza de arriba abajo (todos los nombres de campo se muestran en negrita):

1. **URL**: enlace del vídeo o de la lista.
2. **Nombre del vídeo**: justo debajo de la URL se muestra el título (en negrita), canal, duración y tamaño aproximado (hasta 3 líneas). Se actualiza al salir del campo URL.
3. **Incluir lista de reproducción completa**: casilla justo después del título; al marcarla, su texto se muestra en negrita para avisar.
4. **Tipo de descarga**: Vídeo MP4, Audio M4A o Audio MP3.
5. **Resolución**: solo para vídeo (máxima, 2160p, 1440p, 1080p, 720p, 480p, 360p).
6. **Calidad MP3**: solo para Audio MP3 (VBR ~V0, 320, 256, 192, 128 kbps).
7. **Pistas de audio**: casillas con los idiomas disponibles.
8. **Subtítulos**: solo para vídeo (Español + original, solo español, solo original).
9. **Carpeta**: destino de las descargas.
10. Botones **Descargar**, **Cancelar**, **Nueva descarga** y **Abrir log**.
11. Barra de progreso y registro de actividad.

### Estados de los botones

| Estado | Descargar | Cancelar | Nueva descarga |
|---|---|---|---|
| Sin URL o consultando | Deshabilitado | Deshabilitado | Deshabilitado |
| Título mostrado (listo) | **Habilitado (verde)** | Deshabilitado | Deshabilitado |
| Descargando / convirtiendo | Deshabilitado | Habilitado | Deshabilitado |
| Descarga finalizada | Deshabilitado | Deshabilitado | **Habilitado (verde)** |

- **Descargar** solo se activa (en verde) cuando hay una URL válida y se ha mostrado el título.
- Al finalizar la descarga o conversión, **Descargar** queda deshabilitado y **Nueva descarga** se activa en verde.
- Al finalizar, el **título del vídeo permanece visible**, atenuado: en **verde** si la descarga fue correcta y en **rojo** si falló. En cancelación queda atenuado sin color.
- La **URL permanece visible** al finalizar, pero el campo queda **deshabilitado**.
- **Abrir log** permanece disponible para revisar el diagnóstico.

## 3. Descargar un vídeo

1. Pega la URL.
2. Elige **Tipo de descarga** → **Vídeo MP4**.
3. Selecciona la resolución.
4. Deja «Original / predeterminado» si no necesitas otra pista.
5. Elige los subtítulos.
6. Pulsa **Descargar**.

El archivo se guarda como `Título [ID].mp4`.

### Varias pistas de audio

Marca una o varias casillas de **Pistas de audio**. Con más de una:

- el archivo final será **MKV** (recomendado para VLC);
- cada pista queda etiquetada con su idioma y nombre;
- en VLC puedes cambiar de pista desde *Audio → Pista de audio*.

La lista solo muestra Español, Catalán, Gallego, Portugués, Inglés e Italiano cuando están disponibles en el vídeo. «Original / predeterminado» siempre representa la pista principal.

## 4. Descargar solo audio

- **Audio M4A**: conserva el audio sin recodificar (recomendado para calidad).
- **Audio MP3**: recodifica; elige la calidad antes de descargar.

### Elegir el idioma del audio

Cuando el vídeo tiene varias pistas (doblajes), la lista **Pista de audio** permite elegir cuál extraer:

- En **Audio MP3** y **Audio M4A** la selección es **única**: marcar un idioma desmarca «Original / predeterminado» y viceversa.
- Por defecto se usa la pista original.
- En **Vídeo MP4** se pueden marcar varias pistas (se genera MKV con todas).

La lista solo muestra los idiomas disponibles en el vídeo (dentro de español, catalán, gallego, portugués, inglés e italiano). Si una consulta devuelve formatos de audio limitados, la aplicación reintenta automáticamente y deja las pistas detectadas en el log. Si eliges un idioma alternativo, el MP3/M4A resultante contiene esa pista.

El archivo se guarda como `Título [ID].m4a` o `.mp3`.

## 5. Subtítulos

En vídeo, YtDesk descarga y **incrusta** los subtítulos. Opciones:

- **Español + original (recomendado)**: intenta español y el idioma original.
- **Solo español**.
- **Solo original**.

Los archivos sueltos de subtítulos se borran tras incrustarlos. Si YouTube limita la descarga (HTTP 429), el vídeo se conserva y se muestra un aviso.

## 6. Verificación

Antes de marcar la descarga como válida, YtDesk comprueba:

- que el archivo existe, no está vacío y es legible;
- que la duración coincide con la original (tolerancia `max(2 s, 1 %)`);
- que están las pistas esperadas;
- que el archivo decodifica sin errores.

Estados posibles:

- **Descarga completada y verificada. Archivo listo.**
- **Descarga completada y verificada, con avisos.** (por ejemplo, sin subtítulos)
- **Error: … No se limpiaron los archivos.**

En caso de error, los archivos se conservan para diagnóstico y el fallo queda en el log.

## 7. Cancelar y nueva descarga

- **Cancelar** detiene yt-dlp y ffmpeg y limpia los residuos de esa descarga.
- **Nueva descarga** limpia residuos, **elimina el título y la URL**, y deja la app lista para otra descarga sin reiniciar.

## 8. Log

El log está en `logs/ytdesk.log` dentro del proyecto. Puedes abrirlo con el botón **Abrir log**. Incluye versión, herramientas, URL, opciones, comando, fases, métricas de verificación y errores.

## 9. Problemas frecuentes

- **Falla la descarga:** actualiza yt-dlp (`pipx upgrade yt-dlp`) y comprueba `node` o `deno`.
- **No hay MP3 ni fusión de alta resolución:** revisa `ffmpeg` y `ffprobe`.
- **No se incrustan subtítulos:** puede ser un límite temporal de YouTube; revisa el aviso y el log.
- **VLC no muestra los idiomas:** usa el archivo MKV generado con multi-audio; en VLC, *Audio → Pista de audio*.
- **La app no abre:** comprueba GTK3/PyGObject con `python3 -c "import gi"`.

## 10. Aviso legal

Descarga únicamente contenido sobre el que tengas derechos o permiso. No redistribuyas lo descargado. Consulta el aviso legal del [README](../README.md).
