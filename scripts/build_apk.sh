#!/usr/bin/env bash
# Compila, alinea y firma la APK WebView del Código Municipal CR.
set -euo pipefail

PROYECTO="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"  # raíz del proyecto
ROOT="$PROYECTO/android-build"
BT=$ROOT/sdk/bt34/android-14
PLATFORM=$ROOT/sdk/plat34/android-34/android.jar
APP=$ROOT/app
BUILD=$ROOT/build
OUT="$PROYECTO/download/codigo-municipal-cr.apk"

rm -rf "$BUILD"
mkdir -p "$BUILD/obj" "$BUILD/dex"
mkdir -p "$APP/assets"
cp "$PROYECTO/download/codigo-municipal-cr-copia-local.html" "$APP/assets/codigo.html"

echo "== 1. empaquetar recursos + assets =="
"$BT/aapt" package -f -M "$APP/AndroidManifest.xml" -S "$APP/res" -A "$APP/assets" \
  -I "$PLATFORM" -0 arsc -F "$BUILD/base.apk"

echo "== 2. compilar Java (ECJ) =="
java -jar "$ROOT/ecj.jar" -11 -nowarn \
  -classpath "$PLATFORM" \
  -d "$BUILD/obj" \
  "$APP/src/cr/codigomunicipal/app/MainActivity.java" 1>&2

echo "== 3. dex (d8) =="
CLASSES=$(find "$BUILD/obj" -name '*.class' | tr '\n' ' ')
java -cp "$BT/lib/d8.jar" com.android.tools.r8.D8 --release --min-api 21 \
  --lib "$PLATFORM" --output "$BUILD/dex" $CLASSES 1>&2

echo "== 4. insertar classes.dex =="
( cd "$BUILD/dex" && "$BT/aapt" add "$BUILD/base.apk" classes.dex )

echo "== 5. zipalign =="
"$BT/zipalign" -f -p 4 "$BUILD/base.apk" "$BUILD/aligned.apk"

echo "== 6. keystore + firma =="
rm -f "$ROOT/cm.keystore"
keytool -genkeypair -keystore "$ROOT/cm.keystore" -alias cmcr \
  -keyalg RSA -keysize 2048 -validity 10000 \
  -storepass codigocr2025 -keypass codigocr2025 \
  -dname "CN=Codigo Municipal CR,O=ZCode,C=CR" 2>/dev/null
java -jar "$BT/lib/apksigner.jar" sign \
  --ks "$ROOT/cm.keystore" --ks-pass pass:codigocr2025 \
  --out "$OUT" "$BUILD/aligned.apk"

echo "== 7. verificar =="
java -jar "$BT/lib/apksigner.jar" verify --print-certs "$OUT"
"$BT/aapt" dump badging "$OUT" | head -14
ls -la "$OUT"
echo "APK LISTA: $OUT"
