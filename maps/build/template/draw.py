"""照 @CITY@_design.py 的坐标连线，写出 maps/@CITY@.json（由 @CITY@.py 调用）。几何都在 layout.py，这里只留这座城市特有的部分。"""
import json, os
HERE = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(HERE, '..', '@CITY@.json')
import layout as U, @CITY@_design as D
from @CITY@_names import NAMES
SEQ = {l: [s[0] for s in v] for l, v in json.load(open(os.path.join(HERE, '..', '..', 'reference', '@CITY@', 'osm_stops_xy.json'))).items()}
for l, s in SEQ.items():
    if len(s) > 2 and s[0] == s[-1] and s[0] not in D.FIX: print('  环线的接缝要是定点：', l, s[0])
LN = {}
for l in D.ORDER:
    for k in SEQ[l]:
        if l not in LN.setdefault(k, []): LN[k].append(l)
miss = [k for k in list(D.FIX) + list(D.PINS) + D.HUBS if k not in LN]; assert not miss, ('设计里写了、站序里没有的站', miss)
P = U.spread(D.ORDER, SEQ, D.FIX)
XY, W, H = U.frame(P, D.MARGIN); P = {k: XY(p) for k, p in P.items()}
off = U.offsets(D.PAIRS, SEQ); paths = {l: U.route(l, SEQ[l], P, off, lambda k: k in D.HUBS) for l in D.ORDER}
S = {}
for k, (x, y) in P.items():
    zh, en = NAMES.get(k, (k, k)); s = dict(name=D.WRAP.get(k, zh), en=D.EN_WRAP.get(k, en)); at = U.stops(k, [paths[l] for l in LN[k]]); nx, ny = D.NODE.get(k, (0, 0))
    if k in D.HUBS: s.update(kind='hub', r=D.HUB_R.get(k, 20.5))
    elif len(LN[k]) > 1:
        s['kind'] = 'interchange'; mid, cap = U.capsule(at)
        if mid: (x, y), _ = mid, s.update(cap)
        if k in D.ANGLES: s['angle'] = D.ANGLES[k]
    else: x, y = at[0]
    s.update(x=round(x + nx, 1), y=round(y + ny, 1)); ic = ['airport'] * (k in D.AIR) + ['rail'] * (k in D.RAIL)
    if ic: s['icons'] = ic
    if k in D.ICONS: s['iconAt'] = D.ICONS[k]
    if k in D.PINS: s['pin'] = D.PINS[k]                                        # assign-labels 照 pin 生成 label
    S[k] = s
lines = []
for l in D.ORDER:
    L = dict(id=l, name=l, color=D.COLOR[l], path=U.path_items(paths[l], S, lambda k: len(LN[k]) > 1), textColor='#ffffff')
    if l in D.LEGEND: L['legend'] = D.LEGEND[l]
    if l in D.SUBURBAN: L['style'] = 'suburban'
    if l in D.Z: L['z'] = D.Z[l]
    if l in D.BADGES: L['badges'] = D.BADGES[l]
    lines.append(L)
pts = lambda ps: [[round(v, 1) for v in XY(p)] for p in ps]
terrain = [dict(type='water', polygons=[U.band([XY(q) for q in ln], w / 2)], r=r) for ln, w, r in D.RIVERS]
terrain += [U.water_name(t, XY((x, y)), z, z * .6, v) for t, x, y, v, z in D.WATER_NAMES]
for t, ps, x, y, z in D.PARKS: x, y = XY((x, y)); terrain.append(dict(type='green', r=14, points=pts(ps), label=dict(text=t, x=x, y=y, size=z, spacing=2)))
json.dump(dict(meta=dict(name='@NAME@', width=W, height=H), theme=U.THEME, terrain=terrain, lines=lines, stations=S, furniture=D.furniture(W, H)), open(OUT, 'w'), ensure_ascii=False, indent=1)
print(len(S), '站', W, 'x', H, '线宽占比 %.2f%%' % (1540 / W))
