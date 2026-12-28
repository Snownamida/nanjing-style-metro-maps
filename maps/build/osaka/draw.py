"""照 osaka/design.py 的坐标连线，写出 maps/osaka.json（由 run.py 调用）。"""
import json, math, os
HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); OUT = os.path.join(HERE, '..', 'osaka.json')
from lib import layout as U; from osaka import design as D
from osaka.names import NAMES
from lib.logos import LOGO as _L
G = json.load(open(os.path.join(HERE, '..', '..', 'reference', 'osaka', 'osm_stops_xy.json')))
ORDER = ['M', 'T', 'Y', 'C', 'S', 'K', 'N', 'I', 'P', 'Q', 'KH']
SEQ = {k: [NAMES[s[0]][0] for s in v] for k, v in G.items()}
EN = {v[0]: v[1] for v in NAMES.values()}; LN = {}
for l in ORDER:
    for k in SEQ[l]: LN.setdefault(k, []).append(l)
miss = [k for k in list(D.FIX) + list(D.PINS) + list(D.WRAP) if k not in LN]; assert not miss, miss
P = U.spread(ORDER, SEQ, D.FIX)
XY, W, Ht = U.frame(P, D.MARGIN); P = {k: XY(p) for k, p in P.items()}
off = U.offsets(D.PAIRS, SEQ); paths = {l: U.route(l, SEQ[l], P, off, lambda k: k in D.HUBS) for l in ORDER}
S = {}
for k, p in P.items():
    s = dict(name=D.WRAP.get(k, k), en=D.EN_WRAP.get(k, EN[k]))
    at = U.stops(k, [paths[l] for l in LN[k]]); x, y = P[k]
    if k in D.HUBS:
        s.update(kind='hub', r=D.HUB_R[k]); x, y = P[k][0] + D.NODE[k][0], P[k][1] + D.NODE[k][1]
    elif len(LN[k]) > 1 and k not in D.PLAIN:
        s['kind'] = 'interchange'; mid, cap = U.capsule(at)
        if mid: (x, y), _ = mid, s.update(cap)
        else: s['angle'] = D.ANGLES.get(k, 0)
    else:
        x, y = at[0]
        if k in D.PLAIN: s['kind'] = 'stop'
    s.update(x=round(x, 1), y=round(y, 1))
    ic = (['airport'] if k in D.AIR else []) + (['rail'] if k in D.RAIL else [])
    if ic: s['icons'] = ic
    if k in D.ICONS: s['iconAt'] = D.ICONS[k]
    if k in D.PINS: s['pin'] = D.PINS[k]
    if k in D.STATION_TAGS: s['tags'] = D.STATION_TAGS[k]
    S[k] = s


items = lambda pts: U.path_items(pts, S, lambda k: S[k].get('kind'))
C = dict(M='#e5171f', T='#522886', Y='#0078be', C='#019a66', S='#e44d93', K='#814721', N='#a9cc51', I='#ee7b1a', P='#00a0de', Q='#e5171f', KH='#019a66')
LG = dict(M='御堂筋线', T='谷町线', Y='四桥线', C='中央线', S='千日前线', K='堺筋线', N='长堀鹤见绿地线', I='今里筋线', P='南港港城线')
lines = []
for l in ORDER:
    L = dict(id=l, name={'Q': 'M', 'KH': 'C'}.get(l, l), color=C[l], path=items(paths[l]), textColor='#ffffff')
    if l in LG: L['legend'] = LG[l]
    else: L.update(style='suburban', hideInLegend=True)
    if l in D.Z: L['z'] = D.Z[l]
    if l in D.BADGES:
        L['badges'] = []
        for b in D.BADGES[l]:
            b = dict(b)
            if 'of' in b: k = b.pop('of'); b.update(x=round(S[k]['x'] + b.pop('cx') - 12.25, 1), y=round(S[k]['y'] + b.pop('cy') - 23, 1))
            L['badges'].append(b)
    lines.append(L)


def band(line, hw): return U.band([XY(q) for q in line], hw)


def poly(ps): return [[round(v, 1) for v in XY(p)] for p in ps]


terrain = []; sea = D.SEA or {}
if sea: terrain.append(dict(type='water', polygons=[poly(sea['sea'])], r=30))
terrain += [dict(type='area', points=poly(i), r=24, fill='#ffffff') for i in sea.get('islands', [])]
terrain += [dict(type='water', polygons=[band(ln, w / 2)], r=r) for ln, w, r in D.RIVERS]
def corner(v, u, w, r):
    """岸角倒圆：补一小块水，把尖角换成与两岸相切的圆弧。"""
    u, w = [(a / math.hypot(a, b), b / math.hypot(a, b)) for a, b in (u, w)]; half = math.acos(u[0] * w[0] + u[1] * w[1]) / 2
    t = r / math.tan(half); m = (u[0] + w[0], u[1] + w[1]); k = r / math.sin(half) / math.hypot(*m); c = (v[0] + m[0] * k, v[1] + m[1] * k)
    p, q = [(v[0] + d[0] * t, v[1] + d[1] * t) for d in (u, w)]; a0, a1 = [math.atan2(z[1] - c[1], z[0] - c[0]) for z in (p, q)]
    da = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
    b = [(v[0] - m[0] / math.hypot(*m), v[1] - m[1] / math.hypot(*m))]
    return b + [(c[0] + r * math.cos(a0 + da * i / 12), c[1] + r * math.sin(a0 + da * i / 12)) for i in range(13)]


terrain += [dict(type='water', polygons=[poly(corner(*c))], r=0) for c in D.CORNERS]
terrain += [dict(type='water', polygons=[poly(i)], r=30) for i in D.SWELL]
terrain += [dict(type='area', points=poly(i), r=8, fill='#ffffff') for i in sea.get('mid', [])]
for t, x, y, v, z, *sp in D.WATER_NAMES:
    terrain.append(U.water_name(t, XY((x, y)), z, sp[0] if sp else z * .6, v))
for t, ps, lx, ly, z in D.PARKS:
    lx, ly = XY((lx, ly)); terrain.append(dict(type='green', fill='#d3ecd8', r=14, points=poly(ps), label=dict(text=t, x=lx, y=ly, size=z, spacing=2, color='#5fae7c')))
fu = {}
if hasattr(D, 'TITLE'):
    tx, ty, ts = D.TITLE; tx, ty = XY((tx, ty))
    fu['title'] = dict(text='大阪地铁线路图', x=tx, y=ty, size=ts, spacing=ts * .107, sub='Osaka Metro System Map', subSize=ts * .5, subY=ty + ts * .76, subSpacing=2)
    fu['notes'] = [dict(x=tx, y=ty + ts * .76 + 46 + 28 * i, size=17, anchor='middle', text=t) for i, t in enumerate(D.NOTES)]
    x, y, w, c, sc = D.LEGEND; x, y = XY((x, y))
    LOGO = _L['大阪']
    fu['legend'] = dict(x=x, bottom=y, w=w, scale=sc, layout='row', cols=c, keyCols=D.KEYCOLS, hubLines=[C['C'], C['M'], C['Y']], logo=LOGO, brand='大阪地铁', brandSub='OSAKA METRO', title='线路图', titleSub='System Map',
                        linesTitle='线路号', keyTextDx=-3, keyTitle='图标', headH=117, titleSize=45, key=D.KEY)
    x, y = XY(D.COMPASS); fu['compass'] = dict(x=x, y=y, size=98)
fu.setdefault('notes', []); fu['notes'] += [dict(x=XY(p)[0], y=XY(p)[1], size=z, color=c, text=t, anchor=a) for t, p, z, c, a in D.TAGS]
tr = []
for t in D.WALKS:
    t = dict(t); t['via'] = poly(t['via'])
    if 'iconAt' in t: t['iconAt'] = poly([t['iconAt']])[0]
    tr.append(dict(dots=True, **t))
json.dump(dict(meta=dict(name='大阪地铁线路图', width=W, height=Ht), theme=U.THEME, terrain=terrain, lines=lines, transfers=tr, stations=S, furniture=fu), open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(S), '站', W, 'x', Ht, '线宽占比 %.2f%%' % (1540 / W))
