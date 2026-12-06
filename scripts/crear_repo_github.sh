#!/usr/bin/env bash
# Crea el repositorio limpio para GitHub (github-repo/) a partir del proyecto.
# Excluye: .env (secreto), SDK de Android (408MB), keystore, artefactos de
# build, download/ y upload/ (entregables e insumos del sandbox).
set -euo pipefail

SRC=/home/z/my-project
DST=/home/z/my-project/github-repo

rm -rf "$DST"
mkdir -p "$DST/site-src/data" "$DST/scripts" "$DST/android-build/app"

# --- Datos del proyecto (fuente de verdad del contenido) ---
cp "$SRC"/site-src/data/*.json "$DST/site-src/data/"
cp "$SRC"/site-src/data/auditoria_relaciones.txt "$DST/site-src/data/"
cp "$SRC"/site-src/pdf24/comentarios_extraidos.json "$DST/site-src/data/"

# --- Scripts y plantilla ---
for f in plantilla.html build_local_copy.py build_apk.sh mock_ai_server.py \
         extract_articles.py extract_rsc.py extraer_comentarios_pdf.py \
         extraer_relaciones.py explorar_relaciones.py fix_temas.py \
         iconos_apk.py iconos_pwa.py patch_docx.py probe_api.py \
         check_html.cjs informe_mejoras.js crear_repo_github.sh; do
  cp "$SRC/scripts/$f" "$DST/scripts/"
done
cp -r "$SRC/scripts/pwa" "$DST/scripts/pwa"
cp -r "$SRC/scripts/netlify-build" "$DST/scripts/netlify-build"

# --- Fuente de la app Android (sin assets generados ni SDK) ---
cp "$SRC/android-build/app/AndroidManifest.xml" "$DST/android-build/app/"
cp -r "$SRC/android-build/app/res" "$DST/android-build/app/res"
cp -r "$SRC/android-build/app/src" "$DST/android-build/app/src"

echo "== contenido copiado =="
find "$DST" -type f | wc -l
du -sh "$DST"
