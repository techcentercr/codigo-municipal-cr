#!/usr/bin/env python3
"""Reconstruct the streamed answer from the /api/search NDJSON response and
probe the endpoint with several queries to map its behavior."""
import json, subprocess, sys, time

BASE = 'https://codigo-municipal-cr-e0sm.zai-ai.site/api/search'

def ask(query, extra=None, out_prefix='probe'):
    body = {'query': query}
    if extra:
        body.update(extra)
    p = subprocess.run(['curl', '-s', '-X', 'POST', BASE,
                        '-H', 'Content-Type: application/json',
                        '-d', json.dumps(body), '-w', '\n__HTTP__%{http_code}'],
                       capture_output=True, text=True, timeout=120)
    raw, _, code = p.stdout.rpartition('__HTTP__')
    events = []
    for line in raw.strip().split('\n'):
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError:
            events.append({'type': 'UNPARSED', 'raw': line[:200]})
    return code.strip(), events

def summarize(events):
    kinds = {}
    answer_parts, sources = [], []
    modo = None
    for e in events:
        t = e.get('type')
        kinds[t] = kinds.get(t, 0) + 1
        if t == 'delta':
            answer_parts.append(e.get('text', ''))
        elif t == 'sources':
            sources = [a['id'] for a in e.get('articulos', [])]
        elif t == 'modo':
            modo = e
    answer = ''.join(answer_parts)
    return kinds, modo, sources, answer

# Test 1: replay saved response
saved = open('/home/z/my-project/site-src/api_test1.json', encoding='utf-8').read()
evs = []
for line in saved.strip().split('\n'):
    if line.strip():
        try: evs.append(json.loads(line))
        except Exception: pass
kinds, modo, sources, answer = summarize(evs)
print('=== TEST 1 (requisitos alcalde) ===')
print('event kinds:', kinds)
print('modo:', modo)
print('sources:', sources)
print('answer (%d chars):' % len(answer))
print(answer[:1200])
print()

# Test 2: live query, wording that likely needs synthesis/IA
code, evs2 = ask('¿Puedo podar un árbol frente a mi casa o necesito permiso municipal?')
kinds2, modo2, sources2, answer2 = summarize(evs2)
print('=== TEST 2 (podar árbol, live) HTTP', code, '===')
print('event kinds:', kinds2)
print('modo:', modo2)
print('sources:', sources2)
print('answer (%d chars):' % len(answer2))
print(answer2[:1500])
