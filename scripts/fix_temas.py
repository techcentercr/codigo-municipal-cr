#!/usr/bin/env python3
"""M11: asigna tema a los 7 artículos bis/ter que carecían de él.
También sincroniza download/codigo_municipal_full.json y articulos.json."""
import json

DATA = '/home/z/my-project/site-src/data/codigo_enriched.json'
FULL = '/home/z/my-project/download/codigo_municipal_full.json'
ARTS = '/home/z/my-project/download/articulos.json'

TEMAS = {
    'art-14-bis': 'Funciones de la vicealcaldía municipal',
    'art-37-bis': 'Sesiones municipales virtuales',
    'art-77-bis': 'Administraciones tributarias municipales',
    'art-83-bis': 'Construcción municipal de aceras',
    'art-85-bis': 'Porcentajes de multas por tipo de actividad',
    'art-85-ter': 'Actualización anual de multas',
    'art-90-bis': 'Suspensión de licencias municipales',
}

d = json.load(open(DATA, encoding='utf-8'))
cambios = 0
for a in d['articulos']:
    if a['id'] in TEMAS:
        if not a.get('tema'):
            a['tema'] = TEMAS[a['id']]
            cambios += 1
json.dump(d, open(DATA, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('temas asignados:', cambios)

# sincronizar los JSON entregados al usuario
prev = json.load(open(FULL, encoding='utf-8'))
mismas_claves = sorted(prev.keys()) == sorted(d.keys())
print('estructura download/full igual a enriched:', mismas_claves)
if mismas_claves:
    json.dump(d, open(FULL, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(d['articulos'], open(ARTS, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('download/codigo_municipal_full.json y articulos.json actualizados')
else:
    print('ATENCIÓN: estructura distinta; revisar manualmente. Claves prev:', sorted(prev.keys()))

# verificación
f = json.load(open(DATA, encoding='utf-8'))
sin = [a['id'] for a in f['articulos'] if not a.get('tema')]
print('sin tema después:', len(sin), sin)
