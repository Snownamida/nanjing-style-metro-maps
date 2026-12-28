"""核对京都图：站序、线与线的交叉、每段过哪条河，是否和真实位置一致。"""
import json, math, os, sys
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); REF = os.path.join(H, '..', '..', 'reference', 'kyoto')
from lib import checks; from kyoto import design as D
G = json.load(open(REF + '/osm_stops_xy.json')); S = json.load(open(H + '/../kyoto.json'))['stations']; pos = {}; ed = {}


# 图上合成一个符号的站，键名和数据里的站名不同
SAME = {('天神川', '太秦天神川'), ('四条烏丸', '烏丸'), ('大宮', '四条大宮'), ('嵯峨嵐山', 'トロッコ嵯峨')}

SHORT = {'KT': 9}      # 数据比图上长的线：图上只画前几站（近铁到市内最后一站向岛）


def bare(t):
    for w in ('ケーブル', '近鉄', '京阪', 'JR', 'KT', '嵐電', '阪急', 'K'): t = t.replace(w, '')
    return t[:2]


for l, s in D.SEQ.items():
    g = G[l][:SHORT.get(l)]; same = lambda q: sum(bare(a) == bare(b[0]) for a, b in zip(q, g))
    if len(s) != len(g): print('站数不同', l, len(s), len(g))
    if same(s) < same(s[::-1]): g = g[::-1]
    d = [(a, b[0]) for a, b in zip(s, g) if bare(a) != bare(b[0]) and (a, b[0]) not in SAME]
    if d: print('写法不同，请看是否同一站', l, d)
    for a, b in zip(s, g):
        if b[1] is None: print('没有坐标，不参与核对', l, a)
        else: pos.setdefault(a, []).append(b[1:3])
    for a, b in zip(s, s[1:]): ed.setdefault(frozenset((a, b)), []).append(l)
pos = {k: (sum(p[0] for p in v) / len(v), sum(p[1] for p in v) / len(v)) for k, v in pos.items()}

# 查过的误报
KNOWN = {'トロッコ保津峡': '小火车和 JR 按轨道实际交叉三次，都在峡谷里，图上有意不画；车站直连只算得出一次'}
ed = {e: l for e, l in ed.items() if all(k in pos for k in e)}; X = lambda k: (S[k]['x'], S[k]['y'])
P = lambda lon, lat: ((lon - 135.60) * math.cos(math.radians(35)) * 111320, (35.14 - lat) * 111320)
rv = {}
for w in json.load(open(REF + '/osm_rivers.json'))['elements']: rv.setdefault(w['tags']['name'], []).append([P(p['lon'], p['lat']) for p in w['geometry']])
ox, oy = X('烏丸御池')
rivers = [(nm, rv.get(nm, []), [[(x + ox, y + oy) for x, y in ln]]) for nm, ln in (('桂川', D.KATSURA), ('鴨川', D.KAMO), ('高野川', D.TAKANO), ('宇治川', D.UJI), ('瀬田川', D.SETA))]
checks.compare(ed, pos.get, X, rivers, checks.Report(KNOWN))
