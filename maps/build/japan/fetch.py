#!/usr/bin/env python3
"""日本新干线：把取回的原始数据整理成 reference/japan/ 的 net.json、tracks.json、coast.json、places.json。

  python3 maps/build/japan/fetch.py <原始数据目录>

不走 tools/sources/osm.py：新干线在 OpenStreetMap 上是 route=railway 的关系，车站没有 stop 角色；全国又太大，等距投影误差压不住。
原始数据目录里要有（Overpass 查询写在 QUERIES）：
  geom.json   新干线各线关系，out geom       relay.json  接力特急的线路关系，out geom
  nodes.json、st.json、m.json   车站节点，out body
  c.json、l.json   Natural Earth 1:10m 的 admin_0_countries、lakes（公有领域）

投影：兰伯特正形圆锥（GRS80 椭球），标准纬线 33°、42°，中央经线 136°，原点纬线 36°；再平移，让西北角 (128°E, 43°N) 附近为原点，x 向东、y 向南，单位米。
图上范围内（北纬 31.5–42 度）长度误差在 0.4% 以内，单一公式、不用分段。站距、角度都可以直接用。
"""
import heapq, json, math, os, sys
QUERIES = {
    'geom.json': '[out:json][timeout:170];relation(id:1565609,1837932,1860557,1860622,1926393,5263977,5361845,5361971,5947648,7356208,6105714,18877841,9326156);out geom;',
    'relay.json': '[out:json][timeout:170];relation(id:9827260,9830265,18827889,1871198);out geom;',
}
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '..', '..', 'reference', 'japan')

# ---- 投影 ----
A, F = 6378137.0, 1 / 298.257222101; E1 = math.sqrt(2 * F - F * F); LAT1, LAT2, LAT0, LON0 = 33, 42, 36, 136
_m = lambda p: math.cos(p) / math.sqrt(1 - (E1 * math.sin(p)) ** 2)
_t = lambda p: math.tan(math.pi / 4 - p / 2) / ((1 - E1 * math.sin(p)) / (1 + E1 * math.sin(p))) ** (E1 / 2)
_r = math.radians; N = (math.log(_m(_r(LAT1))) - math.log(_m(_r(LAT2)))) / (math.log(_t(_r(LAT1))) - math.log(_t(_r(LAT2)))); K = _m(_r(LAT1)) / (N * _t(_r(LAT1)) ** N)
def lcc(lon, lat): r = A * K * _t(_r(lat)) ** N; r0 = A * K * _t(_r(LAT0)) ** N; th = N * _r(lon - LON0); return r * math.sin(th), -(r0 - r * math.cos(th))
X0, Y0 = lcc(128, 43)
def xy(lon, lat): x, y = lcc(lon, lat); return x - X0, y - Y0
def scale(lat): return A * K * _t(_r(lat)) ** N * N / (A * _m(_r(lat)))

# ---- 站序：(日文名, 图上的简体名, 英文名)。逐线对过日文维基站表；东海道、山阳、九州对过 Smart-EX，JR 东日本各线对过官网英文时刻表 ----
S = lambda t: [tuple(l.split('|')) for l in t.split('\n') if l.strip()]
STN = S('''
東京|东京|Tokyo
品川|品川|Shinagawa
新横浜|新横滨|Shin-Yokohama
小田原|小田原|Odawara
熱海|热海|Atami
三島|三岛|Mishima
新富士|新富士|Shin-Fuji
静岡|静冈|Shizuoka
掛川|挂川|Kakegawa
浜松|滨松|Hamamatsu
豊橋|丰桥|Toyohashi
三河安城|三河安城|Mikawa-Anjo
名古屋|名古屋|Nagoya
岐阜羽島|岐阜羽岛|Gifu-Hashima
米原|米原|Maibara
京都|京都|Kyoto
新大阪|新大阪|Shin-Osaka
新神戸|新神户|Shin-Kobe
西明石|西明石|Nishi-Akashi
姫路|姬路|Himeji
相生|相生|Aioi
岡山|冈山|Okayama
新倉敷|新仓敷|Shin-Kurashiki
福山|福山|Fukuyama
新尾道|新尾道|Shin-Onomichi
三原|三原|Mihara
東広島|东广岛|Higashi-Hiroshima
広島|广岛|Hiroshima
新岩国|新岩国|Shin-Iwakuni
徳山|德山|Tokuyama
新山口|新山口|Shin-Yamaguchi
厚狭|厚狭|Asa
新下関|新下关|Shin-Shimonoseki
小倉|小仓|Kokura
博多|博多|Hakata
新鳥栖|新鸟栖|Shin-Tosu
久留米|久留米|Kurume
筑後船小屋|筑后船小屋|Chikugo-Funagoya
新大牟田|新大牟田|Shin-Omuta
新玉名|新玉名|Shin-Tamana
熊本|熊本|Kumamoto
新八代|新八代|Shin-Yatsushiro
新水俣|新水俣|Shin-Minamata
出水|出水|Izumi
川内|川内|Sendai
鹿児島中央|鹿儿岛中央|Kagoshima-Chuo
武雄温泉|武雄温泉|Takeo-Onsen
嬉野温泉|嬉野温泉|Ureshino-Onsen
新大村|新大村|Shin-Omura
諫早|谏早|Isahaya
長崎|长崎|Nagasaki
上野|上野|Ueno
大宮|大宫|Omiya
小山|小山|Oyama
宇都宮|宇都宫|Utsunomiya
那須塩原|那须盐原|Nasushiobara
新白河|新白河|Shin-Shirakawa
郡山|郡山|Koriyama
福島|福岛|Fukushima
白石蔵王|白石藏王|Shiroishizao
仙台|仙台|Sendai
古川|古川|Furukawa
くりこま高原|栗驹高原|Kurikoma-Kogen
一ノ関|一之关|Ichinoseki
水沢江刺|水泽江刺|Mizusawaesashi
北上|北上|Kitakami
新花巻|新花卷|Shin-Hanamaki
盛岡|盛冈|Morioka
いわて沼宮内|岩手沼宫内|Iwate-Numakunai
二戸|二户|Ninohe
八戸|八户|Hachinohe
七戸十和田|七户十和田|Shichinohe-Towada
新青森|新青森|Shin-Aomori
奥津軽いまべつ|奥津轻今别|Okutsugaru-Imabetsu
木古内|木古内|Kikonai
新函館北斗|新函馆北斗|Shin-Hakodate-Hokuto
熊谷|熊谷|Kumagaya
本庄早稲田|本庄早稻田|Honjowaseda
高崎|高崎|Takasaki
上毛高原|上毛高原|Jomo-Kogen
越後湯沢|越后汤泽|Echigo-Yuzawa
浦佐|浦佐|Urasa
長岡|长冈|Nagaoka
燕三条|燕三条|Tsubamesanjo
新潟|新潟|Niigata
安中榛名|安中榛名|Annakaharuna
軽井沢|轻井泽|Karuizawa
佐久平|佐久平|Sakudaira
上田|上田|Ueda
長野|长野|Nagano
飯山|饭山|Iiyama
上越妙高|上越妙高|Joetsumyoko
糸魚川|糸鱼川|Itoigawa
黒部宇奈月温泉|黑部宇奈月温泉|Kurobe-Unazukionsen
富山|富山|Toyama
新高岡|新高冈|Shin-Takaoka
金沢|金泽|Kanazawa
小松|小松|Komatsu
加賀温泉|加贺温泉|Kagaonsen
芦原温泉|芦原温泉|Awaraonsen
福井|福井|Fukui
越前たけふ|越前武生|Echizen-Takefu
敦賀|敦贺|Tsuruga
米沢|米泽|Yonezawa
高畠|高畠|Takahata
赤湯|赤汤|Akayu
かみのやま温泉|上山温泉|Kaminoyama-Onsen
山形|山形|Yamagata
天童|天童|Tendo
さくらんぼ東根|樱桃东根|Sakurambohigashine
村山|村山|Murayama
大石田|大石田|Oishida
新庄|新庄|Shinjo
雫石|雫石|Shizukuishi
田沢湖|田泽湖|Tazawako
角館|角馆|Kakunodate
大曲|大曲|Omagari
秋田|秋田|Akita
博多南|博多南|Hakata-Minami
ガーラ湯沢|Gala汤泽|GALA Yuzawa
''')
ZH = {j: z for j, z, _ in STN}; ORDER = [z for _, z, _ in STN]; EN = {z: e for _, z, e in STN}; I = {z: i for i, z in enumerate(ORDER)}
rng = lambda a, b: ORDER[I[a]:I[b] + 1]
NORTH = ['东京', '上野', '大宫']
BASE = {      # 正式线路区间，一段轨道只属于一条线
    'TK': rng('东京', '新大阪'), 'SY': rng('新大阪', '博多'), 'KS': rng('博多', '鹿儿岛中央'), 'NK': rng('武雄温泉', '长崎'),
    'TH': NORTH + rng('小山', '新青森'), 'HK': rng('新青森', '新函馆北斗'), 'JE': ['大宫'] + rng('熊谷', '新潟'), 'HR': ['高崎'] + rng('安中榛名', '敦贺'),
    'YG': ['福岛'] + rng('米泽', '新庄'), 'AK': ['盛冈'] + rng('雫石', '秋田'), 'HM': ['博多', '博多南'], 'GL': ['越后汤泽', 'Gala汤泽'],
}
THROUGH = {   # 直通运行：从始发一直画到终点，只列平日每天有两趟以上定期列车停的站（上下行合计；依据见 facts.md）
    'HKt': NORTH + ['仙台', '盛冈'] + rng('岩手沼宫内', '新函馆北斗'),
    'YGt': NORTH + ['宇都宫', '郡山'] + BASE['YG'], 'AKt': NORTH + ['仙台'] + BASE['AK'],
    'JEt': ['东京', '上野'] + BASE['JE'], 'HRt': NORTH + ['熊谷', '本庄早稻田'] + BASE['HR'],
    'KSt': ['新大阪', '新神户', '姬路', '冈山', '福山', '广岛', '德山', '新山口', '新下关', '小仓'] + BASE['KS'],
}
RELAY = {'RK': ['博多', '新鸟栖', '武雄温泉'], 'RT': ['新大阪', '京都', '敦贺'], 'RS': ['名古屋', '米原', '敦贺']}      # 在来线接力特急，只列图上有的站
SRC = {'TK': [5263977], 'SY': [1837932], 'KS': [1565609], 'NK': [7356208], 'TH': [1860622, 9326156], 'HK': [5947648], 'JE': [1860557, 18877841], 'HR': [1926393],
       'YG': [5361845], 'AK': [5361971], 'HM': [6105714], 'GL': [], 'RT': [9827260], 'RS': [9830265]}
BY = {q: j for j, q in ZH.items()}
PICK = {'东京': 11329319854, '品川': 7792004174, '川内': 6055017024, '福岛': 206431759, '大宫': 264211486, '高崎': 3402288118, '德山': 8558302327, '敦贺': 11647297720, '新大阪': 3626952971, '新青森': 3921354047, '盛冈': 11522007330, '秋田': 263184903, '越后汤泽': 3548915150}


def main(raw):
    J = lambda f: json.load(open(os.path.join(raw, f)))
    rel = {e['id']: e for f in ('geom.json', 'relay.json') for e in J(f)['elements']}; node = {}; byname = {}
    for f in ('nodes.json', 'st.json', 'm.json'):
        for e in J(f)['elements']:
            if e['type'] == 'node' and e.get('tags', {}).get('name'): node[e['id']] = e; byname.setdefault(e['tags']['name'].removesuffix('駅'), []).append(e)
    ll = {}
    for z in ORDER:
        c = [node[PICK[z]]] if z in PICK else sorted(byname.get(BY[z], []), key=lambda e: e['tags'].get('railway') != 'station')
        if not c: sys.exit(f'没有车站节点：{z}')
        ll[z] = (c[0]['lon'], c[0]['lat'])
        far = [round(math.dist(xy(*ll[z]), xy(e['lon'], e['lat']))) for e in c]
        if max(far) > 700: print(f'  {z}：同名节点相距 {max(far)} m，用的是 {c[0]["id"]}')
    pos = {z: [round(v, 1) for v in xy(*ll[z])] for z in ORDER}

    def path(ids, seq):
        """相邻两站之间沿轨道取最短路；双线、侧线、渡线自然只剩一条"""
        G, P = {}, {}
        for i in ids:
            for m in rel[i]['members']:
                if m['type'] != 'way' or m['role'] == 'platform' or 'geometry' not in m: continue
                g = [(p['lon'], p['lat']) for p in m['geometry'] if p]
                for q in g: P.setdefault(q, xy(*q))
                for a, b in zip(g, g[1:]): d = math.dist(P[a], P[b]); G.setdefault(a, {})[b] = d; G.setdefault(b, {})[a] = d
        ends = [k for k in G if len(G[k]) == 1]                       # 断头之间 60 m 内的补上（关系里缺渡线）
        for a in ends:
            for b, q in P.items():
                if b != a and abs(q[0] - P[a][0]) < 60 and abs(q[1] - P[a][1]) < 60 and math.dist(q, P[a]) < 60: G[a].setdefault(b, 200); G[b].setdefault(a, 200)
        comp = {}                                                     # 关系里漏收的一小段（东北新干线一之关南、岩手沼宫内南各一处，八九百米）：两块轨道的断头直接连上
        for k in G:
            if k in comp: continue
            st = [k]; comp[k] = k
            while st:
                for m in G[st.pop()]:
                    if m not in comp: comp[m] = k; st.append(m)
        for i, a in enumerate(ends):
            for b in ends[:i]:
                d = math.dist(P[a], P[b])
                if comp[a] != comp[b] and d < 1000: G[a].setdefault(b, d); G[b].setdefault(a, d)
        near = lambda z: sorted((math.dist(P[k], pos[z]), k) for k in P)[:40]; out = []; L = {}; at = None
        for a, b in zip(seq, seq[1:]):
            goal = {k: d for d, k in near(b) if d < 900}; start = [(0, at)] if at else [(d, k) for d, k in near(a) if d < 900]
            dist = {k: d * 3 for d, k in start}; prev = {}; q = [(d, k) for k, d in dist.items()]; heapq.heapify(q); done = set(); best = None
            while q:
                d, k = heapq.heappop(q)
                if k in done: continue
                done.add(k)
                if best and d > best[0]: break
                if k in goal and (best is None or d + 3 * goal[k] < best[0]): best = (d + 3 * goal[k], k)
                for m, w in G[k].items():
                    if d + w < dist.get(m, 1e18): dist[m] = d + w; prev[m] = k; heapq.heappush(q, (d + w, m))
            if not best: print(f'    {a}—{b}：轨道不连通'); at = None; out.append([pos[a], pos[b]]); continue
            r = [best[1]]
            while r[-1] in prev: r.append(prev[r[-1]])
            r = r[::-1]; at = r[-1]; out.append([list(P[k]) for k in r]); L[a, b] = sum(math.dist(P[u], P[v]) for u, v in zip(r, r[1:]))
        return out, L

    tracks, km = {}, {}
    for l, ids in SRC.items():
        seq = BASE.get(l) or RELAY[l]
        if not ids: tracks[l] = [[pos[a], pos[b]] for a, b in zip(seq, seq[1:])]; continue
        tracks[l], L = path(ids, seq); km.update({f'{l} {a}—{b}': d for (a, b), d in L.items()}); print(f'  {l}：{len(seq)} 站，轨道 {sum(L.values()) / 1000:.1f} km')
    a, _ = path([18827889, 1871198], ['新鸟栖', '武雄温泉']); tracks['RK'] = a      # 博多—鸟栖走鹿儿岛本线，没有取
    seg = {}
    for l, s in BASE.items():
        for (p, q), g in zip(zip(s, s[1:]), tracks[l]): seg[p, q] = g; seg[q, p] = g[::-1]
    for l, s in THROUGH.items():                                      # 直通线的轨道由所经的正式线拼起来
        full = {'HKt': BASE['TH'] + BASE['HK'][1:], 'YGt': BASE['TH'][:BASE['TH'].index('福岛')] + BASE['YG'], 'AKt': BASE['TH'][:BASE['TH'].index('盛冈')] + BASE['AK'],
                'JEt': NORTH + BASE['JE'][1:], 'HRt': NORTH + ['熊谷', '本庄早稻田'] + BASE['HR'], 'KSt': BASE['SY'] + BASE['KS'][1:]}[l]
        assert [z for z in full if z in s] == s, l; tracks[l] = [seg[p, q] for p, q in zip(full, full[1:])]

    def rdp(p, t):
        if len(p) < 3: return p
        a, b = p[0], p[-1]; L = math.dist(a, b); keep, st = {0, len(p) - 1}, [(0, len(p) - 1)]
        while st:
            i, j = st.pop(); a, b = p[i], p[j]; L = math.dist(a, b) or 1e-9; m, k = 0, None
            for n in range(i + 1, j):
                u = max(0, min(1, ((p[n][0] - a[0]) * (b[0] - a[0]) + (p[n][1] - a[1]) * (b[1] - a[1])) / L / L)); d = math.dist(p[n], (a[0] + u * (b[0] - a[0]), a[1] + u * (b[1] - a[1])))
                if d > m: m, k = d, n
            if m > t: keep.add(k); st += [(i, k), (k, j)]
        return [p[i] for i in sorted(keep)]
    R = lambda g: [[round(x), round(y)] for x, y in g]
    lines = {**BASE, **THROUGH, **RELAY}; kind = {**{l: 'base' for l in BASE}, **{l: 'through' for l in THROUGH}, **{l: 'relay' for l in RELAY}}
    save('net.json', dict(lines=lines, kind=kind, pos=pos, en=EN, zh={z: z for z in ORDER}, ja={z: BY[z] for z in ORDER}, lonlat={z: [round(v, 5) for v in ll[z]] for z in ORDER}))
    save('tracks.json', {l: [R(rdp(g, 40)) for g in v] for l, v in tracks.items()})

    # ---- 海岸线：Natural Earth 的日本国界多边形，去掉小岛，粗化到 1.5 km ----
    area = lambda p: abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1]))) / 2e6
    f = next(e for e in J('ne/c.json')['features'] if e['properties']['ADM0_A3'] == 'JPN')['geometry']; coast = []
    for poly in (f['coordinates'] if f['type'] == 'MultiPolygon' else [f['coordinates']]):
        p = [xy(*q[:2]) for q in poly[0]]; c = [sum(q[i] for q in poly[0]) / len(poly[0]) for i in (0, 1)]
        if area(p) < 80 or c[1] < 30: continue
        coast.append(dict(name=isle(c, area(p)), km2=round(area(p)), ring=R(rdp(p, 1500))))
    coast.sort(key=lambda z: -z['km2']); lakes = {}
    for e in J('ne/l.json')['features']:
        g = e['geometry']; q = g['coordinates'][0] if g['type'] == 'Polygon' else g['coordinates'][0][0]; c = [sum(v[i] for v in q) / len(q) for i in (0, 1)]
        if 129 < c[0] < 146 and 31 < c[1] < 44 and not (c[0] < 131 and c[1] > 35): lakes[{'Biwa Ko': '琵琶湖'}.get(e['properties'].get('name')) or e['properties'].get('name') or f'{c[0]:.2f},{c[1]:.2f}'] = R(rdp([xy(*v[:2]) for v in q], 400))
    save('coast.json', dict(islands=coast, lakes=lakes))
    P = lambda lon, lat: [round(v) for v in xy(lon, lat)]
    save('places.json', PLACES(P)); print('  湖：', list(lakes)); print('  岛：', [(c['name'], c['km2'], len(c['ring'])) for c in coast])
    print('  投影长度比：', {la: round(scale(la), 5) for la in (31.5, 33, 35, 37.5, 40, 42)}); json.dump(km, open(os.path.join(raw, 'km.json'), 'w'), ensure_ascii=False)


def isle(c, a):
    if a > 200000: return '本州'
    if a > 70000: return '北海道'
    if a > 30000: return '九州'
    if a > 15000: return '四国'
    for n, lo, la in (('佐渡岛', 138.4, 38.05), ('淡路岛', 134.85, 34.35), ('对马', 129.35, 34.45), ('对马南岛', 129.27, 34.2), ('天草下岛', 130.05, 32.4), ('天草上岛', 130.4, 32.45), ('屋久岛', 130.5, 30.35), ('种子岛', 130.98, 30.6), ('福江岛', 128.75, 32.7), ('隐岐岛后', 133.27, 36.25), ('壹岐', 129.7, 33.78), ('平户岛', 129.45, 33.28), ('小豆岛', 134.25, 34.5), ('屋代岛', 132.25, 33.9), ('中通岛', 129.08, 32.98), ('下甑岛', 129.74, 31.71), ('八丈岛', 139.81, 33.10), ('奥尻岛', 139.45, 42.15), ('利尻岛', 141.23, 45.18), ('礼文岛', 141.03, 45.37), ('伊豆大岛', 139.4, 34.73)):
        if math.dist(c, (lo, la)) < .2: return n
    return f'{c[0]:.2f},{c[1]:.2f}'


def PLACES(P):
    return {
        '富士山': dict(at=P(138.7274, 35.3607), 说明='剑峰，3776 m；在三岛—新富士一段北侧'),
        '琵琶湖': dict(at=P(136.08, 35.25), 说明='形状见 coast.json 的 lakes；米原在东岸，湖西线（雷鸟）走西岸'),
        '濑户内海': dict(at=P(133.4, 34.2), 说明='山阳新干线南侧；水名放这里'),
        '津轻海峡': dict(at=P(140.6, 41.4), 说明='水名'), '日本海': dict(at=P(136.3, 38.4), 说明='水名'), '太平洋': dict(at=P(139.2, 33.9), 说明='水名'),
        '青函隧道': dict(line=[P(140.4582, 41.1777), P(140.3117, 41.5833)], 说明='奥津轻今别—木古内之间，全长约 53.9 km；两端为 OSM 隧道段的端点'),
        '新关门隧道': dict(line=[P(130.9482, 34.0033), P(130.8984, 33.8829)], 说明='新下关—小仓之间，约 18.7 km；两端为 OSM 隧道段的端点'),
        '樱岛': dict(at=P(130.658, 31.5806), 说明='鹿儿岛中央以东'), '阿苏山': dict(at=P(131.0947, 32.8827), 说明='熊本以东'), '岩手山': dict(at=P(141.0021, 39.8502), 说明='盛冈西北'), '浅间山': dict(at=P(138.523, 36.4066), 说明='轻井泽以北'),
    }


def save(f, d):
    p = os.path.join(OUT, f); json.dump(d, open(p, 'w'), ensure_ascii=False, separators=(',', ':')); print('→', os.path.normpath(p), os.path.getsize(p) // 1024, 'KB')


if __name__ == '__main__':
    if len(sys.argv) < 2: sys.exit(__doc__)
    main(sys.argv[1])
