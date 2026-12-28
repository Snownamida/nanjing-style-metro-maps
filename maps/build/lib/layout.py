"""手工设计的城市图共用的连线工具：定点之间等分车站、并排让位、拐点求交、换乘胶囊、河道。

这里不做任何布局决定。走线、并排谁在哪一侧、站名位置都写在各城市的 *_design.py，这里只照着算坐标。
所有长度都是像素；让位 (dx, dy) 是一条线离开公共轴线的距离。
"""
import json, math, os


THEME = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'theme.json')))      # 除南京外各城市共用的主题，只写和默认主题不同的项

def spread(order, seq, fix, skip=lambda l, a, b: False):
    """定了坐标的站之间，其余车站等分。返回 {站: (x, y)}；两个定点不成横、竖、45° 时打印出来。skip(线, 甲, 乙) 为真的区间不管。"""
    pos = {}
    for l in order:
        s = seq[l]; last = None
        assert s[0] in fix and s[-1] in fix, ('线路两端要定坐标', l, s[0], s[-1])
        for i, k in enumerate(s):
            if k not in fix: continue
            pos[k] = fix[k]
            if last is not None and not skip(l, s[last], k):
                a, b = pos[s[last]], pos[k]; dx, dy = b[0] - a[0], b[1] - a[1]
                if min(abs(dx), abs(dy), abs(abs(dx) - abs(dy))) > .3: print('  不是横竖斜', l, s[last], '→', k, round(dx, 1), round(dy, 1))
                for j in range(last + 1, i):
                    q = (a[0] + dx * (j - last) / (i - last), a[1] + dy * (j - last) / (i - last))
                    if s[j] in pos and math.dist(pos[s[j]], q) > 1: print('  两线对不上', l, s[j], pos[s[j]], q)
                    pos[s[j]] = q
            last = i
    return pos


def frame(pos, margin, top=None):
    """按四边留白定画幅。返回 (XY 换算函数, 宽, 高)；top 是图廓元素要求的最高处（可省）。"""
    left, up, right, bottom = margin
    x0 = min(p[0] for p in pos.values()) - left; y0 = min(p[1] for p in pos.values()) - up
    if top is not None: y0 = min(y0, top)
    return (lambda p: (p[0] - x0, p[1] - y0)), int(max(p[0] for p in pos.values()) - x0 + right), int(max(p[1] for p in pos.values()) - y0 + bottom)


def offsets(pairs, seq):
    """[((甲, 乙), {线: 让位})] → {(线, {相邻两站}): 让位}。某条线只经过其中一站时，让位一直用到线路末端。"""
    off = {}
    for (a, b), sides in pairs:
        for l, o in sides.items():
            s = seq[l]
            if a not in s and b not in s: continue
            i = s.index(a) if a in s else len(s) - 1; j = s.index(b) if b in s else len(s) - 1
            for t in range(min(i, j), max(i, j)): off[(l, frozenset(s[t:t + 2]))] = o
    return off


def unit(a, b):
    """a → b 的方向，取八个方向里最近的一个"""
    t = round(math.atan2(b[1] - a[1], b[0] - a[0]) / (math.pi / 4)) * math.pi / 4
    return math.cos(t), math.sin(t)


def meet(p, d1, q, d2):
    """过 p 沿 d1 的直线和过 q 沿 d2 的直线的交点"""
    den = d1[0] * d2[1] - d1[1] * d2[0]; t = ((q[0] - p[0]) * d2[1] - (q[1] - p[1]) * d2[0]) / den
    return p[0] + t * d1[0], p[1] + t * d1[1]


def route(l, s, pos, off, hidden):
    """一条线依次经过的停靠点 [(站, 进站点, 出站点, 是否拐弯)]。hidden(站) 为真的站盖得住线，线在里面怎么拐都行，不求交。"""
    pts = []
    for i, k in enumerate(s):
        a = off.get((l, frozenset((k, s[i - 1]))), (0, 0)) if i else None
        b = off.get((l, frozenset((k, s[i + 1]))), (0, 0)) if i + 1 < len(s) else None
        x, y = pos[k]; into = (x + a[0], y + a[1]) if a else None; out = (x + b[0], y + b[1]) if b else None; turn = False
        if a and b:
            u, v = unit(pos[s[i - 1]], pos[k]), unit(pos[k], pos[s[i + 1]]); turn = math.dist(u, v) > .02
            if turn and not hidden(k): into = out = meet(into, u, out, v)
        pts.append((k, into or out, out or into, turn))
    return pts


def stops(k, routes):
    """经过 k 站的各条线的全部停靠点；routes 是 route() 结果的列表"""
    return [q for r in routes for kk, a, b, _ in r if kk == k for q in (a, b)]


def capsule(at):
    """换乘胶囊横跨离得最远的两个停靠点。返回 (中心, {w, angle})；几条线汇在一点时返回 (None, {})。"""
    a, b = max(((a, b) for a in at for b in at), key=lambda z: math.dist(*z)); span = math.dist(a, b)
    if span <= 3: return None, {}
    return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2), dict(w=round(26.4 + span, 1), angle=round(math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))) % 180)


def path_items(pts, stations, sharp, r=26):
    """停靠点 → 数据文件里的 path。sharp(站) 为真的拐点不倒圆角（藏在换乘符号里）；
    r 是圆角半径，可以写成 r(站)；站名以 _ 开头的是纯折点。"""
    out = []; rad = r if callable(r) else lambda k: r
    for k, a, b, turn in pts:
        if k[0] == '_': out.append([round(a[0], 1), round(a[1], 1), rad(k)]); continue
        if math.dist(a, b) > .1: out.append([round(a[0], 1), round(a[1], 1), 0])
        it = dict(s=k); dx, dy = round(b[0] - stations[k]['x'], 1), round(b[1] - stations[k]['y'], 1)
        if abs(dx) > .06 or abs(dy) > .06: it.update(dx=dx, dy=dy)
        if turn: it['r'] = 0 if sharp(k) else rad(k)
        out.append(it if len(it) > 1 else k)
    return out


def band(line, half):
    """中线 + 半宽 → 等宽的河道多边形"""
    A, B = [], []
    for i, c in enumerate(line):
        q = line[max(i - 1, 0):i + 2]; us = [((b[0] - a[0]) / math.dist(a, b), (b[1] - a[1]) / math.dist(a, b)) for a, b in zip(q, q[1:])]
        n = [(-u[1], u[0]) for u in us]; b = (sum(v[0] for v in n), sum(v[1] for v in n)); L = math.hypot(*b); b = (b[0] / L, b[1] / L)
        m = half / (b[0] * n[0][0] + b[1] * n[0][1])
        A.append([round(c[0] + b[0] * m, 1), round(c[1] + b[1] * m, 1)]); B.append([round(c[0] - b[0] * m, 1), round(c[1] - b[1] * m, 1)])
    return A + B[::-1]


WATER_TEXT = '#4f8dc0'      # 小号水名压在浅蓝水面上，白字看不清；30 px 以上照南京用白字
def water_name(text, xy, size, spacing, vertical=False):
    """只写地名、不画水面的一块地形"""
    return dict(type='water', rect=[0, 0, 0, 0], label=dict(text=text, x=xy[0], y=xy[1], size=size, spacing=spacing, **({} if size >= 30 else {'color': WATER_TEXT}), **({'vertical': True} if vertical else {})))
