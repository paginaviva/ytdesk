# Contribuir a YtDesk

Gracias por tu interés. Estas son las pautas básicas.

## Reportar un problema

- Usa la pestaña **Issues** del repositorio.
- Incluye versión de YtDesk, distribución, versión de yt-dlp/ffmpeg/node, URL de ejemplo si es pública y las líneas relevantes de `logs/ytdesk.log`.
- No publiques datos personales, cookies ni contenido descargado.
- Para vulnerabilidades de seguridad, consulta [SECURITY.md](SECURITY.md) en lugar de abrir un issue público.

## Proponer cambios

1. Haz un fork del repositorio.
2. Crea una rama descriptiva (`fix/verificacion-duracion`, `feat/idioma-subtitulos`).
3. Mantén los cambios pequeños y centrados en un problema.
4. Ejecuta las pruebas antes de enviar el pull request:

```bash
python3 -m unittest discover -s tests -v
```

5. Abre un pull request explicando el problema, la solución y cómo lo has probado.

## Estilo de código

- Python 3.10+ y PEP 8.
- Sin dependencias Python nuevas: biblioteca estándar + PyGObject.
- No uses `shell=True`; ejecuta comandos con listas (`subprocess`).
- Mantén la verificación estricta: no dar por válida una descarga sin comprobar duración, pistas y decodificación.
- No borres archivos del usuario fuera de los patrones de residuos conocidos.
- Comentarios solo cuando aporten contexto; interfaz y mensajes en español.

## Commits

- Mensajes claros y en presente: `fix: corrige etiqueta de audio`, `docs: actualiza INSTALL`.
- Un commit por cambio lógico.

## Licencia

Al contribuir aceptas que tu aportación se publique bajo la licencia MIT del proyecto.
