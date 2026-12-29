#!/usr/bin/env python3
"""从 OpenStreetMap（Overpass）取站序、轨道、河道，并和 reference/ 里存的比对。参数在 reference/sources.json。

  osm.py find <城市>            列出范围内的线路关系：编号、线号、站数、起讫，每条线先列站数最多的五条，--all 全列
  osm.py check <城市>           重新抓站序，和 reference/<城市>/ 里存的比：线网有没有变
  osm.py fetch <城市> <目录>     抓站序、轨道、河道，按 reference/ 里的文件名和格式写到指定目录；看过再拷进 reference/<城市>/
  osm.py raw <城市> <文件>       把 find 范围内的线路关系连同车站原样存下来，给 shared_stops.py 用

新城市先在 sources.json 里加一段，至少写 origin、lat 和 find，用 find 挑出编号再填 relations。怎么挑见 docs/NEW_CITY.md。
抓回来的站名是当地文字的原名。Overpass 忙的时候会 429 / 504，脚本会等一等再试，换备用服务器。
"""
import json, math, os, re, sys, time, urllib.parse, urllib.request
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'); REF = os.path.join(R, 'reference')
CFG = json.load(open(os.path.join(REF, 'sources.json')))
HOSTS = ('https://overpass-api.de/api/interpreter', 'https://overpass.kumi.systems/api/interpreter')


def ask(q):
    for i in range(6):
        h = HOSTS[i % 2]
        try:
            r = urllib.request.Request(h, data=urllib.parse.urlencode({'data': q}).encode(), headers={'User-Agent': 'metro-map-check/1.0'})
            return json.load(urllib.request.urlopen(r, timeout=180))['elements']
        except Exception as e: print(f'  {h.split("/")[2]}：{e}，20 秒后再试', file=sys.stderr); time.sleep(20)
    sys.exit('Overpass 一直没有响应，过一会儿再试')


def box(b): return '(' + ','.join(map(str, b)) + ')'
def found(c, out): f = c['find']; return ask(f'[out:json][timeout:170];relation["type"="route"]["route"~"^({f["route"]})$"]{box(f["bbox"])};{out}')


def stops(c, els):
    """{线: [(站名, x, y)]}，x 向东、y 向南，单位米"""
    N = {e['id']: e for e in els if e['type'] == 'node'}; (lo, la), k = c['origin'], math.cos(math.radians(c['lat'])) * 111320
    xy = lambda n: (n['tags'].get('name', '?'), round((n['lon'] - lo) * k, 1), round((la - n['lat']) * 111320, 1)); G = {}
    for l, i in c['relations'].items():
        rel = next((e for e in els if e['type'] == 'relation' and e['id'] == i), None)
        if not rel: print(f'  {l}：关系 {i} 不在了，用 find 找新编号'); continue
        G[l] = [xy(N[m['ref']]) for m in rel['members'] if m['type'] == 'node' and m['role'].startswith('stop') and N.get(m['ref'], {}).get('tags')]
    return G


def get_stops(c): ids = ','.join(map(str, c['relations'].values())); return stops(c, ask(f'[out:json][timeout:170];relation(id:{ids})->.r;.r out body;node(r.r);out body;'))


def norm(s): s = re.sub(r'[（(〈<].*?[)）〉>]', '', s); return re.sub(r'[\s・·‐–—-]|駅$|^新線', '', s).replace('ヶ', 'ケ').replace('ッ', 'ツ').lower()
def save(d, f, data): p = os.path.join(d, f); json.dump(data, open(p, 'w'), ensure_ascii=False); print('→', p)


def paris(c):
    """巴黎地铁按线号存全部往返关系：{线: [{name, stops: [[站名, 纬度, 经度]]}]}"""
    els = found(dict(c, find=dict(c['find'], route='subway|light_rail')), 'out body;node(r);out body;'); N = {e['id']: e for e in els if e['type'] == 'node'}; G = {}
    for e in els:
        l = e.get('tags', {}).get('ref', ''); l = l.lower() if l[:1].isdigit() else l
        s = [[N[m['ref']]['tags']['name'], round(N[m['ref']]['lat'], 5), round(N[m['ref']]['lon'], 5)] for m in e.get('members', []) if m['type'] == 'node' and m['role'].startswith('stop') and N.get(m['ref'], {}).get('tags', {}).get('name')]
        if s: G.setdefault(l, []).append(dict(name=e['tags'].get('name', ''), stops=s))
    return G


def net(c, city, d):
    """共用引擎（maps/build/lib/engine.py）用的格式：net.json 站序、位置、外文名，tracks.json 轨道，rivers.json 河道，都是平面米数。
    relations 的值可以是编号列表：几段接起来是一条线（接头的站只留一次）。split 把同名的两站分开：{"线": {"原名": "图上的键"}}；drop 去掉没开通的站；insert 补上关系里漏掉的站：{"线": [[站, 排在它前面的站, x, y, 外文名]]}；cut 只留两站之间的一段（支线关系常从头画到尾）；en 改外文名。"""
    os.makedirs(d, exist_ok=True); (lo, la), k = c['origin'], math.cos(math.radians(c['lat'])) * 111320; xy = lambda p: [round((p['lon'] - lo) * k, 1), round((la - p['lat']) * 111320, 1)]
    rel = {l: v if isinstance(v, list) else [v] for l, v in c['relations'].items()}; ids = ','.join(str(i) for v in rel.values() for i in v)
    els = ask(f'[out:json][timeout:170];relation(id:{ids})->.r;.r out geom;node(r.r);out body;'); N = {e['id']: e for e in els if e['type'] == 'node'}; R_ = {e['id']: e for e in els if e['type'] == 'relation'}
    lines, pos, en, tracks = {}, {}, {}, {}; canon = lambda l, n: c.get('split', {}).get(l, {}).get(n) or c.get('rename', {}).get(n, n)      # 不去“站”字：上海火车站、重庆西站本来就叫这个
    for l, v in rel.items():
        s = []
        for i in v:
            if i not in R_: print(f'  {l}：关系 {i} 不在了，用 find 找新编号'); continue
            for m in R_[i]['members']:
                n = N.get(m['ref']) if m['type'] == 'node' and m['role'].startswith('stop') and 'inactive' not in m['role'] else None
                if not n: continue
                key = canon(l, n.get('tags', {}).get('name', '?'))
                if key in c.get('drop', []) or (s and s[-1] == key): continue
                s.append(key); pos.setdefault(key, []).append(xy(n)); en.setdefault(key, n.get('tags', {}).get('name:en') or '')
                if not en[key]: en[key] = n.get('tags', {}).get('name:en') or ''
            tracks.setdefault(l, []).extend([xy(p) for p in m['geometry'] if p] for m in R_[i]['members'] if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward', 'main') and m.get('geometry'))
        for q, prev, x, y, e in c.get('insert', {}).get(l, []): s.insert(s.index(prev) + 1, q); pos.setdefault(q, []).append([x, y]); en[q] = e
        if l in c.get('cut', {}): i, j = sorted(s.index(q) for q in c['cut'][l]); s = s[i:j + 1]
        lines[l] = s
    used = {q for v in lines.values() for q in v}; pos = {q: v for q, v in pos.items() if q in used}; en = {q: v for q, v in en.items() if q in used}
    far = {q: round(max(math.dist(a, b) for a in v for b in v)) for q, v in pos.items()}
    for q, m in far.items():
        if m > 700: print(f'  {q}：同名站台相距 {m} m，确认是不是同一站')
    pos = {q: [round(sum(p[i] for p in v) / len(v), 1) for i in (0, 1)] for q, v in pos.items()}; en.update(c.get('en', {}))
    save(d, 'net.json', dict(lines=lines, pos=pos, en=en)); save(d, 'tracks.json', {l: [[[round(x), round(y)] for x, y in w] for w in v] for l, v in tracks.items()})
    if 'rivers' in c:
        time.sleep(5); v = c['rivers']; out = {}; add = v.get('add', {})
        for e in ask(f'[out:json][timeout:120];(way["waterway"~"^({v["kind"]})$"]["name"~"{v["names"]}"]{box(v["bbox"])};' + ''.join(f'way({i});' for i in add) + ');out tags geom;'):
            n = add.get(str(e['id'])) or e['tags']['name']; out.setdefault(v.get('rename', {}).get(n, n), []).append([[round(z) for z in xy(p)] for p in e['geometry']])
        save(d, 'rivers.json', out)
    print(len(lines), '条线', len(pos), '站；没有外文名的：', ' '.join(q for q in en if not en[q]) or '无')


def main(cmd, city, *a):
    if city not in CFG or city == '说明': sys.exit('sources.json 里只有：' + '、'.join(k for k in CFG if k != '说明') + '；新城市先在里面加一段')
    c = CFG[city]; ref = os.path.join(REF, city)
    if cmd == 'find':
        els = found(c, 'out body;node(r);out body;'); N = {e['id']: e.get('tags', {}).get('name', '?') for e in els if e['type'] == 'node'}
        L = {}
        for e in els:
            if e['type'] == 'relation': L.setdefault((e['tags'].get('route', ''), e['tags'].get('ref', '-')), []).append((e, [N.get(m['ref'], '?') for m in e['members'] if m['type'] == 'node' and m['role'].startswith('stop')]))
        for (r, ref), v in sorted(L.items()):
            v.sort(key=lambda z: -len(z[1])); show = v if '--all' in a else v[:5]
            for e, s in show: print(e['id'], r, ref, f'{len(s)} 站', f'{s[0]} → {s[-1]}' if s else '（没有车站）', '|', e['tags'].get('name', ''), '|', e['tags'].get('operator', ''))
            if len(v) > len(show): print(f'   …{ref} 还有 {len(v) - len(show)} 条更短的，加 --all 全列')
    elif cmd == 'raw': d = found(c, 'out body;node(r);out body;'); json.dump({'elements': d}, open(a[0], 'w'), ensure_ascii=False); print(len(d), '个对象 →', a[0])
    elif city == 'paris' and cmd in ('check', 'fetch'):
        G = paris(c)
        if cmd == 'fetch': os.makedirs(a[0], exist_ok=True); save(a[0], 'osm_lines.json', G); return
        old = json.load(open(os.path.join(ref, 'osm_lines.json'))); bad = 0; st = lambda v: {norm(q[0]) for r in v for q in r['stops']}
        for l in sorted(old):                                         # 机场摆渡线等同号的关系，和存的一站都不重，不算
            x = st(old[l]); y = st([r for r in G.get(l, []) if st([r]) & x])
            if x != y: bad += 1; print(f'  {l} 不同：少了', sorted(x - y) or '无', '多了', sorted(y - x) or '无')
        print(f'paris：{len(old)} 条线，{bad} 条的车站和存的不同（只比有哪些站）')
    elif cmd in ('check', 'fetch'):
        if not c.get('relations'): sys.exit(f'{city} 没有登记线路关系：老城市见 docs/DATA.md，新城市先 find 再填 relations')
        if c.get('format') == 'net' and cmd == 'check':
            import tempfile
            with tempfile.TemporaryDirectory() as t:
                net(dict({q: v for q, v in c.items() if q != 'rivers'}), city, t); new = json.load(open(os.path.join(t, 'net.json')))['lines']
            old = json.load(open(os.path.join(ref, 'net.json')))['lines']; bad = [l for l in new if new[l] not in (old.get(l), (old.get(l) or [])[::-1])]
            for l in bad: print(f'  {l} 不同：少了', [q for q in old.get(l, []) if q not in new[l]] or '无', '多了', [q for q in new[l] if q not in old.get(l, [])] or '无')
            print(f'{city}：{len(old)} 条线，{len(bad)} 条和存的不同'); return
        f = os.path.join(ref, 'osm_stops_xy.json'); old = json.load(open(f)) if os.path.exists(f) else None; full = c.get('format') == 'tracks'      # tracks：站序、站台、轨道分开存（东京）
        if cmd == 'check' and old is None: sys.exit(f'还没有 {f}，先用 fetch 取一份放进去')
        G = get_stops(c); seq = old['lines'] if old and full else old
        if cmd == 'check':
            bad = 0
            for l, s in seq.items():
                x = [norm(k if isinstance(k, str) else k[0]) for k in s]; y = [norm(c.get('rename', {}).get(k[0], k[0])) for k in G.get(l, [])]
                if l not in c['relations']: print(f'  {l}：没有登记关系编号，跳过'); continue
                if x in (y, y[::-1]): continue
                bad += 1; print(f'  {l} 不同：少了', [k for k in x if k not in y] or '无', '多了', [k for k in y if k not in x] or '无', '' if set(x) ^ set(y) else '（站一样，次序或环线接缝不同）')
            print(f'{city}：{len(seq)} 条线，{bad} 条和存的不同'); return
        if c.get('format') == 'net': return net(c, city, a[0])
        os.makedirs(a[0], exist_ok=True); (lo, la), k = c['origin'], math.cos(math.radians(c['lat'])) * 111320; xy = lambda g: [[round((p['lon'] - lo) * k, 1), round((la - p['lat']) * 111320, 1)] for p in g if p]
        if full:
            pos = {}; canon = lambda n: c.get('rename', {}).get(re.sub('〈.*?〉|駅$', '', n), re.sub('〈.*?〉|駅$', '', n))
            for l, s in G.items(): [pos.setdefault(canon(n), []).append([l, x, y]) for n, x, y in s]
            save(a[0], 'osm_stops_xy.json', dict(lines={l: [canon(n) for n, _, _ in s] for l, s in G.items()}, pos=pos))
        else:
            for l in (old or {}):
                if l not in G: G[l] = old[l]; print(f'  {l}：没有登记关系编号，照抄现有的')
            save(a[0], 'osm_stops_xy.json', {l: [[c.get('rename', {}).get(n, n), round(x), round(y)] for n, x, y in s] for l, s in G.items()})
        if full or old is None:                                       # 轨道几何：核对交叉、过河最准，新城市一并取
            time.sleep(5); inv = {v: k for k, v in c['relations'].items()}
            save(a[0], 'osm_tracks_xy.json', {inv[r['id']]: [xy(m['geometry']) for m in r['members'] if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward', 'main') and m.get('geometry')] for r in ask('[out:json][timeout:170];relation(id:' + ','.join(map(str, inv)) + ');out geom;')})
        if 'rivers' in c:
            time.sleep(5); v = c['rivers']; add = v.get('add', {}); out = {}
            els = ask(f'[out:json][timeout:120];(way["waterway"~"^({v["kind"]})$"]["name"~"{v["names"]}"]{box(v["bbox"])};' + ''.join(f'way({i});' for i in add) + ');out tags geom;'); els = [dict(e, tags={'name': add.get(str(e['id'])) or e['tags']['name']}) for e in els if e['id'] not in v.get('skip', [])]
            if full: [out.setdefault(e['tags']['name'], []).append(xy(e['geometry'])) for e in els]; save(a[0], 'osm_rivers_xy.json', out)
            else: save(a[0], 'osm_rivers.json', {'elements': [dict(tags={'name': e['tags']['name']}, geometry=e['geometry']) for e in els]})
    else: sys.exit(__doc__)


if __name__ == '__main__':
    if len(sys.argv) < 3 or (sys.argv[1] in ('fetch', 'raw') and len(sys.argv) < 4): sys.exit(__doc__)
    main(*sys.argv[1:])
