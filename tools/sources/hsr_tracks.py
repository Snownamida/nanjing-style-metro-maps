#!/usr/bin/env python3
"""中国高铁：从 OpenStreetMap 取全国高铁轨道，算出各线站序，并沿轨道逐对核对图上相邻的城市。

  hsr_tracks.py fetch <缓存目录>     抓线路关系、几何（约 30 MB）和车站，已有的文件不重抓
  hsr_tracks.py order <缓存目录>     由几何算各线站序，写 <缓存目录>/osm_lines.json（reference/hsr/osm_lines.json 就是这样来的）
  hsr_tracks.py verify <缓存目录>    把全部轨道并成一张图走最短路，核对 hsr/design.py 里每一对相邻城市：通不通、绕不绕、路上有没有漏画的城市

verify 在 2026-12-28 的结果：495 对，沿轨道直达且中间无漏站 381，中间贴着别的城市 10，绕远 29，数据缺 75。
后三类当时都另查了维基线路列表和新闻。OSM 里没有的线查不到，不等于画错。
"""
import collections, glob, heapq, json, math, os, re, sys, time, urllib.parse, urllib.request
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')


def fetch(S):
    from osm import ask
    os.makedirs(S, exist_ok=True)

    def get(f, q):
        if not os.path.exists(S + f): json.dump({'elements': ask(q)}, open(S + f, 'w'), ensure_ascii=False); time.sleep(5)
        return json.load(open(S + f))['elements']
    cn = '[out:json][timeout:170];area["ISO3166-1"="CN"][admin_level=2]->.c;'
    rel = get('osm_rel.json', cn + 'relation(area.c)["type"="route"]["route"~"^(railway|tracks)$"]["name"~"高速|高铁|客运专线|客专|城际|快速|铁路"];out tags;')
    MORE = '川青铁路 银巴铁路 沪苏通铁路 青连铁路 钦防铁路 防东铁路 甬台温铁路 衢丽铁路 龙烟铁路 长西铁路'.split()      # 名字里没有“高速”的
    ids = []
    for e in rel:
        n, r = e['tags'].get('name', ''), e['tags'].get('ref', '')
        if re.search('联络|疏解|旧线', n): continue
        if re.fullmatch(r'3\d{3}', r) or re.search('高速|客专|客运专线|城际|高铁', n) or n in MORE: ids.append((e['id'], n, r))
    json.dump(ids, open(S + 'ids.json', 'w'), ensure_ascii=False)
    for i in range(0, len(ids), 40): get(f'geom{i // 40}.json', '[out:json][timeout:160];rel(id:' + ','.join(str(x[0]) for x in ids[i:i + 40]) + ');out geom;')
    no = '["station"!~"subway|light_rail|monorail"]'
    st = get('stations.json', cn + f'(node(area.c)["railway"~"^(station|halt)$"]{no};way(area.c)["railway"="station"]{no};rel(area.c)["railway"="station"]{no};);out center tags;')
    print(len(ids), '条线路关系，', len(st), '个车站 →', S)


def order(S):
    K = 111320
    def P(lo,la): return (lo*K*math.cos(math.radians(la)),la*K)
    st=[]
    for e in json.load(open(S+'stations.json'))['elements']:
        t=e.get('tags',{}); n=t.get('name:zh-Hans') or t.get('name:zh') or t.get('name')
        c=e.get('center',e)
        if not n or 'lon' not in c: continue
        if t.get('usage')=='freight' or t.get('railway:traffic_mode')=='freight' or t.get('station') in('monorail','subway','light_rail') or t.get('subway')=='yes': continue
        st.append((n.replace(' ',''),c['lon'],c['lat'],t))
    grid=collections.defaultdict(list)
    for i,(n,lo,la,t) in enumerate(st): grid[(int(lo*20),int(la*20))].append(i)
    ids={x[0]:x for x in json.load(open(S+'ids.json'))}; out={}
    for g in range(len(glob.glob(S+'geom*.json'))):
        for r in json.load(open(S+f'geom{g}.json'))['elements']:
            if r['type']!='relation': continue
            adj=collections.defaultdict(dict); 
            for m in r['members']:
                if m['type']!='way' or not m.get('geometry') or 'platform' in m.get('role',''): continue
                q=[(p['lon'],p['lat']) for p in m['geometry'] if p]
                for a,b in zip(q,q[1:]):
                    d=math.dist(P(*a),P(*b))
                    if a!=b: adj[a][b]=d; adj[b][a]=d
            if not adj: continue
            # 相邻断口接上
            ends=[k for k in adj if len(adj[k])==1]; eg=collections.defaultdict(list)
            for k in ends: eg[(int(k[0]*50),int(k[1]*50))].append(k)
            for k in ends:
                for dx in(-1,0,1):
                    for dy in(-1,0,1):
                        for o in eg.get((int(k[0]*50)+dx,int(k[1]*50)+dy),[]):
                            d=math.dist(P(*k),P(*o))
                            if o!=k and d<1500: adj[k].setdefault(o,d*1.3+5); adj[o].setdefault(k,d*1.3+5)
            def dij(s):
                D={s:0};pr={};h=[(0,s)]
                while h:
                    d,u=heapq.heappop(h)
                    if d>D[u]: continue
                    for v,w in adj[u].items():
                        if d+w<D.get(v,1e18): D[v]=d+w;pr[v]=u;heapq.heappush(h,(d+w,v))
                return D,pr
            seen=set(); comps=[]
            for k in list(adj):
                if k in seen: continue
                D,_=dij(k); seen|=set(D); a=max(D,key=D.get); D,pr=dij(a); b=max(D,key=D.get)
                if D[b]<8000: continue
                path=[b]
                while path[-1] in pr: path.append(pr[path[-1]])
                comps.append((D[b],path))
            res=[]
            for L,path in sorted(comps,reverse=True)[:6]:
                hit={}; s=0
                for i in range(len(path)):
                    if i: s+=math.dist(P(*path[i]),P(*path[i-1]))
                    lo,la=path[i]; p=P(lo,la)
                    for dx in(-1,0,1):
                        for dy in(-1,0,1):
                            for j in grid.get((int(lo*20)+dx,int(la*20)+dy),()):
                                d=math.dist(p,P(st[j][1],st[j][2]))
                                if d<450 and (j not in hit or d<hit[j][0]): hit[j]=(d,s)
                q=sorted((v[1],st[j][0],round(v[0]),j) for j,v in hit.items()); w=[]
                for s,n,d,j in q:
                    if any(x[1]==n for x in w): continue
                    w.append((round(s/1000,1),n,d,round(st[j][1],4),round(st[j][2],4)))
                res.append((round(L/1000),w))
            i=ids[r['id']]; out[r['id']]=dict(name=i[1],ref=i[2],comps=res)
    json.dump(out,open(S+'osm_lines.json','w'),ensure_ascii=False)
    for k,v in sorted(out.items(),key=lambda z:(z[1]['ref'] or '9999',z[1]['name'])):
        print('##',v['ref'],v['name'],k)
        for L,w in v['comps']: print('  ',L,'km:',' '.join(x[1]+('' if x[2]<150 else '?') for x in w))


def verify(S):
    """相邻格约 350 米；断口与并行股道按相邻格接通"""
    sys.path.insert(0, os.path.join(R, 'maps', 'build')); from hsr import design as D
    C = json.load(open(os.path.join(R, 'reference', 'hsr', 'osm_cities.json'))); L = {**D.M, **{k: [v] for k, v in D.R.items()}}
    km = lambda a, b: 111.2 * math.hypot(a[1] - b[1], (a[0] - b[0]) * math.cos(math.radians((a[1] + b[1]) / 2)))
    E = {}
    for l, ls in L.items():
        for s in ls:
            s = [k for k in s.split() if k[0] != '_']
            for a, b in zip(s, s[1:]): E.setdefault((a, b) if a < b else (b, a), []).append(l)
    names = {k for e in E for k in e}
    Q = 300                                              # 1/300 度 ≈ 350 米一格
    G = collections.defaultdict(dict)
    for g in range(len(glob.glob(S+'geom*.json'))):
        for r in json.load(open(S+f'geom{g}.json'))['elements']:
            for m in r.get('members', []):
                q = [(p['lon'], p['lat']) for p in (m.get('geometry') or []) if p]
                for a, b in zip(q, q[1:]):
                    n = max(1, int(max(abs(a[0] - b[0]), abs(a[1] - b[1])) * Q * 1.5) + 1)
                    pts = [(a[0] + (b[0] - a[0]) * t / n, a[1] + (b[1] - a[1]) * t / n) for t in range(n + 1)]
                    for u, v in zip(pts, pts[1:]):
                        cu, cv = (round(u[0] * Q), round(u[1] * Q)), (round(v[0] * Q), round(v[1] * Q))
                        if cu != cv:
                            d = km((cu[0] / Q, cu[1] / Q), (cv[0] / Q, cv[1] / Q)); G[cu][cv] = d; G[cv][cu] = d
    for u in list(G):                                    # 断口与并行股道：相邻格接通
        for dx in range(-3, 4):
            for dy in range(-3, 4):
                v = (u[0] + dx, u[1] + dy)
                if v != u and v in G and v not in G[u]:
                    d = km((u[0] / Q, u[1] / Q), (v[0] / Q, v[1] / Q)) + .6; G[u][v] = d; G[v][u] = d
    ST = collections.defaultdict(list)
    for e in json.load(open(S+'stations.json'))['elements']:
        t = e.get('tags', {}); n = (t.get('name:zh') or t.get('name') or '').replace('站', ''); c = e.get('center', e)
        if not n or 'lon' not in c: continue
        r = [k for k in names if n.startswith(k) and len(n) <= len(k) + 2 and (k not in C or km(C[k][1:], (c['lon'], c['lat'])) < 110)]
        if not r: continue
        k = max(r, key=len); u = (round(c['lon'] * Q), round(c['lat'] * Q))
        near = [(km((x / Q, y / Q), (c['lon'], c['lat'])), (x, y)) for x in range(u[0] - 5, u[0] + 6) for y in range(u[1] - 5, u[1] + 6) if (x, y) in G]
        if near: ST[k].append((min(near)[1], n))
    cell = collections.defaultdict(set)
    for k, v in ST.items():
        for u, n in v: cell[u].add(k)
    def route(a, b):
        T = {u for u, _ in ST[b]}; D = {u: 0 for u, _ in ST[a]}; pr = {}; h = [(0, u) for u in D]
        while h:
            d, u = heapq.heappop(h)
            if d > D[u]: continue
            if u in T:
                p = [u]
                while p[-1] in pr: p.append(pr[p[-1]])
                return d, p
            if d > 1400: return None
            for v, w in G[u].items():
                if d + w < D.get(v, 1e9): D[v] = d + w; pr[v] = u; heapq.heappush(h, (d + w, v))
    good, gap, via, long_ = [], [], [], []
    for (a, b), l in E.items():
        if not ST[a] or not ST[b]: gap.append((a, b, l[0], '缺站点:' + '/'.join(k for k in (a, b) if not ST[k]))); continue
        r = route(a, b)
        if not r: gap.append((a, b, l[0], '几何不连通')); continue
        d, p = r; s = km((p[0][0] / Q, p[0][1] / Q), (p[-1][0] / Q, p[-1][1] / Q))
        mid = []
        for u in p:
            for k in cell.get(u, ()):
                if k not in (a, b) and k not in mid: mid.append(k)
        if d > 1.45 * s + 15: long_.append((a, b, l[0], round(d), round(s), mid))
        elif mid: via.append((a, b, l[0], mid))
        else: good.append((a, b))
    print('总', len(E), '沿轨直达且中间无漏站', len(good), '| 中间贴着别的城市', len(via), '| 绕远', len(long_), '| 数据缺', len(gap))
    for t, x in (('中间贴着别的城市', via), ('绕远', long_), ('数据缺', gap)):
        print('==', t)
        for i in x: print('  ', *i)


if __name__ == '__main__':
    if len(sys.argv) != 3 or sys.argv[1] not in ('fetch', 'order', 'verify'): sys.exit(__doc__)
    dict(fetch=fetch, order=order, verify=verify)[sys.argv[1]](os.path.join(sys.argv[2], ''))
