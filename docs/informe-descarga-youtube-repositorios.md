# Repositorios de GitHub para descargar vídeo y audio de YouTube

**Fecha del informe:** 10 de diciembre de 2026
**Ámbito:** descarga local en Linux, uso personal y esporádico (dos o tres descargas al día como máximo), contenido público.
**Formato solicitado:** MP4 u otro contenedor de vídeo a la resolución disponible o elegida, y audio en MP3 o M4A.
**Preferencia:** Python, línea de comandos como uso principal y aplicación de escritorio con interfaz gráfica como opción deseable.

---

## 1. Resumen ejecutivo

El ecosistema de descarga de YouTube no está formado por proyectos independientes que compitan entre sí: casi todos los programas de la lista son envoltorios de un único motor, **yt-dlp**. Ese detalle cambia la forma de elegir, porque la calidad real de la descarga depende de yt-dlp y no de la interfaz. Los demás proyectos aportan comodidad, no capacidad de descarga.

La recomendación para el caso descrito es:

| Necesidad | Opción recomendada | Motivo |
| --- | --- | --- |
| Uso principal por línea de comandos | **yt-dlp** | Es el motor, el más actualizado y el que resuelve los cambios de YouTube. MP4 a resolución original, MP3 y M4A. |
| Interfaz de escritorio en Linux, en Python | **Tartube** | GUI completa en Python 3 y GTK 3, con paquete `.deb`, conversión a audio y modo clásico para descargas sueltas. |
| Interfaz de escritorio sencilla | **Video Downloader (Unrud)** | GTK, disponible en Flathub, convierte a MP3, pensada para pegar una URL y descargar. |
| Interfaz de escritorio con acabado más cuidado | **Parabolic** | La opción más pulida para GNOME y Flathub, aunque está escrita en C#, no en Python. |
| Acceso desde el navegador | **MeTube** | Interfaz web autoalojada en Docker, útil solo si se quiere descargar desde otro dispositivo. |

Descartado como opción principal: los proyectos con una a cuatro estrellas y pocos envíos, que no ofrecen garantías de mantenimiento, y el envoltorio `dsymbol/yt-dlp-gui`, que su autor ha archivado.

---

## 2. Método y trazabilidad

**Consultas realizadas** (WebSearch y WebFetch):

- `github yt-dlp GUI frontend python linux`
- `site:github.com youtube downloader python "yt-dlp" stars`
- `best yt-dlp GUI Linux 2026 desktop application github`
- `github youtube to mp3 converter python m4a downloader self-hosted`
- `yt-dlp "--audio-format" mp3 m4a ffmpeg documentation post-processing`

**Verificación de datos:** los valores de la tabla comparativa (estrellas, lenguaje, licencia, fecha del último envío y marca de archivado) se han leído en la API de GitHub (`https://api.github.com/repos/{propietario}/{repositorio}`) el 10 de diciembre de 2026. Las funcionalidades de cada ficha proceden del `README` oficial del propio repositorio o de la página del manual de yt-dlp, no de la descripción de terceros.

**Lo que no se ha hecho:** no se ha instalado ni ejecutado ningún programa, y no se ha realizado ninguna descarga de prueba, tal como se acordó. Por tanto, el rendimiento real y el comportamiento frente a YouTube no están comprobados en este informe; solo se recoge lo que cada proyecto declara y lo que la API confirma.

**Sobre ExternalScout:** se ha prescindido de él porque su función es recuperar documentación de librerías y frameworks a través de Context7, y estos candidatos son aplicaciones, no librerías. Su documentación vive en el propio repositorio. Se ha usado WebFetch sobre los `README` y WebSearch para el rastreo, que es lo que el plan preveía como alternativa.

**Advertencia de exactitud:** en las búsquedas aparecen cifras de estrellas desactualizadas (por ejemplo, 141 000 para yt-dlp o 12 000 para MeTube). Las cifras de este informe son las de la API en la fecha indicada.

---

## 3. Tabla comparativa

Datos verificados el 10 de diciembre de 2026.

| Repositorio | Interfaz | Lenguaje | Licencia | Estrellas | Último envío | Estado |
| --- | --- | --- | --- | ---: | --- | --- |
| `yt-dlp/yt-dlp` | CLI | Python | Unlicense | 213 759 | 2026-12-06 | Activo |
| `alexta69/metube` | Web (Docker) | Python | AGPL-3.0 | 15 445 | 2026-12-10 | Activo |
| `aandrew-me/ytDownloader` | Escritorio | JavaScript (Electron) | GPL-3.0 | 10 825 | 2026-12-09 | Activo |
| `jely2002/youtube-dl-gui` | Escritorio | Rust (Tauri) | AGPL-3.0 | 9 849 | 2026-10-31 | Activo |
| `NickvisionApps/Parabolic` | Escritorio | C# (.NET, GTK 4) | MIT | 7 936 | 2026-12-06 | Activo |
| `axcore/tartube` | Escritorio | Python (GTK 3) | LGPL-2.1 | 3 238 | 2026-11-22 | Activo |
| `oleksis/youtube-dl-gui` | Escritorio | Python (wxPython) | Unlicense | 2 113 | 2025-09-13 | Activo, con pausa |
| `dsymbol/yt-dlp-gui` | Escritorio | Python (PySide6) | Unlicense | 1 453 | 2026-03-02 | **Archivado** |
| `Unrud/video-downloader` | Escritorio | Python (GTK) | GPL-3.0 | 1 245 | 2026-12-07 | Activo |
| `MattBlackOnly/TubeTube` | Web (Docker) | Python | GPL-3.0 | 677 | 2026-12-08 | Activo |
| `ytdl-patched/ytdl-patched` | CLI | Python | Unlicense | 640 | 2026-11-08 | Activo |
| `NX1X/yt-dlp-studio` | Escritorio | Python (PySide6) | Apache-2.0 | 4 | 2026-12-08 | Beta |
| `datadamorte/dropdlp` | Escritorio | Python (PyQt5) | MIT | 1 | 2026-10-04 | Activo, incipiente |
| `KingYes/yt-dlp-gui` | Escritorio | Python (CustomTkinter) | MIT | 1 | 2026-08-20 | Incipiente |
| `Plutoeat/yt-dlp-gui` | Escritorio | Python (PySide6) | MIT | 1 | 2026-04-11 | Incipiente |

---

## 4. Fichas por candidato

### 4.1. yt-dlp — el motor que usan casi todos

**Repositorio:** `https://github.com/yt-dlp/yt-dlp`
**Interfaz:** línea de comandos. Dispone de una API de Python (`from yt_dlp import YoutubeDL`).
**Licencia:** Unlicense (dominio público).

**Funcionalidades más significativas**

- Descarga de vídeo y audio de «miles de sitios», según su propia descripción, con YouTube como caso principal.
- Selección de formato por resolución, códec y contenedor: permite bajar la resolución original disponible o la que se indique con `-f` y `-S`.
- Extracción de audio y conversión con `-x --audio-format`; el manual enumera `best`, `aac`, `alac`, `flac`, `m4a`, `mp3`, `opus`, `vorbis` y `wav`.
- Control de calidad de audio con `--audio-quality`, de 0 (mejor) a 10, o con una tasa de bits concreta, por ejemplo `320K`.
- Atajos predefinidos (`-t mp3`, `-t mp4`, `-t mkv`, entre otros) que agrupan varias opciones en una.
- Subtítulos (`--write-subs`, `--write-auto-subs`, `--sub-langs`, `--embed-subs`), miniaturas (`--write-thumbnail`, `--embed-thumbnail`) y metadatos (`--embed-metadata`).
- Listas de reproducción y canales con selección de elementos (`-I`), archivo de descargas para no repetir (`--download-archive`) y reanudación de descargas interrumpidas.
- Cookies de navegador (`--cookies-from-browser`) para contenido que las requiera, aunque en este caso no son necesarias.

**Características más relevantes**

- Es el proyecto de referencia y el que recibe correcciones cuando YouTube cambia. Su versión se fecha con el calendario; la última publicada que consta es la 2026.11.23 y el repositorio registra envíos el 6 de diciembre de 2026.
- Necesita **ffmpeg y ffprobe** para unir los flujos de vídeo y audio de alta resolución y para convertir el audio. Sin ellos, la descarga en MP4 de calidad alta y la conversión a MP3 o M4A no funcionan.
- En las versiones recientes usa un intérprete de JavaScript para resolver los desafíos de YouTube: el manual indica que `deno` está habilitado por defecto y la documentación de Tartube lo señala como requisito para las descargas de YouTube.
- Instalación en Linux por binario oficial, por `pip`/`pipx` o por el gestor de paquetes de la distribución. La actualización es el punto crítico: conviene actualizarlo antes de cada tanda de descargas.
- Ofrece configuración permanente mediante archivo (`~/.config/yt-dlp/config`), útil para fijar el formato, la ruta y la calidad de audio.

**Limitaciones**

- No tiene interfaz gráfica. Toda la comodidad depende de la línea de comandos o de un envoltorio.
- La sintaxis de selección de formatos tiene curva de aprendizaje, aunque los atajos `-t` la reducen mucho.

**Veredicto:** es la elección principal y, en la práctica, obligatoria. Cualquier interfaz de la lista lo necesita instalado o lo incorpora.

---

### 4.2. Tartube — la GUI completa en Python para Linux

**Repositorio:** `https://github.com/axcore/tartube`
**Interfaz:** aplicación de escritorio, Python 3 y GTK 3. También tiene un modo clásico simplificado.
**Licencia:** LGPL-2.1.

**Funcionalidades más significativas**

- Interfaz gráfica sobre youtube-dl, yt-dlp y descargadores compatibles.
- Dos formas de trabajo: una base de datos con canales, listas de reproducción y carpetas, y un **modo clásico** en el que se pega una URL, se elige destino y formato, y se descarga sin más.
- Conversión a audio: permite conservar solo el audio en lugar del vídeo completo.
- Descargas programadas, perfiles y opciones de descarga por carpetas.
- Gestión de listas y canales, detección de vídeos retirados y archivo de copias.
- Descarga de subtítulos, miniaturas y metadatos; corte y división de vídeos; detección de emisiones en directo.

**Características más relevantes**

- Versión estable declarada en su `README`: **v2.5.253, del 27 de octubre de 2026**. El repositorio registra actividad el 22 de noviembre de 2026.
- Paquetes oficiales `.deb` para Debian y Ubuntu, `.rpm` para Fedora, instalación por PyPI y paquete AUR para Arch. Es la opción con mejor empaquetado para Linux de la lista.
- Requiere GTK 3, `requests` y un descargador (youtube-dl o yt-dlp). Recomienda ffmpeg para la conversión a audio, la alta resolución y el corte de vídeo, y Deno para las descargas de YouTube.
- Está pensada para gestión de biblioteca, no solo para descargas sueltas: si solo se van a bajar dos o tres vídeos al día, buena parte de su potencia sobra.

**Limitaciones**

- Es la más pesada de las interfaces: base de datos, carpetas del sistema y bastantes opciones.
- La interfaz GTK 3 no es tan moderna como la de Parabolic.
- Si se usa solo el modo clásico, se paga el coste de instalación de una aplicación grande.

**Veredicto:** la mejor opción si se quiere una GUI **en Python** y con paquete nativo para Debian o Ubuntu. Para descargas esporádicas, conviene usar su modo clásico y no configurar la biblioteca.

---

### 4.3. Video Downloader (Unrud) — sencillez en GTK

**Repositorio:** `https://github.com/Unrud/video-downloader`
**Interfaz:** aplicación de escritorio GTK.
**Licencia:** GPL-3.0.

**Funcionalidades más significativas**

- Descarga de vídeos de YouTube y otros sitios con una interfaz sencilla.
- **Conversión de vídeos a MP3**, según su `README`.
- Descarga de vídeos sueltos o listas de reproducción completas.
- Selección automática del formato según la calidad solicitada.
- Compatibilidad con vídeos privados y protegidos por contraseña, aunque no es el caso de uso previsto.
- Subtítulos automáticos configurables mediante GSettings.

**Características más relevantes**

- Escrita en Python y basada en yt-dlp.
- Distribución principal por **Flathub**, con paquetes alternativos en Snap, Fedora y AUR. Es la vía más cómoda para instalarla en un escritorio Linux sin tocar Python del sistema.
- Repositorio activo: 1 245 estrellas y envío el 7 de diciembre de 2026.
- Interfaz minimalista: pegar la URL, elegir calidad y descargar.

**Limitaciones**

- La conversión a audio que documenta es a MP3; no he verificado que ofrezca M4A desde la interfaz.
- 205 incidencias abiertas, muchas de ellas probablemente heredadas; conviene revisarlas antes de confiar en ella para un uso intensivo.
- Menos opciones avanzadas que Tartube: no es una herramienta de gestión de biblioteca.

**Veredicto:** la GUI más sencilla y ligera en Python para Linux. Buena segunda opción si Tartube parece excesiva.

---

### 4.4. Parabolic — la GUI más pulida, aunque no es Python

**Repositorio:** `https://github.com/NickvisionApps/Parabolic`
**Interfaz:** aplicación de escritorio con dos variantes: GNOME (GTK 4 y libadwaita) y Windows (WinUI).
**Licencia:** MIT.

**Funcionalidades más significativas**

- Descarga desde cientos de sitios mediante yt-dlp.
- Formatos de salida declarados en su `README`: **mp4, webm, mp3, opus, flac y wav**.
- Varias descargas simultáneas.
- Descarga de metadatos y subtítulos.
- Extensiones para Firefox y Chrome que envían la URL a la aplicación.

**Características más relevantes**

- Distribución en **Flathub** para Linux, además de instaladores para Windows y macOS. Es la instalación más limpia de toda la lista en un escritorio GNOME.
- Proyecto activo y con buena salud: 7 936 estrellas, envío el 6 de diciembre de 2026, 397 bifurcaciones.
- Escrita en C# sobre .NET 10, no en Python. Para el usuario eso es indiferente si solo la usa, y relevante si pretende modificarla o adaptarla.
- Incluye un aviso legal sobre derechos de autor en su propia documentación.

**Limitaciones**

- No es Python.
- Requiere Flatpak o las dependencias de GNOME si se compila.
- No permite el control fino de yt-dlp que sí ofrecen Tartube o la línea de comandos.

**Veredicto:** si la prioridad es una aplicación de escritorio agradable y bien integrada en Linux, es la mejor de la lista. Si la prioridad es Python, queda detrás de Tartube y de Unrud.

---

### 4.5. MeTube — descarga desde el navegador

**Repositorio:** `https://github.com/alexta69/metube`
**Interfaz:** aplicación web autoalojada; se ejecuta en Docker.
**Licencia:** AGPL-3.0.

**Funcionalidades más significativas**

- Interfaz web para pegar enlaces y descargar vídeo, audio, subtítulos y miniaturas.
- Vídeos sueltos, listas de reproducción y canales completos.
- Suscripciones a canales y listas, que encolan las novedades.
- Elección por descarga de calidad, formato y carpeta; presets de opciones de yt-dlp y opciones globales.
- Directorio separado para audio (`AUDIO_DOWNLOAD_DIR`).
- Plantillas de nombre y de carpetas; límite de elementos por lista; varias descargas simultáneas (tres por defecto).
- Actualización automática de yt-dlp, incluida la compilación nocturna.

**Características más relevantes**

- Una sola orden de Docker para ponerla en marcha: `docker run -d -p 8081:8081 -v /ruta/descargas:/downloads ghcr.io/alexta69/metube`.
- Imágenes multiarquitectura (amd64 y arm64), también en Docker Hub.
- Proyecto muy activo: 15 445 estrellas y envío el mismo día del informe.
- Está diseñada para un servidor, no para un escritorio. En este caso, el servidor podría ser un equipo local o un servidor doméstico.

**Limitaciones**

- Exige Docker y mantener el contenedor actualizado; para dos o tres descargas al día es infraestructura de más.
- Licencia AGPL-3.0: si en el futuro se modifica y se ofrece como servicio, obliga a publicar el código. Para uso personal no plantea problema.
- La seguridad de la interfaz web y de las cookies recae en quien la despliega.

**Veredicto:** solo tiene sentido si se quiere descargar desde el móvil u otro equipo de la red. Para uso local, sobra.

---

### 4.6. TubeTube — descarga web orientada a música

**Repositorio:** `https://github.com/MattBlackOnly/TubeTube`
**Interfaz:** aplicación web en Docker, con interfaz adaptada a móvil.
**Licencia:** GPL-3.0.

**Funcionalidades más significativas**

- Descarga de audio o vídeo desde una interfaz web.
- Configuración por carpetas mediante `settings.yaml`: por ejemplo, `Music` en MP3 y `Podcast` en M4A, con identificadores de formato de yt-dlp.
- Subtítulos: escritura en archivo aparte o incrustados, con opción de recurrir a los automáticos.
- Descargas multihilo y soporte de emisiones en directo.
- Organización por álbum y plantilla de nombre para lanzamientos de YouTube Topic.
- Actualización automática de yt-dlp, diaria y a una hora configurable.

**Características más relevantes**

- 677 estrellas y envío el 8 de diciembre de 2026; el proyecto está vivo.
- Se despliega con `docker-compose` y volúmenes por carpeta (`General`, `Music`, `Podcast`, `Video`).
- Variables de entorno para códec preferido, idioma, formato de subtítulos y número de hilos.
- Está claramente orientada a música y pódcast, no a vídeo suelto ocasional.

**Limitaciones**

- La configuración se hace por archivo, no por formulario; no es una herramienta «para principiantes».
- Requiere Docker.
- La selección de formato se expresa con identificadores de yt-dlp, lo que exige consultarlos antes.

**Veredicto:** interesante si el uso principal fuera música, con carpetas separadas para MP3 y M4A. Para el caso descrito, MeTube es más general y mejor mantenida.

---

### 4.7. yt-dlp Studio (NX1X) — GUI reciente en PySide6

**Repositorio:** `https://github.com/NX1X/yt-dlp-studio`
**Interfaz:** aplicación de escritorio en Python y PySide6 (Qt 6).
**Licencia:** Apache-2.0.

**Funcionalidades más significativas**

- Descarga de un vídeo, una lista o un canal completo.
- Calidades declaradas: mejor disponible, 8K, 4K, 2K, 1080p, 720p, 480p y 360p.
- Contenedores: MP4, MKV, WebM o automático.
- Audio: **MP3, M4A, OPUS, FLAC, WAV o Vorbis**, a 320, 256, 192 o 128 kbps.
- Cola de hasta tres descargas simultáneas, que se conserva al reiniciar.
- Historial y subtítulos.

**Características más relevantes**

- Paquetes para Linux en `.deb`, `.rpm`, `.AppImage` y `.tar.gz`; requiere glibc 2.35 o posterior, lo que cubre Ubuntu 22.04, Debian 12, Fedora 36 y distribuciones posteriores.
- Permite ejecutarse desde el código con Python 3.11 o posterior. Es la única de las GUIs pequeñas que declara requisitos de sistema con precisión.
- Estado declarado: **beta pública, versión 0.4.0**. Solo YouTube está oficialmente soportado y probado.
- Solo cuatro estrellas y creada en octubre de 2025: es un proyecto joven.

**Limitaciones**

- Madurez baja y comunidad mínima. No hay historial suficiente para saber si sobrevivirá a los cambios de YouTube.
- Beta declarada por su propio autor.
- Al ser un envoltorio, su supervivencia depende de actualizar yt-dlp.

**Veredicto:** es la GUI en Python que mejor encaja en requisitos (MP3 y M4A con tasas de bits, paquete `.deb`), pero su juventud impide recomendarla como opción principal. Merece seguimiento.

---

### 4.8. Open Video Downloader (jely2002) — alternativa no Python muy popular

**Repositorio:** `https://github.com/jely2002/youtube-dl-gui`
**Interfaz:** aplicación de escritorio multiplataforma (Tauri y Vue).
**Licencia:** AGPL-3.0.

**Funcionalidades más significativas**

- Descarga de vídeo o solo audio.
- Subtítulos y metadatos automáticos.
- Elección de resolución, tasa de fotogramas y contenedor (MP4 o MKV).
- Listas de reproducción completas.
- Cola inteligente que reparte varias descargas.
- Autenticación por cookies, autenticación básica y contraseña de vídeo.
- Actualización automática de la aplicación y de yt-dlp.

**Características más relevantes**

- 9 849 estrellas y envío el 31 de octubre de 2026; es uno de los proyectos más populares del sector.
- Escrito en Rust y TypeScript, no en Python.
- Instaladores para Windows, macOS y Linux en su página de versiones.

**Limitaciones**

- No es Python y su pila tecnológica es más pesada.
- Licencia AGPL-3.0.
- Interfaz basada en web (Tauri), con consumo de recursos mayor que una GUI nativa.

**Veredicto:** buena alternativa si se acepta renunciar a Python. Para Linux, Parabolic está mejor integrada.

---

### 4.9. youtube-dlg (oleksis) — el clásico de wxPython

**Repositorio:** `https://github.com/oleksis/youtube-dl-gui`
**Interfaz:** aplicación de escritorio wxPython.
**Licencia:** Unlicense.

**Funcionalidades más significativas**

- Interfaz gráfica multiplataforma para youtube-dl.
- El backend por defecto es **yt-dlp**; se puede cambiar a youtube-dl en Ajustes.
- Selección de formato y calidad a través de las opciones del descargador.
- Procesamiento posterior con ffmpeg, que es opcional.

**Características más relevantes**

- Es la bifurcación mantenida del proyecto original de MrS0m30n3, que acumula 9 432 estrellas pero cuyo último envío data del 6 de diciembre de 2022.
- Versión declarada: 1.8.5. Se distribuye por Snap, Microsoft Store, `winget` y PyPI.
- 2 113 estrellas y último envío el 13 de septiembre de 2025: lleva meses sin actividad, aunque sigue funcionando mientras yt-dlp se actualice por separado.

**Limitaciones**

- Depende de wxPython, cuya instalación en Linux es más laboriosa que la de GTK o Qt.
- Sin actividad reciente; la interfaz no evoluciona.
- No detalla en su `README` las opciones de audio; habría que comprobarlas en la aplicación.

**Veredicto:** histórica y funcional, pero con mantenimiento en pausa. No es la primera opción.

---

### 4.10. ytdl-patched — bifurcación de yt-dlp con extras

**Repositorio:** `https://github.com/ytdl-patched/ytdl-patched`
**Interfaz:** línea de comandos.
**Licencia:** Unlicense.

**Funcionalidades más significativas**

- Bifurcación de yt-dlp «con algunas funciones más», según su descripción.
- Conserva la interfaz de línea de comandos y las opciones de yt-dlp.

**Características más relevantes**

- 640 estrellas y envío el 8 de noviembre de 2026.
- Rama por defecto `ytdlp`, separada de la de yt-dlp.

**Limitaciones**

- Al ser una bifurcación, recibe las correcciones de YouTube con retraso respecto al original.
- No aporta nada imprescindible para el caso descrito.

**Veredicto:** solo tiene sentido si se necesita alguna función concreta que no esté en yt-dlp. Para uso general, el original.

---

### 4.11. dropdlp, KingYes y Plutoeat — GUIs incipientes

Estos tres proyectos cumplen los requisitos sobre el papel, pero su madurez es insuficiente para recomendarlos.

**dropdlp** (`https://github.com/datadamorte/dropdlp`): PyQt5, MIT, una estrella. Presets de calidad, contenedores MP4/MKV/WEBM, audio en **mp3, m4a, wav y flac**, subtítulos, miniaturas, listas, cookies de navegador, actualización automática de yt-dlp y compilaciones portables para Linux. Buen diseño de funciones, pero 22 envíos, última actualización el 4 de octubre de 2026 y una sola estrella.

**KingYes/yt-dlp-gui** (`https://github.com/KingYes/yt-dlp-gui`): CustomTkinter, MIT, una estrella, creado en mayo de 2026. Declara una lista de funciones muy amplia (cola persistente, capítulos, secciones, conversión a MP4/MKV/WebM/MP3/AAC/FLAC/WAV/OGG, integración con el sistema). La amplitud de la lista frente a su juventud y a su única estrella invita a la cautela.

**Plutoeat/yt-dlp-gui** (`https://github.com/Plutoeat/yt-dlp-gui`): PySide6, MIT, una estrella. Presets (mejor MP4, 720p, 1080p, MP3, FLAC, con subtítulos), previsualización de formatos, reanudación, historial y más de 50 opciones de yt-dlp. Requiere Python 3.13 o posterior, lo que limita su instalación en distribuciones conservadoras.

**Veredicto común:** útiles como banco de pruebas, no como herramienta de confianza.

---

## 5. Candidatos descartados y motivo

| Repositorio | Motivo del descarte |
| --- | --- |
| `dsymbol/yt-dlp-gui` | **Archivado por su autor** el 2 de marzo de 2026. Aunque tiene 1 453 estrellas, no recibirá correcciones. |
| `MrS0m30n3/youtube-dl-gui` | Proyecto original de youtube-dlg; último envío el 6 de diciembre de 2022. Se usa su bifurcación de oleksis. |
| `milnet01/ytdlp-gui` | Tkinter, cero estrellas, tres envíos y creado en mayo de 2026. Sin comunidad. |
| `Nebula953/YT-DLP-GUI` | Cero estrellas, cuatro envíos, creado en julio de 2026. |
| `RgeditV1/yt-dlp-linux-gui` | Tres estrellas; su `README` reconoce que la barra de progreso, las listas y la configuración persistente están pendientes. |
| `philr7919/yt-dlp-gui` | Cuatro envíos. Insuficiente para evaluar mantenimiento. |
| `SudhanshuMatrix/gui-yt-dlp` | PySide6 con diseño cuidado (instalador `.deb` y binario portable), pero sin datos de comunidad que permitan valorarlo. Candidato a revisar más adelante. |
| `aliencaocao/ytdlp-gui` | Tkinter puro y 32 estrellas, pero su propio `README` lo describe como «early development». |
| `imsyy/yt-dlp-gui` | Tauri y Vue, no Python. Interfaz atractiva; misma objeción que a las demás pilas web. |
| `BKSalman/ytdlp-gui` | Rust, GPL-3.0. No Python. |
| `aluukill/YTm3` | Aplicación Flask para MP3, local. Correcta como ejemplo, pero limita a audio y a MP3. |
| `Musyonchez/youtube-downloader` | Aplicación web autoalojada para MP3; misma limitación y menos recorrido. |
| `l0n3m4n/yt2mp3` | Script CLI para MP3/FLAC/WAV, una estrella. Interesante como script, no como herramienta. |
| `epsill0n/ytdown` | Descargador mínimo con API de Python y formatos MP3/M4A/MP4/WebM/FLAC/WAV/OGG, pero dos envíos. |
| `M-Salman-khan/YouTube_Downloader_Toolkit` | CLI en Python con calidades hasta 8K y MP3 a 192 kbps; útil como referencia de código. |
| `TheFatPanda-Dev/youtube-to-mp3-docker` | Contenedor Flask para MP3, orientado a NAS Synology. Específico y limitado a audio. |
| `MrKyrios/YT2MP3` | Depende de una API externa de pago (RapidAPI), no de yt-dlp. No encaja. |

---

## 6. Notas operativas

### 6.1. Dependencias que hay que prever

| Componente | Para qué sirve | Observación |
| --- | --- | --- |
| `ffmpeg` y `ffprobe` | Unir vídeo y audio de alta resolución; convertir a MP3, M4A, FLAC y otros | Sin ellos, MP4 de calidad alta y la conversión de audio no funcionan. En Debian y Ubuntu: `sudo apt install ffmpeg`. |
| `deno` | Intérprete de JavaScript que yt-dlp usa para resolver los desafíos de YouTube | El manual de yt-dlp lo trae habilitado por defecto; la documentación de Tartube lo señala como requisito. |
| `yt-dlp` actualizado | Motor de descarga | Es lo primero que hay que actualizar cuando una descarga falla. |

### 6.2. Actualización

YouTube cambia con frecuencia y yt-dlp publica versiones con la misma frecuencia. La rutina sensata es actualizar antes de cada tanda:

```bash
yt-dlp -U                 # si se instaló el binario
pipx upgrade yt-dlp       # si se instaló con pipx
```

Las GUIs que incorporan yt-dlp (MeTube, TubeTube, dropdlp, Open Video Downloader) lo actualizan por su cuenta; las que lo usan del sistema (Tartube, Unrud, youtube-dlg) dependen de que se actualice aparte.

### 6.3. Comandos verificados en el manual de yt-dlp

Listar los formatos disponibles de un vídeo:

```bash
yt-dlp -F "https://www.youtube.com/watch?v=IDENTIFICADOR"
```

Descargar el mejor MP4 disponible, con la resolución original:

```bash
yt-dlp -t mp4 "https://www.youtube.com/watch?v=IDENTIFICADOR"
```

El atajo `-t mp4` equivale a `--merge-output-format mp4 --remux-video mp4` con ordenación que prefiere H.264 y AAC.

Elegir una resolución concreta, por ejemplo 1080p:

```bash
yt-dlp -f "bv*[height<=1080]+ba/b[height<=1080]" --merge-output-format mp4 "URL"
```

Extraer audio en MP3 a la mejor calidad variable:

```bash
yt-dlp -x --audio-format mp3 --audio-quality 0 "URL"
```

Extraer audio en M4A:

```bash
yt-dlp -x --audio-format m4a "URL"
```

Descargar con subtítulos en español, incrustados en el MP4:

```bash
yt-dlp -t mp4 --write-subs --sub-langs "es.*" --embed-subs "URL"
```

Guardar en una carpeta concreta y con una plantilla de nombre:

```bash
yt-dlp -t mp4 -P "/home/usuario/Vídeos" -o "%(title)s [%(id)s].%(ext)s" "URL"
```

### 6.4. Formato de audio: MP3 frente a M4A

- **M4A**: cuando el audio de origen ya es AAC en contenedor MP4, el paso a M4A no exige recodificar y conserva la calidad. yt-dlp y FFmpeg hacen esa operación sin pérdida cuando el flujo lo permite.
- **MP3** implica recodificación; con `--audio-quality 0` se usa la mejor calidad variable de FFmpeg, pero siempre hay una generación de pérdida.
- Para escuchar en equipos antiguos o en reproductores que no admiten AAC, MP3 es la opción segura. Para conservar la calidad, M4A.

### 6.5. Sobre el contenido público y las cookies

El caso descrito no necesita cookies: no hay contenido de edad restringida ni de miembros. Por tanto, no hay que exponer credenciales de la cuenta de Google ni guardar un archivo `cookies.txt`. Es una ventaja de seguridad que conviene mantener.

### 6.6. Marco legal

Las herramientas de esta lista son software libre y su existencia es legal. Otra cosa es el uso: descargar vídeos de YouTube puede incumplir las condiciones de servicio de la plataforma y, según el contenido y el país, la normativa de propiedad intelectual. Para uso personal y pruebas, el riesgo práctico es bajo, pero conviene tenerlo presente y no redistribuir lo descargado. Varios proyectos (Parabolic, por ejemplo) incluyen su propio aviso legal.

---

## 7. Recomendación final

1. **Instalar yt-dlp como base.** Es el motor, se actualiza con frecuencia y cubre MP4 a resolución original, MP3 y M4A. Con los atajos `-t mp4` y `-x --audio-format` se resuelve el 90 % de los casos.
2. **Añadir una GUI solo si se quiere comodidad.** Para Linux y Python, **Tartube** en modo clásico o **Video Downloader (Unrud)** desde Flathub. Si el acabado importa más que el lenguaje, **Parabolic**.
3. **No desplegar MeTube ni TubeTube** para dos o tres descargas al día. Añaden Docker y mantenimiento sin resolver ningún problema del caso descrito.
4. **Evitar** los proyectos de una a cuatro estrellas como herramienta principal, y no usar `dsymbol/yt-dlp-gui`, que está archivado.

## 8. Siguiente paso propuesto

Si se quiere cerrar la decisión con datos de uso real, el paso lógico es instalar yt-dlp y una GUI en un entorno de pruebas y hacer tres descargas: un vídeo en MP4 a la resolución máxima, un audio en MP3 y un audio en M4A. Eso permitiría comprobar lo que este informe no puede verificar: el comportamiento actual frente a YouTube, la calidad del archivo resultante y la comodidad de la interfaz. Requiere autorización expresa, porque implica ejecutar comandos y descargar datos.

---

## Anexo A. Recomendación en corto

### A.1. Tabla de decisión

| Necesidad | Elegir | Por qué |
| --- | --- | --- |
| Uso diario por terminal | **yt-dlp** | Es el motor que hay debajo de casi todo. Es el que corrige los cambios de YouTube y el que descarga MP4 a la resolución original, MP3 y M4A. |
| GUI de escritorio en Linux y en Python | **Tartube** | Es la más completa en Python (GTK 3), tiene paquete `.deb` y convierte a audio. Su «modo clásico» sirve para descargas sueltas sin usar la base de datos. |
| GUI sencilla | **Video Downloader (Unrud)** | GTK, en Flathub, convierte a MP3 y se limita a pegar la URL y descargar. Menos potente, mucho más ligera. |
| GUI con mejor acabado | **Parabolic** | La más pulida para GNOME, también en Flathub. Aviso: está en C#, no en Python. |
| Descargar desde el móvil u otro equipo | **MeTube** | Interfaz web en Docker. Solo tiene sentido si se quiere acceso remoto; para uso local es infraestructura de más. |

### A.2. El razonamiento, en tres ideas

**1. Casi todo es yt-dlp con una capa encima.**
Los programas de la lista no compiten entre sí: envuelven el mismo motor. Eso significa que la calidad de la descarga no depende de la interfaz, sino de que yt-dlp esté actualizado. Por eso la base es yt-dlp y la GUI es un añadido de comodidad, no una alternativa.

**2. El caso descrito no pide infraestructura.**
Dos o tres descargas al día, contenido público y Linux local. MeTube y TubeTube añaden Docker, contenedores y mantenimiento sin resolver nada que la línea de comandos no resuelva. Descartarlas es coherencia con el uso, no una carencia.

**3. Python manda, pero no a cualquier precio.**
Tartube y Unrud cumplen el criterio de Python y de escritorio. Parabolic lo incumple (C#), pero está mejor integrada en GNOME y se instala desde Flathub. Si el lenguaje importa para poder adaptar el código, Tartube gana; si solo importa usarla, Parabolic es más agradable.

### A.3. Lo que hay que evitar

- **`dsymbol/yt-dlp-gui`**: está archivado por su autor desde marzo de 2026. No recibirá correcciones.
- **Proyectos con una a cuatro estrellas** (NX1X Studio, dropdlp, KingYes, Plutoeat): cumplen los requisitos sobre el papel, pero no tienen historial para saber si sobrevivirán a los cambios de YouTube. Sirven de banco de pruebas, no de herramienta de confianza.
- **`youtube-dl` original**: sin mantenimiento desde 2022. Su sucesor es yt-dlp.

### A.4. Dos detalles prácticos

- **ffmpeg es obligatorio** para MP4 de alta resolución y para MP3 y M4A. Sin él, la descarga se queda en lo básico.
- **Las versiones recientes de yt-dlp usan Deno** para resolver los desafíos de YouTube. Conviene instalarlo junto con ffmpeg.

### A.5. En una frase

Instalar **yt-dlp + ffmpeg + Deno**, y añadir **Tartube** si se quiere interfaz gráfica en Python o **Parabolic** si se prefiere el mejor acabado en GNOME. Con eso se cubre MP4 a resolución original, MP3 y M4A, sin desplegar servidores que no se necesitan.
