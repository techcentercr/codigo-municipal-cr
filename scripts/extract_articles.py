#!/usr/bin/env python3
"""Extract the full Código Municipal dataset from the Next.js client bundle.

The bundle embeds the whole dataset as JSON.parse('...'). This script pulls the
string literal out, unescapes it, parses it and saves clean JSON files."""
import json, os, re

BUNDLE = '/home/z/my-project/site-src/chunks/3l21r8mm6i6qx.js'
src = open(BUNDLE, encoding='utf-8').read()

anchor = src.find("JSON.parse('")
assert anchor != -1
i = anchor + len("JSON.parse(")
assert src[i] == "'", f'expected single quote, got {src[i]!r}'
i += 1
out, esc = [], False
while i < len(src):
    c = src[i]
    if esc:
        # JS escapes relevant inside JSON.parse string
        out.append({'n': '\n', 't': '\t', 'r': '\r', 'b': '\b', 'f': '\f',
                    "'": "'", '"': '"', '\\': '\\', '/': '/'}.get(c, '\\' + c))
        esc = False
    elif c == '\\':
        esc = True
    elif c == "'":
        break
    else:
        out.append(c)
    i += 1
raw = ''.join(out)
print('raw JSON chars:', len(raw))
data = json.loads(raw)

print('top-level keys:', list(data.keys()))
print('meta:', json.dumps(data.get('meta'), ensure_ascii=False))
titulos = data['titulos']; articulos = data['articulos']
print('titulos:', len(titulos), '| articulos:', len(articulos))

# Sanity checks
nums = [a['numero'] for a in articulos]
print('num range:', min(nums), '->', max(nums))
print('anulados:', sum(1 for a in articulos if a.get('anulado')))
print('derogados:', sum(1 for a in articulos if a.get('derogado')))
trans = [a for a in articulos if 'transitor' in (a.get('tituloLabel') or '').lower()]
print('transitorios (tituloLabel):', len(trans), [a['id'] for a in trans][:8])
bis = [a for a in articulos if a.get('bis') or a.get('ter') or (a.get('sufijo') or '')]
print('bis/ter/sufijo:', [(a['id'], a.get('sufijo'), a.get('bis'), a.get('ter')) for a in bis])
empty_text = [a['id'] for a in articulos if not (a.get('texto') or '').strip()]
print('empty texto:', empty_text)
refs = sum(len(a.get('citadoEn') or []) for a in articulos)
print('total citadoEn links:', refs)

out_dir = '/home/z/my-project/site-src/data'
os.makedirs(out_dir, exist_ok=True)
with open(f'{out_dir}/codigo_municipal_full.json', 'w', encoding='utf-8') as f:
    json.dump(data, f, ensure_ascii=False, indent=1)
with open(f'{out_dir}/articulos.json', 'w', encoding='utf-8') as f:
    json.dump(articulos, f, ensure_ascii=False, indent=1)
with open(f'{out_dir}/titulos.json', 'w', encoding='utf-8') as f:
    json.dump(titulos, f, ensure_ascii=False, indent=1)
print('saved to', out_dir)
