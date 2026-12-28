#!/usr/bin/env python3
"""找漏画的换乘：OpenStreetMap 里几条线停同一处（260 米内），图上却没有都连上的站。
官方图在郊外截断的地方最容易漏（巴黎的邦迪、罗尼就是这样找出来的）。

用法: osm.py raw paris /tmp/paris.json && shared_stops.py /tmp/paris.json maps/paris-full.json
只比图上有的线；带 ★ 的先看，其余多半只是名字不同。输出要人工逐条看：有意省略的站、名字不同的站也会列出来。站名按外文名前七个字母对，适合拉丁文字的城市。
"""
import collections, json, math, re, sys, unicodedata
nz = lambda t: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', t.lower()).encode('ascii', 'ignore').decode())
if len(sys.argv) != 3: sys.exit(__doc__)
els = json.load(open(sys.argv[1]))['elements']; M = json.load(open(sys.argv[2])); S = M['stations']; N = {e['id']: e for e in els if e['type'] == 'node'}
mine = collections.defaultdict(set)
for l in M['lines']:
    for p in [l['path']] + [b if isinstance(b, list) else b['path'] for b in l.get('branches', [])]:
        for q in p:
            k = q if isinstance(q, str) else q.get('s') if isinstance(q, dict) else None
            if k: mine[k].add(l['name'])
line = {n.lower(): n for v in mine.values() for n in v}; at = collections.defaultdict(dict)
for e in els:
    l = line.get(e.get('tags', {}).get('ref', '').lower()) if e['type'] == 'relation' else None
    for m in e['members'] if l else []:
        n = N.get(m['ref']) if m['type'] == 'node' else None
        if n and n.get('tags', {}).get('name'): at[l].setdefault(n['tags']['name'], (n['lat'], n['lon']))
print('OpenStreetMap 里没找到的线：', sorted(set(line.values()) - set(at)) or '无')
pts = [(l, n, c) for l in at for n, c in at[l].items()]; d = lambda a, b: math.hypot((a[0] - b[0]) * 111200, (a[1] - b[1]) * 111320 * math.cos(math.radians(a[0])))
full = [(k, v) for k, v in mine.items()]; names = collections.defaultdict(list); seen = set(); found = 0
for k, v in S.items(): names[nz(v.get('en') or k)[:7]].append(k)
for l, n, c in pts:
    near = {x for x, _, z in pts if d(c, z) < 260} | {l}; key = (nz(n)[:8], tuple(sorted(near)))
    if len(near) < 2 or key in seen: continue
    seen.add(key); hit = names.get(nz(n)[:7], []); got = set().union(*(mine[k] for k in hit))
    if near - got:
        found += 1; same = [S[k].get('name', k).replace('\n', '') for k, v in full if near <= v]
        print(f'{n}：实际 {"、".join(sorted(near))}；图上', '，'.join(f'{S[k].get("name", k)}（{"、".join(sorted(mine[k]))}）'.replace('\n', '') for k in hit) or '没有这个名字', f'｜线都连上的站有：{"、".join(same[:3])}，看是不是同一处' if same else '｜★ 没有哪一站把这些线都连上')
print(found, '处要看')
