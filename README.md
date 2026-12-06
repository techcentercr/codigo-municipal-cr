# Código Municipal de Costa Rica — Sitio + PWA + App Android

Sitio estático de una sola página con el texto íntegro del **Código Municipal de Costa Rica (Ley N.º 7794, con reformas hasta abril de 2026)**: 204 artículos (193 vigentes), comentarios oficiales del IFAM (edición febrero 2024, doc. 24-0050) y pronunciamientos de la Procuraduría General de la República. Incluye búsqueda con IA por API key, tema metálico claro/oscuro, instalación como PWA y una app Android WebView generada desde el mismo HTML.

**Demo de publicación**: el paquete listo para arrastrar a [Netlify Drop](https://app.netlify.com/drop) está en `scripts/netlify-build/`.

## Estructura del repositorio

```
site-src/data/          Datos del código (JSON enriquecido: artículos, títulos,
                        transitorios, citas, comentarios IFAM, pronunciamientos PGR)
scripts/plantilla.html  Plantilla fuente de la página (UI completa + JS)
scripts/build_local_copy.py  Genera el HTML final inyectando los datos
scripts/pwa/            Manifiesto, service worker e íconos de la PWA
scripts/netlify-build/  Paquete de despliegue (index.html + PWA + _headers)
docs/                   Copia publicada del sitio (la sirve GitHub Pages)
scripts/mock_ai_server.py  Servidor mock de IA para pruebas locales
scripts/extract_*.py    Utilidades de migración (extracción desde el PDF/SINALEVI)
android-build/app/      Fuente de la app Android (WebView): manifiesto, res/ y Java
```

## Construir el sitio

```bash
python3 scripts/build_local_copy.py
```

Genera `download/codigo-municipal-cr-copia-local.html` (archivo único autocontenido) y sincroniza el paquete PWA en `.zcode-site/stage/dist/` y en `docs/`. Requiere Python 3; si está disponible `bun`, minifica CSS/JS (si no, usa el código tal cual).

Para publicar en Netlify: copia el contenido de `scripts/netlify-build/` (se regenera con el script anterior) a [app.netlify.com/drop](https://app.netlify.com/drop).

Para publicar en GitHub Pages: en el repo, Settings → Pages → Source «Deploy from a branch» → Branch `main`, carpeta `/docs` → Save. El sitio queda en `https://techcentercr.github.io/codigo-municipal-cr/`. Cada rebuild regenera `docs/`, así que el siguiente push actualiza el sitio. Para despliegue 100 % automático en cada push, copia `scripts/github-pages.yml` a `.github/workflows/pages.yml` (requiere permiso de Workflows en el token).

## Construir la APK (Android)

```bash
python3 scripts/build_local_copy.py   # genera el HTML que va embebido
bash scripts/build_apk.sh             # produce download/codigo-municipal-cr.apk
```

El script usa `android-build/sdk/` (build-tools 34, ~408 MB, **no incluido en el repo**) y ECJ + JDK. La llave de firma **no** está versionada: el script la regenera en cada compilación (`keytool -genkeypair`), por lo que cada build produce una firma nueva.

## Búsqueda con IA (opcional, por API key)

El botón **IA · API key** abre un panel de configuración guardado en `localStorage`:

- **Google Gemini**: solo se pega la clave (los campos de URL y modelo se ocultan; el sitio usa la URL oficial `generativelanguage.googleapis.com/v1beta` y el modelo automáticamente). Una clave que empieza con `AIza` activa Gemini sola.
- **Compatible OpenAI** (`/chat/completions`): URL base, clave y modelo (OpenAI, Groq, OpenRouter, z.ai, Ollama/LM Studio…).

La clave nunca queda escrita en el código y se envía únicamente al proveedor elegido. Sin clave, el buscador funciona en modo local (ranking por sinónimos, sin IA).

## Notas

- `.env`, `upload/` y `download/` no forman parte del proyecto y están ignorados por git.
- La fuente del contenido es la versión oficial (SINALEVI) con reformas a abril de 2026, cruzada con la edición comentada del IFAM (feb. 2024) y pronunciamientos PGR; `site-src/data/auditoria_relaciones.txt` documenta la auditoría de referencias cruzadas.
