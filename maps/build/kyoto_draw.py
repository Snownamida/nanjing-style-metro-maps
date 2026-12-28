"""照 kyoto_design.py 的坐标连线，写出 maps/kyoto.json（由 kyoto.py 调用）。"""
import json, math, os, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)) + '/'
import layout as U, kyoto_design as D
from kyoto_names import N
SEQ = D.SEQ; ORDER = list(SEQ); LN = {}
for l in ORDER:
    for k in SEQ[l]: LN.setdefault(k, []).append(l)
assert not [k for k in D.FIX if k not in LN], [k for k in D.FIX if k not in LN]
assert not [k for k in LN if k not in N], [k for k in LN if k not in N]
P = U.spread(ORDER, SEQ, D.FIX)
XY, W, Ht = U.frame(P, D.MARGIN); P = {k: XY(p) for k, p in P.items()}
off = U.offsets(D.PAIRS, SEQ); paths = {l: U.route(l, SEQ[l], P, off, lambda k: k in D.HUBS) for l in ORDER}
ST = {}
for k, p in P.items():
    nm, en = N[k]; s = dict(name=D.WRAP.get(k, nm), en=D.EN_WRAP.get(k, en)); at = U.stops(k, [paths[l] for l in LN[k]])
    x, y = P[k]; nd = getattr(D, 'NODE', {})
    if len(LN[k]) > 1:
        if k in D.HUBS:
            s.update(kind='hub', r=D.HUBS[k])
            if k in nd: x, y = x + nd[k][0], y + nd[k][1]
        else:
            s['kind'] = 'interchange'; mid, cap = U.capsule(at)
            if k in nd:
                x, y = x + nd[k][0], y + nd[k][1]; s['angle'] = nd[k][3]
                if nd[k][2]: s['w'] = nd[k][2]
            elif mid: (x, y), _ = mid, s.update(cap)
            elif k in D.ANGLES: s['angle'] = D.ANGLES[k]
    else: x, y = at[0]
    s.update(x=round(x, 1), y=round(y, 1))
    if k in D.RAIL: s['icons'] = ['rail']; s['iconAt'] = dict(zip(('dx', 'dy'), D.RAIL[k]))
    if k in D.PINS: s['pin'] = D.PINS[k]
    ST[k] = s
items = lambda l: U.path_items(paths[l], ST, lambda k: len(LN[k]) > 1)
def bw(t, h): return sum(1 if unicodedata.east_asian_width(c) in 'WF' else {'J': .36, 'R': .68}.get(c, .42) for c in t) * h * .64 + h * (.5 if t[:2] == 'JR' else .28)      # 跟渲染器的算法一致
lines = []
for l in ORDER:
    L = dict(id=l, name=l if l in ('K', 'T') else D.BN[l], color=D.C[l], path=items(l), textColor='#ffffff')
    if l not in ('K', 'T'): L['style'] = 'suburban'; L['legendText'] = D.LT.get(l, D.BN[l])
    if l[0] == 'C': L.update(width=11, style='urban')
    if l == 'T': L['z'] = 5
    if l in ('K', 'T'): L['legend'] = {'K': '地铁乌丸线', 'T': '地铁东西线'}[l]
    if l in D.BREAK: L['legendBreak'] = True
    if l in D.HIDE: L['hideInLegend'] = True
    if l in getattr(D, 'BADGES', {}):
        L['badges'] = []
        for b in D.BADGES[l]:
            k, cx, cy = b[:3]; h = b[3] if len(b) > 3 else (46 if l in ('K', 'T') else 30); w = 24.5 if l in ('K', 'T') else bw(L['name'], h)
            L['badges'].append(dict(x=round(ST[k]['x'] + cx - w / 2, 1), y=round(ST[k]['y'] + cy - h / 2, 1), h=h))
    elif l not in ('K', 'T'): L['badges'] = [dict(at='start', h=30), dict(at='end', h=30)]
    lines.append(L)
band = lambda line, hw: U.band([XY(q) for q in line], hw)
terrain = [dict(type='water', polygons=[band(r, w)], r=26) for r, w in ((D.TAKANO, 12), (D.KAMO, 16), (D.UJI, 20), (D.KATSURA, 20), (D.SETA, 20))] + [dict(type='water', polygons=[[list(XY(p)) for p in D.LAKE]], r=50)]
for t, x, y, v, z in getattr(D, 'WATER_NAMES', []):
    terrain.append(U.water_name(t, XY((x, y)), z, z * .6, v))
arrows = []
for l, k, (ux, uy) in D.CUT:      # 断头：线从端点站再往外伸 26 像素，尖端朝外；端点站画成普通站
    n = math.hypot(ux, uy); ux, uy = ux / n, uy / n; L = next(L for L in lines if L['id'] == l); e = -1 if paths[l][-1][0] == k else 0
    q = paths[l][e][2] if e else paths[l][e][1]; q = [round(q[0] + ux * D.TAIL, 1), round(q[1] + uy * D.TAIL, 1)]; L['path'].insert(len(L['path']) if e else 0, q)
    arrows.append(dict(x=q[0], y=q[1], dx=round(ux, 4), dy=round(uy, 4), w=15.4, color=L['color'])); ST[k]['kind'] = 'stop'
fu = D.furniture(W, Ht, XY) if hasattr(D, 'furniture') else {}
tr = [dict(type='walk', **{'from': a, 'to': b}, via=[], icon=False, under=True) for a, b in D.LINKS]
json.dump(dict(meta=dict(name='京都轨道交通线路图', width=W, height=Ht), theme=U.THEME, terrain=terrain, lines=lines, transfers=tr, arrows=arrows, stations=ST, furniture=fu), open(HERE + '../kyoto.json', 'w'), ensure_ascii=False, indent=1)
print(len(ST), '站', W, 'x', Ht, '线宽占比 %.2f%%' % (1540 / W))
