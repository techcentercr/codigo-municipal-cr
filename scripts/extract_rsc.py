#!/usr/bin/env python3
"""Extract RSC flight payload from the Next.js HTML and inspect its structure."""
import re, json, sys

html = open('/home/z/my-project/site-src/index.html', encoding='utf-8').read()

# Next.js stores flight data in self.__next_f.push([1,"..."]) script tags
chunks = re.findall(r'self\.__next_f\.push\(\[1,\s*("(?:[^"\\]|\\.)*")\]\)', html, re.S)
payload = ''.join(json.loads(c) for c in chunks)
print('payload chars:', len(payload))

open('/home/z/my-project/site-src/rsc_payload.txt', 'w', encoding='utf-8').write(payload)

# Look for key markers
for marker in ['articles', 'articulos', 'ARTICLES', 'articulo', 'title', 'data:', 'api', 'search', 'embed', 'json']:
    idxs = [m.start() for m in re.finditer(re.escape(marker), payload)][:5]
    print(f'{marker!r}: {len(idxs)} hits (first at {idxs[:3]})')

print('\n--- first 1500 chars ---')
print(payload[:1500])
