#!/usr/bin/env python3
"""Extrae comentarios IFAM y pronunciamientos de la PGR por artículo del PDF
(24-0050 Código Municipal, IFAM actualizado a febrero 2024) y los fusiona en
el dataset codigo_enriched.json (campos: comentario_ifam, pronunciamientos_pgr)."""
import json
import re
import shutil

SRC = '/home/z/my-project/site-src/pdf24/texto.txt'
DATA = '/home/z/my-project/site-src/data/codigo_enriched.json'
OUT = '/home/z/my-project/site-src/pdf24/comentarios_extraidos.json'

raw = open(SRC, encoding='utf-8').read()
for lig, repl in [('ﬁ', 'fi'), ('ﬂ', 'fl'), ('ﬀ', 'ff'), ('ﬃ', 'ffi'), ('ﬄ', 'ffl')]:
    raw = raw.replace(lig, repl)
lines = raw.split('\n')

# 1) eliminar el encabezado/pie de página de cada página del PDF
FURN = [re.compile(r'^Código Municipal\s*\d+-\d+\s*$'),
        re.compile(r'INSTITUTO DE FOMENTO'),
        re.compile(r'Y ASESORÍA MUNICIPAL')]
clean = []
for ln in lines:
    if any(p.search(ln) for p in FURN):
        continue
    clean.append(ln)

# 2) acotar el cuerpo de la ley (del artículo 1 a los transitorios)
i_start = next(i for i, ln in enumerate(clean) if re.match(r'^Artículo 1\.\-', ln))
i_trans = next(i for i, ln in enumerate(clean) if re.match(r'^TRANSITORIO\s+[IVX]+', ln))
i_end = len(clean)
for i in range(i_trans, len(clean)):
    if re.match(r'^(ANEXOS?\b|ÍNDICE|NORMATIVA\b)', ln if (ln := clean[i]) else ''):
        i_end = i
        break
cuerpo = clean[i_start:i_trans]
transitorios_txt = clean[i_trans:i_end]

# 3) partir en bloques por artículo
ART_RE = re.compile(r'^Artículo\s+(\d+)\s*(bis|ter)?\s*[.-]')
bloques = []
cur = None
for ln in cuerpo:
    m = ART_RE.match(ln)
    if m:
        cur = {'num': int(m.group(1)), 'suf': m.group(2) or '', 'lines': []}
        bloques.append(cur)
    elif cur:
        cur['lines'].append(ln)

# 4) extraer comentario y pronunciamientos de cada bloque
COM_RE = re.compile(r'^Comentarios?(?:\s+a los incisos)?\s*:\s*$')
PGR_RE = re.compile(r'^Pronunciamientos de la PGR\s*$')
ENTRY_RE = re.compile(
    r'^\d+\)\s*(Dictamen|Opinión Jurídica|Opinión Legal)\s*:\s*(.+?)\s+del\s*:\s*(\d{1,2}/\d{1,2}/\d{4})\s*$')
INCISO_RE = re.compile(r'^(Inciso [a-z0-9]{1,2}\)|[a-z]{1,2}\)\s|Sobre el inciso)')

def parrafos(ls):
    """Une líneas sueltas en párrafos; respeta saltos en incisos."""
    out, buf = [], []
    for ln in ls:
        t = ln.strip()
        if not t:
            if buf:
                out.append(' '.join(buf)); buf = []
            continue
        if INCISO_RE.match(t) and buf:
            out.append(' '.join(buf)); buf = [t]
        else:
            buf.append(t)
    if buf:
        out.append(' '.join(buf))
    return '\n'.join(out)

extraidos = {}
for b in bloques:
    coms, pgr = [], []
    modo = None
    for ln in b['lines']:
        if COM_RE.match(ln.strip()):
            modo = 'com'; coms.append([])
            continue
        if PGR_RE.match(ln.strip()):
            modo = 'pgr'
            continue
        if modo == 'com':
            m = ENTRY_RE.match(ln.strip())
            if m:  # por si un comentario termina sin sección PGR visible
                modo = None
            else:
                coms[-1].append(ln)
        elif modo == 'pgr':
            m = ENTRY_RE.match(ln.strip())
            if m:
                pgr.append({'tipo': m.group(1),
                            'numero': re.sub(r'\s+', '', m.group(2)),
                            'fecha': m.group(3)})
    if coms or pgr:
        texto_com = '\n\n'.join(parrafos(c) for c in coms if any(l.strip() for l in c))
        extraidos[f"art-{b['num']}" + (f"-{b['suf']}" if b['suf'] else '')] = {
            'comentario': texto_com, 'pgr': pgr}

# 5) transitorios (solo si tienen comentario o pronunciamientos)
TRANS_RE = re.compile(r'^TRANSITORIO\s+([IVX]+)\s*[.-]')
tbloques, cur = [], None
for ln in transitorios_txt:
    m = TRANS_RE.match(ln)
    if m:
        cur = {'num': m.group(1), 'lines': []}
        tbloques.append(cur)
    elif cur:
        cur['lines'].append(ln)
for t in tbloques:
    coms, pgr = [], []
    modo = None
    for ln in t['lines']:
        s = ln.strip()
        if COM_RE.match(s):
            modo = 'com'; coms.append([]); continue
        if PGR_RE.match(s):
            modo = 'pgr'; continue
        if modo == 'com':
            coms[-1].append(ln)
        elif modo == 'pgr':
            m = ENTRY_RE.match(s)
            if m:
                pgr.append({'tipo': m.group(1), 'numero': re.sub(r'\s+', '', m.group(2)),
                            'fecha': m.group(3)})
    if coms and any(l.strip() for l in coms[0]):
        extraidos[f'trans-{t["num"]}'] = {'comentario': parrafos(coms[0]), 'pgr': pgr}

# 6) reporte
arts = [k for k in extraidos if k.startswith('art-')]
trans = [k for k in extraidos if k.startswith('trans-')]
n_pgr = sum(len(v['pgr']) for v in extraidos.values())
print(f'artículos con contenido: {len(arts)} | transitorios: {len(trans)} | '
      f'entradas PGR: {n_pgr} | bloques con comentario: '
      f'{sum(1 for v in extraidos.values() if v["comentario"])}')

d = json.load(open(DATA, encoding='utf-8'))
ids = {a['id'] for a in d['articulos']}
ids_trans = {t['id'] for t in d['transitorios']}
sin_map = sorted(k for k in arts if k not in ids)
sin_pgr = sorted(k for k in extraidos if not k.startswith('art-') and k not in ids_trans)
print('sin correspondencia (art):', sin_map[:30] or 'ninguno')
print('sin correspondencia (trans):', sin_pgr or 'ninguno')

# 7) fusionar en el dataset
aplicados_art = aplicados_trans = 0
for a in d['articulos']:
    e = extraidos.get(a['id'])
    if e:
        if e['comentario']:
            a['comentario_ifam'] = e['comentario']
            aplicados_art += 1
        if e['pgr']:
            a['pronunciamientos_pgr'] = e['pgr']
for t in d['transitorios']:
    e = extraidos.get(t['id'])
    if e and e['comentario']:
        t['comentario_ifam'] = e['comentario']
        if e['pgr']:
            t['pronunciamientos_pgr'] = e['pgr']
        aplicados_trans += 1
n_pgr_final = sum(len(a.get('pronunciamientos_pgr', [])) for a in d['articulos'])
d['meta']['comentarios_fuente'] = ('Comentarios y pronunciamientos de la PGR según la edición del '
                                   'Código Municipal del IFAM (actualizado a febrero de 2024, '
                                   'Comisión Código Municipal 2023, documento 24-0050).')

json.dump(extraidos, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
shutil.copyfile(DATA, '/home/z/my-project/download/codigo_municipal_full.json')
print(f'fusionados: {aplicados_art} artículos con comentario, '
      f'{aplicados_trans} transitorios, {n_pgr_final} pronunciamientos PGR en artículos')
print('dataset y extracción guardados')
