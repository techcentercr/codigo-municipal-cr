#!/usr/bin/env python3
"""Explora patrones de referencias cruzadas en el texto del Código Municipal
y compara con los campos refiere/citadoEn del bundle original."""
import json, re

DATA = '/home/z/my-project/site-src/data/codigo_municipal_full.json'
d = json.load(open(DATA, encoding='utf-8'))
ART = d['articulos']

# 1. ¿Qué contienen refiere/citadoEn ya calculados?
print('=== CAMPOS EXISTENTES ===')
with_ref = [a for a in ART if a.get('refiere')]
print('articulos con refiere:', len(with_ref))
ej = [a for a in ART if a['id'] == 'art-18'][0]
print('art-18 refiere:', ej['refiere'])
print('art-15 citadoEn:', [a for a in ART if a['id']=='art-15'][0]['citadoEn'])
a1 = [a for a in ART if a['id']=='art-1'][0]
print('art-1 citadoEn len:', len(a1['citadoEn']), 'primeros 6:', a1['citadoEn'][:6])
print('art-1 refiere:', a1['refiere'])
# ¿citadoEn de art-1 = artículos del mismo título?
art100 = [a for a in ART if a['id']=='art-100'][0]
print('art-100 tituloNum:', art100['tituloNum'], '| art-1 tituloNum:', a1['tituloNum'])
tot_ref = sum(len(a.get('refiere') or []) for a in ART)
print('total refiere:', tot_ref)

# 2. Patrones de citas en el texto
print('\n=== PATRONES EN TEXTO ===')
texto_todo = '\n'.join(a['texto'] for a in ART)
print('menciones "artículo":', len(re.findall(r'art[íi]culo', texto_todo, re.I)))
print('menciones "arts.":', len(re.findall(r'\barts?\.\s', texto_todo, re.I)))
print('menciones "Título":', len(re.findall(r'\bt[íi]tulo\b', texto_todo, re.I)))
print('menciones "Capítulo":', len(re.findall(r'\bcap[íi]tulo\b', texto_todo, re.I)))
print('menciones "esta ley/este código":', len(re.findall(r'esta [Ll]ey|este [Cc]ód', texto_todo)))

# 3. Muestra de contextos de citas de artículo (para detectar leyes ajenas)
print('\n=== CONTEXTO DE CITAS (primeras 25) ===')
pat = re.compile(r'(art[íi]culos?\s+[^.;]{0,90})', re.I)
n = 0
seen_ctx = set()
for a in ART:
    for m in pat.finditer(a['texto']):
        ctx = m.group(1)
        clave = ctx[:40]
        if clave in seen_ctx: continue
        seen_ctx.add(clave)
        n += 1
        if n <= 25:
            print(f"[{a['id']}] …{ctx}")
if n > 25: print(f'… y {n-25} contextos únicos más')

# 4. ¿Hay citas a leyes ajenas cerca de números de artículo?
print('\n=== POSIBLES LEYES AJENAS ===')
pat_ley = re.compile(r'(art[íi]culos?\s+\d{1,3}[^.;]{0,70})', re.I)
cnt = 0
for a in ART:
    for m in pat_ley.finditer(a['texto']):
        ctx = m.group(1)
        if re.search(r'[Ll]ey\s*N', ctx) and not re.search(r'esta [Ll]ey', ctx):
            cnt += 1
            if cnt <= 12:
                print(f"[{a['id']}] {ctx}")
print('total contextos con posible ley ajena:', cnt)

# 5. Rangos "del X al Y" / "X a Y"
print('\n=== RANGOS ===')
pat_rango = re.compile(r'(art[íi]culos?\s+\d{1,3}\s*(?:al|a|hasta)\s*\d{1,3}[^.;]{0,50})', re.I)
cnt = 0
for a in ART:
    for m in pat_rango.finditer(a['texto']):
        cnt += 1
        if cnt <= 15:
            print(f"[{a['id']}] {m.group(1)}")
print('total rangos:', cnt)

# 6. Títulos y capítulos citados
print('\n=== CITAS A TÍTULOS/CAPÍTULOS (muestra) ===')
pat_t = re.compile(r'(T[íi]tulo\s+[IVXLC]+\b[^.;]{0,60})')
cnt = 0
for a in ART:
    for m in pat_t.finditer(a['texto']):
        cnt += 1
        if cnt <= 15:
            print(f"[{a['id']}] {m.group(1)}")
print('total citas a Título:', cnt)
pat_c = re.compile(r'(Cap[íi]tulo\s+[IVXLC]+\b[^.;]{0,60})')
cnt = 0
for a in ART:
    for m in pat_c.finditer(a['texto']):
        cnt += 1
        if cnt <= 15:
            print(f"[{a['id']}] {m.group(1)}")
print('total citas a Capítulo:', cnt)
