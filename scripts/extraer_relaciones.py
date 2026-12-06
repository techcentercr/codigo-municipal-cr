#!/usr/bin/env python3
"""Extrae TODAS las referencias cruzadas entre artículos del Código Municipal
directamente del texto de la ley, con filtro de leyes ajenas, y calcula
afinidad temática (TF-IDF) entre artículos.

Salidas:
  - site-src/data/codigo_enriched.json  (dataset con citas / citadoPor / relacionados)
  - site-src/data/auditoria_relaciones.txt (decisión por cada coincidencia)
"""
import json, math, re, unicodedata
from collections import Counter

SRC = '/home/z/my-project/site-src/data/codigo_municipal_full.json'
OUT = '/home/z/my-project/site-src/data/codigo_enriched.json'
AUD = '/home/z/my-project/site-src/data/auditoria_relaciones.txt'

d = json.load(open(SRC, encoding='utf-8'))
ART, TRANS = d['articulos'], d['transitorios']

# ---------- índices ----------
por_numero = {}            # (numero_str, sufijo) -> id
orden = {}                 # id -> índice canónico en ART
cap_de_ref = {}            # id -> (tituloNum, capituloNum)
for i, a in enumerate(ART):
    orden[a['id']] = i
    por_numero[(str(a['numero']), a.get('sufijo') or '')] = a['id']
    cap_de_ref[a['id']] = (a['tituloNum'], a['capituloNum'])

# ---------- patrones ----------
RE_CITA = re.compile(r'art[íi]culos?\s+', re.I)
RE_NUM = re.compile(r'(\d{1,3})\s*°?\s*(bis|ter)?', re.I)
RE_ADJ = re.compile(r'\b(anterior|siguiente)\b', re.I)
RE_RECHAZO = re.compile(
    r'[Ll]ey\s*N|[Ll]ey\s*\d|de la [Ll]ey|[Cc]onstituci|[Rr]eglamento|'
    r'[Cc]onvenci|[Ee]statuto|[Dd]irectiv|[Tt]ratado|del[Cc]ódig|'
    r'[Cc]ódig\w*\s+(?:Electoral|Procesal|de\s+Trabajo|de\s+Comercio|Civil|Penal|Contencioso|de\s+Nacionalidad)|'
    r'Ley\s+(?:de|General|Orgánica|para|sobre|Movilidad|Simplificación)', re.I)
RE_ACEPTA = re.compile(
    r'esta [Ll]ey|este [Cc]ód|presente [Ll]ey|de este [Cc]ód|este [Tt]ítulo|'
    r'este [Cc]apítulo|esta [Nn]orma|presente [Cc]ódigo|del código|Código Municipal', re.I)
RE_PRECEDENTES = re.compile(r'precedentes? de este cap[íi]tulo', re.I)

def numeros_de_tramo(tramo):
    """Primer número del tramo + siguientes SOLO si van unidos por lista
    (coma, 'y', 'o', 'al', 'a', 'hasta'). Evita capturar cifras sueltas
    dentro de la misma frase (porcentajes, notas, años)."""
    m = re.match(r'\s*(\d{1,3})\s*°?\s*(bis|ter)?', tramo, re.I)
    if not m:
        return []
    res = [(m.group(1), (m.group(2) or '').lower())]
    pos = m.end()
    while True:
        ms = re.match(r'\s*(?:,\s*|[yY]\s+|[oO]\s+|\bal\b\s*|\ba\b\s*|\bhasta\b\s*)'
                      r'(\d{1,3})\s*°?\s*(bis|ter)?', tramo[pos:], re.I)
        if not ms:
            break
        res.append((ms.group(1), (ms.group(2) or '').lower()))
        pos += ms.end()
    return res

def resolver(n, suf):
    return por_numero.get((n, (suf or '').lower()))

audit = []
citas = {a['id']: set() for a in ART}          # id -> ids citados
citas_trans = {t['id']: set() for t in TRANS}  # transitorio -> ids citados
citado_por = {a['id']: set() for a in ART}     # id -> ids que lo citan
citado_por_trans = {a['id']: set() for a in ART}

def procesar_texto(texto, fuente_id, es_trans):
    """Extrae citas de un texto; registra decisión por coincidencia."""
    for m in RE_CITA.finditer(texto):
        ini = m.end()
        # tramo hasta fin de frase o 130 caracteres
        fin = ini
        for j in range(ini, min(ini + 130, len(texto))):
            if texto[j] in '.;\n':
                break
            fin = j + 1
        tramo = texto[ini:fin]
        ventana = texto[fin:fin + 60]
        zona = tramo + ' | ' + ventana
        nums = numeros_de_tramo(tramo)
        adj = RE_ADJ.findall(tramo)
        es_precedentes = bool(RE_PRECEDENTES.search(zona))
        if not nums and not adj and not es_precedentes:
            continue  # mención de "artículo" sin referencia concreta
        acepta = bool(RE_ACEPTA.search(zona))
        rechaza = bool(RE_RECHAZO.search(zona)) and not acepta
        if acepta:
            decision = 'acepta (marcador interno)'
        elif rechaza:
            decision = 'rechaza (ley ajena)'
        else:
            decision = 'acepta-si-existe (sin marcador)'
        objetivos = []
        if decision.startswith('acepta'):
            for n, suf in nums:
                tid = resolver(n, suf)
                if tid and tid != fuente_id:
                    objetivos.append(tid)
            # anterior / siguiente singular → vecino canónico
            if 'anterior' in adj and not es_trans:
                i = orden[fuente_id]
                if i > 0:
                    objetivos.append(ART[i - 1]['id'])
            if 'siguiente' in adj and not es_trans:
                i = orden[fuente_id]
                if i + 1 < len(ART):
                    objetivos.append(ART[i + 1]['id'])
            # "artículos precedentes de este capítulo" → hermanos anteriores
            if es_precedentes and not es_trans:
                cap = cap_de_ref[fuente_id]
                objetivos.extend(a['id'] for a in ART
                                 if orden[a['id']] < orden[fuente_id]
                                 and cap_de_ref[a['id']] == cap)
        dest = citas_trans if es_trans else citas
        inv = citado_por_trans if es_trans else citado_por
        for tid in objetivos:
            dest[fuente_id].add(tid)
            inv[tid].add(fuente_id)
        audit.append({
            'fuente': fuente_id, 'tramo': tramo.strip()[:90],
            'nums': [n + (('-' + s) if s else '') for n, s in nums],
            'decision': decision,
            'objetivos': sorted(set(objetivos),
                                key=lambda x: orden.get(x, 999))
        })

for a in ART:
    procesar_texto(a['texto'], a['id'], es_trans=False)
for t in TRANS:
    procesar_texto(t['texto'], t['id'], es_trans=True)

# ---------- afinidad temática (TF-IDF + coseno) ----------
STOP = set('''el la los las un una unos unas y o u de del al a ante bajo con contra desde durante
entre hacia hasta mediante para por segun sin sobre tras que se su sus le les lo me mi mis nos
nuestro nuestra nuestros nuestras este esta estos estas ese esa esos esas aquel aquella aquellos
aquellas como cuando donde quien quienes cual cuales que ser es son era eran fue fueron sera
seran ha han haya hayan haber tiene tienen tener puede pueden puede deben deben mas menos muy
tambien sino porque pues asi ain ademas cada todo toda todos todas otro otra otros otras mismo
misma mismo misma tal tales tan tanto tanta tanto tantos tantas ya no ni si pero o sea este
respecto segun conforme excepto salvo dentro fuera cerca lejos ante anteuido número articulo
articulos codigo municipal ley costa rica republica deberan debera podra podran corresponde
corresponden establece establecen dispone disponen señalado senalada indicado indicada
siguiente siguientes anterior anteriores aparte incisos inciso articulo'''.split())

def normaliza(t):
    t = unicodedata.normalize('NFD', t.lower())
    t = ''.join(c for c in t if unicodedata.category(c) != 'Mn')
    return re.findall(r'[a-z]{4,}', t)

docs = {}
for a in ART:
    toks = normaliza(a['texto'] + ' ' + (a['tema'] or '') + ' ' + (a['capituloNombre'] or ''))
    toks = [w for w in toks if w not in STOP]
    docs[a['id']] = Counter(toks)

N = len(docs)
df = Counter()
for c in docs.values():
    df.update(c.keys())
idf = {w: math.log(N / n) + 0.1 for w, n in df.items()}

def vector(ida):
    c = docs[ida]
    v = {w: (1 + math.log(f)) * idf[w] for w, f in c.items()}
    nrm = math.sqrt(sum(x * x for x in v.values())) or 1.0
    return {w: x / nrm for w, x in v.items()}

vecs = {a['id']: vector(a['id']) for a in ART}
titulo_de = {a['id']: a['tituloNum'] for a in ART}
cap_de = {a['id']: (a['tituloNum'], a['capituloNum']) for a in ART}

def coseno(v1, v2):
    if len(v1) > len(v2):
        v1, v2 = v2, v1
    return sum(p * v2.get(w, 0.0) for w, p in v1.items())

relacionados = {}
for a in ART:
    ida = a['id']
    punt = []
    for b in ART:
        idb = b['id']
        if idb == ida:
            continue
        s = coseno(vecs[ida], vecs[idb])
        if cap_de[ida] == cap_de[idb]:
            s += 0.08
        elif titulo_de[ida] == titulo_de[idb]:
            s += 0.04
        punt.append((round(s, 4), idb))
    punt.sort(reverse=True)
    relacionados[ida] = [[i, s] for s, i in punt[:10]]

# ---------- resumen ----------
total_citas = sum(len(v) for v in citas.values())
total_trans = sum(len(v) for v in citas_trans.values())
con_citas = sum(1 for v in citas.values() if v)
mas_citados = sorted(citado_por.items(), key=lambda kv: -len(kv[1]))[:12]
print(f'citas explícitas entre artículos: {total_citas}')
print(f'citas desde transitorios: {total_trans}')
print(f'artículos que citan a otros: {con_citas} de {N}')
print('\nMÁS CITADOS (citado por):')
for aid, inv in mas_citados:
    a = ART[orden[aid]]
    print(f"  Art. {a['numero']}{a['sufijo']} — {a['tema'][:45]}: {len(inv)} citas")
rech = [x for x in audit if x['decision'] == 'rechaza (ley ajena)']
print(f'\nrechazadas por ley ajena: {len(rech)}')
sinmarc = [x for x in audit if x['decision'] == 'acepta-si-existe (sin marcador)']
print(f'aceptadas sin marcador: {len(sinmarc)}')

# ---------- guardar dataset enriquecido ----------
orden_trans = {t['id']: i for i, t in enumerate(TRANS)}
for a in ART:
    aid = a['id']
    a['citas'] = sorted(citas[aid], key=lambda x: orden[x])
    a['citadoPor'] = sorted(citado_por[aid], key=lambda x: orden[x])
    a['citadoPorTrans'] = sorted(citado_por_trans[aid], key=lambda x: orden_trans[x])
    a['relacionados'] = relacionados[aid]
    a.pop('refiere', None)
    a.pop('citadoEn', None)
for t in TRANS:
    t['citas'] = sorted(citas_trans[t['id']], key=lambda x: orden[x])

d['articulos'] = ART
d['transitorios'] = TRANS
json.dump(d, open(OUT, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('\ndataset enriquecido:', OUT)

with open(AUD, 'w', encoding='utf-8') as f:
    for x in audit:
        f.write(f"[{x['fuente']}] «{x['tramo']}» nums={x['nums']} -> {x['decision']} objetivos={x['objetivos']}\n")
print('auditoría:', AUD, f'({len(audit)} coincidencias)')
