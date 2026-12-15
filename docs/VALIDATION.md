# Validación de la selección de idioma de audio (v0.4.0)

Fecha: 2026-12-15

## Alcance

Selección de la pista de audio (original o idioma alternativo disponible) al extraer **Audio MP3** y **Audio M4A**.

## Pruebas automáticas

```bash
python3 -m unittest discover -s tests -v
```

Resultado: **8 pruebas OK**. Incluyen:

- `resolve_audio_selection()` para audio (una pista) y vídeo (varias);
- `build_command()` con `ba[language=...]` en MP3 y M4A, y `ba` para original sin código;
- multi-audio en vídeo (`--audio-multistreams`, MKV);
- verificación y limpieza de residuos.

## Pruebas funcionales

Vídeo multi-audio de prueba (`g_VxOIlg7q8`, original `en-US`):

| Caso | Comando de formato | Duración | Verificación | PCM MD5 |
|---|---|---:|---|---|
| MP3 Español (`es-419`) | `ba[language=es-419]` | 773,66 s | OK | `9dd9e2f6…` |
| MP3 Inglés (`en-US`) | `ba[language=en-US]` | 773,64 s | OK | `3e0fe20b…` |
| M4A Español (`es-419`) | `ba[language=es-419]` | 774 s aprox. | OK | — |

Los PCM MD5 de las dos pistas MP3 son distintos, por lo que la selección de idioma tiene efecto real.

## Prueba de usuario (flujo completo desde la app)

- Vídeo: `EKgwqyQZ7A8` (original `en-US`; disponibles `es-US`, `it`, `pt-BR`).
- Selección del usuario: **Español (`es-US`)**.
- Comando registrado: `-f 'ba[language=es-US]' -x --audio-format mp3 --audio-quality 128K`.
- Resultado:
  - MP3 de **425,88 s** frente a **426 s** esperados (tolerancia 4,3 s).
  - 1 pista de audio, 6.814.509 bytes.
  - Verificación `ok=True`; estado «Descarga completada y verificada. Archivo listo.».
  - Sin residuos (`.part`, `.temp`, `.vtt`) en la carpeta destino.

## Cierre

Mejora cerrada en **v0.4.0**. Documentación en `README.md`, `docs/USER_GUIDE.md` y `docs/TECHNICAL.md`; release `v0.4.0` publicada.
