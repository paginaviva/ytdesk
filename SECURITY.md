# Seguridad

## Versiones soportadas

| Versión | Soporte |
| --- | --- |
| 0.3.x | Sí |
| Anteriores | No |

## Cómo reportar una vulnerabilidad

Usa **GitHub Security Advisories** del repositorio:

1. Abre la pestaña **Security**.
2. Entra en **Advisories**.
3. Pulsa **Report a vulnerability**.

El informe es privado y visible solo para los mantenedores. No abras un issue público para vulnerabilidades.

Incluye, si es posible:

- versión de YtDesk y del sistema;
- pasos para reproducir;
- impacto esperado;
- propuesta de solución.

## Alcance

YtDesk es una aplicación local:

- no envía telemetría;
- no guarda cookies ni credenciales;
- ejecuta `yt-dlp` y `ffmpeg` mediante `subprocess` con listas de argumentos (sin `shell=True`);
- guarda configuración y logs dentro del propio proyecto.

Se consideran relevantes, entre otros:

- inyección de comandos o rutas;
- escritura o borrado de archivos fuera de la carpeta de descargas y patrones permitidos;
- exposición de datos sensibles en logs;
- fallos en la validación de URLs.

## Respuesta

Se atenderán los informes lo antes posible, sin plazos garantizados. Se coordinará la publicación de la corrección y el aviso correspondiente.
