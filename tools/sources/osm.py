#!/usr/bin/env python3
"""从 OpenStreetMap（Overpass）取站序、轨道、河道，并和 reference/ 里存的比对。参数在 reference/sources.json。

  osm.py find <城市>            列出范围内的线路关系（找新线、换编号时用）
  osm.py check <城市>           重新抓站序，和 reference/<城市>/osm_stops_xy.json 比：线网有没有变
  osm.py fetch <城市> <目录>     抓站序、轨道、河道，写到指定目录（不覆盖 reference/，看过再自己拷）
  osm.py raw <城市> <文件>       把 find 范围内的线路关系连同车站原样存下来，给 shared_stops.py 用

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


def main(cmd, city, *a):
    if city not in CFG or city == '说明': sys.exit('sources.json 里只有：' + '、'.join(k for k in CFG if k != '说明'))
    c = CFG[city]
    if cmd == 'find':
        for e in sorted(found(c, 'out tags;'), key=lambda e: (e['tags'].get('route', ''), e['tags'].get('ref', ''))): t = e['tags']; print(e['id'], t.get('route'), t.get('ref', '-'), t.get('name', ''), '|', t.get('operator', ''))
    elif cmd == 'raw': d = found(c, 'out body;node(r);out body;'); json.dump({'elements': d}, open(a[0], 'w'), ensure_ascii=False); print(len(d), '个对象 →', a[0])
    elif cmd in ('check', 'fetch'):
        if not c['relations']: sys.exit(f'{city} 的站序不是按线路关系取的，见 docs/DATA.md')
        G = get_stops(c)
        if cmd == 'check':
            old = json.load(open(os.path.join(REF, city, 'osm_stops_xy.json'))); old = old.get('lines', old); bad = 0
            for l, s in old.items():
                x = [norm(k if isinstance(k, str) else k[0]) for k in s]; y = [norm(k[0]) for k in G.get(l, [])]
                if l not in c['relations']: print(f'  {l}：没有登记关系编号，跳过'); continue
                if x in (y, y[::-1]): continue
                bad += 1; print(f'  {l} 不同：少了', [k for k in x if k not in y] or '无', '多了', [k for k in y if k not in x] or '无', '' if set(x) ^ set(y) else '（站一样，次序或环线接缝不同）')
            print(f'{city}：{len(old)} 条线，{bad} 条和存的不同')
            return
        os.makedirs(a[0], exist_ok=True); w = lambda f, d: (json.dump(d, open(os.path.join(a[0], f), 'w'), ensure_ascii=False), print('→', os.path.join(a[0], f)))
        w('stops.json', G); (lo, la), k = c['origin'], math.cos(math.radians(c['lat'])) * 111320; xy = lambda g: [[round((p['lon'] - lo) * k, 1), round((la - p['lat']) * 111320, 1)] for p in g if p]
        inv = {v: k for k, v in c['relations'].items()}; time.sleep(5)
        w('tracks.json', {inv[r['id']]: [xy(m['geometry']) for m in r['members'] if m['type'] == 'way' and m['role'] in ('', 'forward', 'backward', 'main') and m.get('geometry')] for r in ask('[out:json][timeout:170];relation(id:' + ','.join(map(str, inv)) + ');out geom;')})
        if 'rivers' in c:
            time.sleep(5); v = c['rivers']; out = {}
            for e in ask(f'[out:json][timeout:120];way["waterway"~"^({v["kind"]})$"]["name"~"{v["names"]}"]{box(v["bbox"])};out tags geom;'): out.setdefault(e['tags']['name'], []).append(xy(e['geometry']))
            w('rivers.json', out)
    else: sys.exit(__doc__)


if __name__ == '__main__':
    if len(sys.argv) < 3 or (sys.argv[1] in ('fetch', 'raw') and len(sys.argv) < 4): sys.exit(__doc__)
    main(*sys.argv[1:])
