# Cómo subir el proyecto a GitHub (paso a paso)

Este paquete contiene el sitio completo del **Código Municipal de Costa Rica** listo para publicarse en GitHub Pages. El sitio es 100 % estático: no necesita compilarse ni instalarse nada en GitHub.

## Qué hay dentro del ZIP

| Carpeta / archivo | Qué es |
|---|---|
| `docs/` | **El sitio web** (index.html + íconos + manifest + service worker). Es lo que GitHub Pages publica. |
| `README.md` | Descripción del proyecto para la portada del repositorio. |
| `scripts/` | Código fuente y herramientas: plantilla del sitio, generador de datos, generador de guías y glosario, build del APK, paquete Netlify. |
| `site-src/data/` | Los datos extraídos del código (artículos, comentarios IFAM, pronunciamientos PGR, guías y glosario). |
| `android-build/` | Fuentes de la app Android WebView. |
| `.gitignore` | Excluye archivos locales que no deben subirse. |
| `LEEME-COMO-SUBIR-A-GITHUB.md` | Esta guía. |
| `.github/workflows/` | Validación automática del sitio en cada push (GitHub Actions). |

## Paso 1 — Crear el repositorio

1. Entra a **github.com** con tu cuenta y haz clic en el **+** (esquina superior derecha) → **New repository**.
2. Nombre sugerido: `codigo-municipal-cr` (si usas otro nombre, la URL del sitio cambia; funciona igual).
3. Visibilidad: **Public** (necesario para Pages gratuito).
4. **NO** marques «Add a README» ni otras opciones: el paquete ya trae todo.
5. Clic en **Create repository**.

## Paso 2 — Subir los archivos

1. Primero **descomprime el ZIP** en tu computadora (clic derecho → Extraer). GitHub no acepta ZIP directamente.
2. En la página del repositorio nuevo, haz clic en el enlace **«uploading an existing file»** (o botón **Add file → Upload files**).
3. Arrastra **todo lo que quedó dentro de la carpeta extraída**: las carpetas `docs`, `scripts`, `site-src`, `android-build` y los archivos sueltos (README.md, .gitignore, LEEME…). Puedes arrastrarlas todas juntas.
4. Espera a que suban (son ~2 MB) y escribe un mensaje breve, por ejemplo: `Sitio completo del Código Municipal CR`.
5. Clic en **Commit changes**.

> Si el repositorio ya existía con una versión anterior, subir estos archivos por la misma vía lo actualiza: el HTML nuevo reemplaza al anterior porque tienen la misma ruta (`docs/index.html`).

## Paso 3 — Activar GitHub Pages

1. En el repositorio: **Settings** → sección **Pages** (menú izquierdo).
2. En **Build and deployment → Source**, elige **Deploy from a branch**.
3. En **Branch**: selecciona `main` y la carpeta **`/docs`** → **Save**.
4. Espera 1–2 minutos y recarga: aparecerá el mensaje «Your site is live at…».

## Paso 4 — Verificar el sitio

- URL: `https://TU-USUARIO.github.io/codigo-municipal-cr/`
- Comprueba: la pestaña **Guías** con las 9 rutas y el glosario, el botón **Guardar en favoritos** en una ficha de artículo, el **historial** de búsquedas y el tamaño de letra.
- Si algo no carga, espera un minuto más (la primera publicación tarda) y fuerza recarga con Ctrl+F5.

## Alternativa por línea de comandos

Si prefieres git en tu computadora:

```bash
git clone https://github.com/TU-USUARIO/codigo-municipal-cr.git
# copia el contenido del ZIP dentro de la carpeta clonada (reemplaza lo viejo)
cd codigo-municipal-cr
git add -A
git commit -m "Actualización: guías, glosario, favoritos e historial"
git push origin main
```

(Para hacer push te pedirá autenticarte: usa tu usuario y un *Personal Access Token* como contraseña, o GitHub CLI.)

## Notas

- El sitio funciona sin servidor: la búsqueda local, favoritos, historial y guías viven en el propio HTML y en el navegador del visitante.
- La configuración de IA (clave de API) la introduce cada visitante en su navegador; **no** se sube ninguna clave con este paquete.
- Para la app Android, el APK ya generado se distribuye aparte; `android-build/` y `scripts/build_apk.sh` permiten regenerarlo.
