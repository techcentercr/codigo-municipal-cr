#!/usr/bin/env python3
"""Genera la copia local del Código Municipal CR: plantilla HTML + datos JSON.

La plantilla (plantilla.html) contiene la UI con colores de la bandera de
Costa Rica y la integración de IA por API key; este script inyecta el dataset,
minifica el CSS y el JS del shell con bun (M12) y sincroniza el paquete de
despliegue PWA en .zcode-site/stage/dist/."""
import json
import os
import re
import shutil
import subprocess
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # raíz del proyecto
DATA = os.path.join(ROOT, 'site-src', 'data', 'codigo_enriched.json')
TPL = os.path.join(ROOT, 'scripts', 'plantilla.html')
OUT = os.path.join(ROOT, 'download', 'codigo-municipal-cr-copia-local.html')
PWA_SRC = os.path.join(ROOT, 'scripts', 'pwa')
STAGE_DIST = os.path.join(ROOT, '.zcode-site', 'stage', 'dist')
DOCS_DIST = os.path.join(ROOT, 'docs')  # carpeta que publica GitHub Pages

d = json.load(open(DATA, encoding='utf-8'))
meta, titulos, articulos, transitorios = d['meta'], d['titulos'], d['articulos'], d['transitorios']
n_vig = sum(1 for a in articulos if not (a.get('anulado') or a.get('derogado')))
n_citas = sum(len(a.get('citas') or []) for a in articulos)

# "<" seguido de "/" no debe aparecer dentro del bloque <script> de datos
payload = json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

# Guías temáticas y glosario (generados por scripts/generar_guias.py)
RUTA_GUIAS = os.path.join(ROOT, 'site-src', 'data', 'guias_glosario.json')
guias_d = json.load(open(RUTA_GUIAS, encoding='utf-8'))
payload_guias = json.dumps(guias_d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def minificar(codigo, ext):
    """Minifica con bun build; devuelve el original si bun no está o falla."""
    try:
        with tempfile.TemporaryDirectory() as td:
            src = os.path.join(td, 'entrada.' + ext)
            with open(src, 'w', encoding='utf-8') as f:
                f.write(codigo)
            r = subprocess.run(['bun', 'build', src, '--minify', '--outdir', td],
                               capture_output=True, text=True, timeout=120)
            destino = os.path.join(td, 'entrada.' + ('js' if ext == 'js' else 'css'))
            if r.returncode == 0 and os.path.exists(destino):
                with open(destino, encoding='utf-8') as f:
                    return f.read()
            print('aviso: bun no minificó', ext, r.stderr[:200])
    except Exception as e:
        print('aviso: minificación', ext, 'falló:', e)
    return codigo

tpl = open(TPL, encoding='utf-8').read()

# M12: minificar el <style> y los <script> sin atributos (el de tema y el de la app).
# No se toca el bloque de datos (JSON) ni el JSON-LD.
def reemplazo_style(m):
    return '<style>' + minificar(m.group(1), 'css') + '</style>'

def reemplazo_script(m):
    return '<script>' + minificar(m.group(1), 'js') + '</script>'

tpl = re.sub(r'<style>(.*?)</style>', reemplazo_style, tpl, count=1, flags=re.S)
tpl = re.sub(r'<script>(.*?)</script>', reemplazo_script, tpl, flags=re.S)

out = (tpl
  .replace('__N_ART__', str(len(articulos)))
  .replace('__N_VIG__', str(n_vig))
  .replace('__N_CITAS__', str(n_citas))
  .replace('__N_TIT__', str(len(titulos)))
  .replace('__N_CAP__', str(sum(len(t['capitulos']) for t in titulos)))
  .replace('__N_TRANS__', str(len(transitorios)))
  .replace('__VERSION__', meta['version'])
  .replace('__DATOS__', payload)
  .replace('__GUIAS__', payload_guias))

with open(OUT, 'w', encoding='utf-8') as f:
    f.write(out)
print('OK', OUT, len(out), 'chars')

# Sincronizar el paquete de despliegue (index.html + activos PWA)
os.makedirs(STAGE_DIST, exist_ok=True)
shutil.copyfile(OUT, os.path.join(STAGE_DIST, 'index.html'))
for nombre in ['manifest.webmanifest', 'sw.js', 'icon-192.png', 'icon-512.png',
               'icon-maskable-512.png', 'apple-touch-icon.png']:
    shutil.copyfile(os.path.join(PWA_SRC, nombre), os.path.join(STAGE_DIST, nombre))
print('paquete PWA en', STAGE_DIST, ':', sorted(os.listdir(STAGE_DIST)))

# Sincronizar docs/ (lo que publica GitHub Pages desde la rama main)
os.makedirs(DOCS_DIST, exist_ok=True)
shutil.copyfile(OUT, os.path.join(DOCS_DIST, 'index.html'))
for nombre in ['manifest.webmanifest', 'sw.js', 'icon-192.png', 'icon-512.png',
               'icon-maskable-512.png', 'apple-touch-icon.png']:
    shutil.copyfile(os.path.join(PWA_SRC, nombre), os.path.join(DOCS_DIST, nombre))
print('sitio para GitHub Pages en', DOCS_DIST, ':', sorted(os.listdir(DOCS_DIST)))

# Verificación de cordura del minificado: literales esenciales (los
# identificadores pueden ser renombrados por bun, las cadenas no)
for literal in ['tricolor', 'articulo/', 'buscar?q=', 'Solo vigentes']:
    if literal not in out:
        raise SystemExit('ERROR: el minificado perdió el literal esencial: ' + literal)
print('verificación minificado: OK')
