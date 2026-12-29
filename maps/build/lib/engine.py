"""通用画图引擎：读 reference/<图>/net.json（站序、位置、外文名）和 maps/build/<图>/design.py（手写的设计），写出 maps/<图>.json。

这里不做任何布局决定，只照设计算坐标。2026-12-29 之后开的新图都用它，不再各写一份 draw.py；
之前的十张图各有自己的 draw.py，已经定稿，不迁过来。设计文件里能写什么，见 template/design.py 的注释。
"""
import importlib, json, math, os, re, sys
from lib import layout as U
from lib.paths import MAPS, load, ref, save

DEFAULTS = dict(SECTION={}, ALIAS={}, GROUP={}, NAME={}, STYLE={}, WIDTH={}, LEGEND={}, LEGEND_ATTR={}, DARK=(), START={}, BENDS={}, PAIRS=[], SPLIT={}, HUBS=(), NOHUB=(), PLAIN=(), HUB_R={}, NODE={}, W={}, ANGLES={}, KIND={}, R={}, Z={}, MERGE={},
                TAGS={}, TAG_TOP=(), JOINTS=[], WALKS=[], CUT=[], ZH={}, WRAP={}, EN={}, EN_WRAP={}, EN_LIM={}, SX={}, SIDE={}, PINS={}, RAIL=(), AIR=(), ICONS={}, OUT={}, BADGES={}, WATER=[], RIVERS=[], LAKES=[], PARKS=[], ISLANDS=[],
                HILLS=[], WATER_NAMES=[], TEXTS=[], MARKS=[], MARGIN=(150, 150, 150, 150), THEME={}, SKIP_STRAIGHT=())


class Design:
    """设计模块，没写的项用默认值"""
    def __init__(self, city):
        self.m = importlib.import_module(city + '.design'); bad = [k for k in vars(self.m) if k.isupper() and len(k) > 3 and k in self.typos()]
        if bad: print('  设计里有不认识的项（写错名字了？）：', bad)

    def typos(self): return {k + 'S' for k in DEFAULTS} | {k[:-1] for k in DEFAULTS if k.endswith('S')} - set(DEFAULTS)
    def __getattr__(self, k):
        if hasattr(self.m, k): return getattr(self.m, k)
        if k in DEFAULTS: return DEFAULTS[k]
        raise AttributeError(k)


def sequences(D, net):
    """站序：环线换起笔站，插入纯折点。返回 {线: [站或 _折点]}"""
    seq = {}
    for l in D.ORDER:
        src, *ends = D.SECTION.get(l, (l,)); s = list(net['lines'][src])
        if ends: i, j = sorted(s.index(k) for k in ends); s = s[i:j + 1]
        if l in D.START: assert s[0] == s[-1], ('不是环线', l); s = s[:-1]; i = s.index(D.START[l]); s = s[i:] + s[:i] + [D.START[l]]
        seq[l] = s
    for name, l, a, b in [(n, l, a, b) for n, (ls, a, b) in D.BENDS.items() for l in ([ls] if isinstance(ls, str) else ls)]:      # 同一段里的几个折点按写的次序排
        s = seq[l]; ks = [i for i in range(len(s)) if s[i] == a] or sys.exit(f'BENDS {name}：{l} 上没有 {a}')
        done = False
        for i in ks:
            for step in (1, -1):
                j = i + step
                while 0 <= j < len(s) and s[j][0] == '_': j += step
                if 0 <= j < len(s) and s[j] == b: s.insert(j if step == 1 else j + 1, name); done = True; break
            if done: break
        assert done, (f'BENDS {name}：{a} 和 {b} 在 {l} 上不相邻')
    return seq


def fold(t, lim):
    """外文名太长时折成最匀的两行"""
    t = t.replace('’', "'")
    if '\n' in t or len(t) <= lim or ' ' not in t: return t
    w = t.split(' '); return min((max(len(a), len(b)), a + '\n' + b) for a, b in ((' '.join(w[:i]), ' '.join(w[i:])) for i in range(1, len(w))))[1]


def pin(s, code, single, hub, icon, **extra):
    """方位简写 → 站名位置。大写 U D L R 是上下左右，UR UL DR DL 是横竖交叉的四个象限；小写 ur dl dr ul 是斜线两侧；
    后面可以跟 x,y 再挪几个像素，例如 'UR4,-3'。"""
    n = s['name'].count('\n') + 1; m = s['en'].count('\n') + 1; h = 23 * n + 10 * m; c = code.rstrip('0123456789+-.,'); ex = code[len(c):]; ox = oy = 0
    if icon and c in ('R', 'UR', 'DR', 'ur', 'dr'): ox += 42      # 图标排在站名左边，字往右让
    if ex: a, b = (float(v) for v in ex.strip(',').split(',')); ox += a; oy += b
    g = 0 if single else 11 if hub else 13
    T = {'R': (15 + g, -h / 2 - 1, 'start'), 'L': (-15 - g, -h / 2 - 1, 'end'), 'U': (0, -h - (14 if single else 25 if hub else 16), 'middle'), 'D': (0, 13 if single else 24 if hub else 15, 'middle'),
         'UR': (13, -h - 15, 'start'), 'UL': (-13, -h - 15, 'end'), 'DR': (13, 13, 'start'), 'DL': (-13, 13, 'end'),
         'ur': (12, -h - 1, 'start'), 'dl': (-12, 2, 'end'), 'dr': (12, 2, 'start'), 'ul': (-12, -h + 1, 'end')}[c]
    if hub and c in ('UR', 'UL', 'DR', 'DL'): T = (T[0] + math.copysign(5, T[0]), T[1] + math.copysign(3, T[1]), T[2])
    return dict(dx=round(T[0] + ox, 1), dy=round(T[1] + oy, 1), anchor=T[2], wrap=False, **extra)


def build(city, out=None):
    D = Design(city); net = load(ref(city, 'net.json')); SEQ = sequences(D, net); ORDER = D.ORDER; al = lambda l: D.ALIAS.get(l, l)
    lines_at, LN = {}, {}
    for l in ORDER:
        for k in SEQ[l]:
            if l not in lines_at.setdefault(k, []): lines_at[k].append(l)
            g = D.GROUP.get(al(l), al(l))                             # 同色的实线和条纹算一条线：只在它们相接的站不是换乘站
            if g not in LN.setdefault(k, []): LN[k].append(g)
    second = {b: a for a, v in D.MERGE.items() for b in v}; whole = lambda k: [k] + list(D.MERGE.get(k, []))      # 几个站名不同的站合成一个换乘点
    for what in ('FIX', 'HUBS', 'NOHUB', 'PLAIN', 'HUB_R', 'NODE', 'W', 'ANGLES', 'KIND', 'R', 'SIDE', 'PINS', 'RAIL', 'AIR', 'ICONS', 'OUT', 'ZH', 'WRAP', 'EN', 'EN_WRAP', 'SX', 'MERGE', 'TAGS'):
        bad = [k for k in getattr(D, what) if k not in LN]
        if bad: print(f'  {what} 里写了、站序里没有的站：', ' '.join(bad))
    fix = {k: p for k, p in D.FIX.items() if k in LN}
    for a, v in D.MERGE.items(): fix.update({b: fix[a] for b in v if b not in fix})
    skip = lambda l, a, b: (l, a, b) in D.SKIP_STRAIGHT or (l, b, a) in D.SKIP_STRAIGHT
    P = U.spread(ORDER, SEQ, fix, skip=skip); XY, W, H = U.frame(P, D.MARGIN); P = {k: XY(p) for k, p in P.items()}
    off = U.offsets(D.PAIRS, SEQ); nl = {k: len({x for q in whole(k) for x in LN[q]}) for k in LN if k not in second}
    hub = {k for k in nl if (nl[k] > 2 or k in D.HUBS) and k not in D.NOHUB}; hub |= {b for b, a in second.items() if a in hub}
    paths = {}
    for l in ORDER:
        paths[l] = U.route(l, SEQ[l], P, off, lambda k: k in hub or (l, k) in D.SPLIT)
        for i, (k, a, b, t) in enumerate(paths[l]):
            if (l, k) in D.SPLIT: paths[l][i] = (k, *((P[k][0] + q[0], P[k][1] + q[1]) for q in D.SPLIT[(l, k)]), t)
    S = {}
    for k, (x, y) in P.items():
        if k[0] == '_': continue
        zh = D.ZH.get(k, net.get('zh', {}).get(k, k)); en = D.EN.get(k, net['en'].get(k, k)); s = dict(name=D.WRAP.get(k, zh), en=D.EN_WRAP.get(k) or fold(en, D.EN_LIM.get(k, 19)))
        at = [q for j in whole(k) for q in U.stops(j, [paths[l] for l in lines_at[j]])]; n = nl.get(k, 1); nx, ny = D.NODE.get(k, (0, 0))
        if k in second: s['kind'] = 'none'
        elif k in D.PLAIN: s['kind'] = 'stop'; x, y = at[0]
        elif k in hub: s.update(kind='hub', r=D.HUB_R.get(k, 20.5))
        elif n > 1:
            s['kind'] = 'interchange'; mid, cap = U.capsule(at)
            if mid: (x, y), _ = mid, s.update(cap)
            if k in D.ANGLES: s['angle'] = D.ANGLES[k]
            if k in D.W: s['w'] = D.W[k]
        else:
            x, y = at[0]
            if len(lines_at[k]) > 1: s['kind'] = 'stop'           # 主线和支线的分岔站不是换乘站
        if k in D.KIND: s['kind'] = D.KIND[k]
        s.update(x=round(x + nx, 1), y=round(y + ny, 1)); ic = ['airport'] * (k in D.AIR) + ['rail'] * (k in D.RAIL) + ['walk'] * (k in D.OUT)
        if ic: s['icons'] = ic
        q = D.ICONS.get(k) or D.OUT.get(k)
        if q: s['iconAt'] = dict(dx=q[0], dy=q[1])
        tags = D.TAGS.get(k) or (LN[k] if k in second or k in D.MERGE else None)
        if tags: s['tags'] = list(tags)
        if k in D.TAG_TOP: s['tagTop'] = True
        S[k] = s
    ups = {}
    for l in ORDER:                                                # 站名：写了 PINS 照抄，写了 SIDE 按方位算，都没写就横线上下交错、竖线放右边
        up = False
        for i, k in enumerate(SEQ[l]):
            if k[0] == '_' or 'pin' in S[k]: continue
            if k in D.PINS: S[k]['pin'] = D.PINS[k]; continue
            single = S[k].get('kind', 'stop') in ('stop', 'terminal'); c = D.SIDE.get(k)
            if c is None:
                a, b = (SEQ[l][i - 1], k) if i else (k, SEQ[l][i + 1]); u = U.unit(P[a], P[b])
                c = 'UR' if not single else 'h' if abs(u[1]) < .1 else 'R' if abs(u[0]) < .1 else 'ur' if u[0] * u[1] > 0 else 'dr'
                if c == 'h': c = 'U' if up else 'D'; up = not up
            elif single and c[0] in 'UD': up = not c.startswith('U')
            icon = bool(S[k].get('icons')) and 'iconAt' not in S[k]; S[k]['pin'] = pin(S[k], c, single, k in hub, icon, **({'sx': D.SX[k]} if k in D.SX else {}))
    lines = []
    for l in ORDER:
        a = al(l); nm = D.NAME.get(a, a); col = D.COLOR[a]
        L = dict(id=l, name=nm, color=col, path=U.path_items(paths[l], S, lambda k: S[k]['kind'] != 'stop' if 'kind' in S[k] else False, lambda k: D.R.get(k, 30)), textColor='#231815' if a in D.DARK else '#ffffff', badges=[])
        if a in D.STYLE: L['style'] = D.STYLE[a]
        if a in D.WIDTH: L['width'] = D.WIDTH[a]
        if a in D.LEGEND: L['legend'] = D.LEGEND[a]
        L.update(D.LEGEND_ATTR.get(a, {}))
        if l != a: L['hideInLegend'] = True
        if l in D.Z or a in D.Z: L['z'] = D.Z.get(l, D.Z.get(a))
        for b in D.BADGES.get(l, []):                              # ('站', dx, dy) 相对站心；(x, y) 压在线上，带白边；末尾可加一个 dict 覆盖其他项
            ex = b[-1] if isinstance(b[-1], dict) else {}; b = b[:-1] if ex else b; wide = not re.fullmatch('[A-Z0-9]{1,3}', nm)
            q, d = ((S[b[0]]['x'] + b[1], S[b[0]]['y'] + b[2]), {}) if isinstance(b[0], str) else (XY(b), dict(halo=True))
            L['badges'].append(dict(x=round(q[0], 1), y=round(q[1], 1), center=True, **d, **({'h': 34} if wide else {}), **ex))
        lines.append(L)
    arrows = []
    for l, k, (ux, uy) in D.CUT:                                   # 画到图边为止、线路还往外走：从端点站再伸出一截，画箭头
        n = math.hypot(ux, uy); ux, uy = ux / n, uy / n; L = next(L for L in lines if L['id'] == l); last = paths[l][-1][0] == k; q = paths[l][-1][2] if last else paths[l][0][1]
        q = [round(q[0] + ux * 34, 1), round(q[1] + uy * 34, 1)]; L['path'].insert(len(L['path']) if last else 0, q); arrows.append(dict(x=q[0], y=q[1], dx=round(ux, 4), dy=round(uy, 4), w=L.get('width', 15.4), color=L['color']))
        if len(LN[k]) == 1: S[k]['kind'] = 'stop'
    pts = lambda ps: [[round(v, 1) for v in XY(p)] for p in ps]; box = [0, 0, 0, 0]
    text = lambda t, x, y, z, sp, **k: dict(text=t, x=round(XY((x, y))[0], 1), y=round(XY((x, y))[1], 1), size=z, spacing=sp, **k)
    ter = [dict(type='green', fill='#d3ecd8', r=r, points=pts(ps)) for _, ps, r, *_ in D.PARKS] + [dict(type='hill', rect=[*(round(v, 1) for v in XY((x, y))), w, h], **k) for x, y, w, h, k in D.HILLS]
    ter += [dict(type='water', polygons=[pts(ps)], r=r) for ps, r in D.WATER] + [dict(type='water', polygons=[U.band([XY(q) for q in ln], w / 2)], r=r) for _, w, r, ln in D.RIVERS]
    ter += [dict(type='area', points=pts(ps), r=r, fill='#ffffff') for ps, r in D.ISLANDS] + [dict(type='lake', fill='#d3e7f7', points=pts(ps), r=r, patternOpacity=.55) for ps, r in D.LAKES]
    ter += [dict(type='green', rect=box, label=text(t, x, y, z, z * .25, color='#5fae7c', knockout=False)) for t, _, _, x, y, z in D.PARKS if t]
    for t, x, y, z, *v in D.WATER_NAMES: ter.append(dict(type='water', rect=box, label=text(t, x, y, z, z * (.9 if z >= 30 else .4), knockout=False, **({} if z >= 30 else {'color': U.WATER_TEXT}), **({'vertical': True} if v and v[0] else {}))))
    tr = [dict({'from': a, 'to': b, 'via': pts(v), **({'joint': True} if j else {'dots': True})}, **{q: pts([p])[0] if q in ('a', 'b') else p for q, p in (ex[0] if ex else {}).items()}) for j, T in ((1, D.JOINTS), (0, D.WALKS)) for a, b, v, *ex in T]
    fu = D.furniture(XY, W, H); fu.setdefault('notes', []); fu['notes'] += [dict(x=XY((x, y))[0], y=XY((x, y))[1], size=z, text=t, **({'color': c} if c else {}), anchor=a) for t, x, y, z, c, a in D.TEXTS]
    theme = dict(U.THEME)
    for k, v in D.THEME.items(): theme[k] = dict(theme.get(k, {}), **v) if isinstance(v, dict) else v
    M = dict(meta=dict(name=D.TITLE, width=W, height=H), theme=theme, terrain=ter, lines=lines, transfers=tr, arrows=arrows, stations=S, furniture=fu, **({'mapIcons': [dict(kind=q, x=round(S[k]['x'] + x, 1), y=round(S[k]['y'] + y, 1)) for q, k, x, y in D.MARKS]} if D.MARKS else {}))
    save(out or os.path.join(MAPS, city.replace('_', '-') + '.json'), M)
    print(len([k for k in S if k not in second]), '站，换乘', sum(v > 1 for v in nl.values()), W, 'x', H, '线宽占比 %.2f%%' % (1540 / W)); return M


# ── 图廓：标题左对齐，图例横排 ──
def title(text, sub, x, y, size, notes, note_size=17):
    """标题、外文副标题、说明文字左对齐排成一组。(x, y) 是标题左边和基线（画幅坐标）"""
    sp = round(size * .085, 1); w = len(text) * size + (len(text) - 1) * sp; ss = round(size * .5)
    return dict(title=dict(text=text, x=round(x + w / 2 + sp / 2, 1), y=y, size=size, spacing=sp, sub=sub, subSize=ss, subAnchor='start', subX=x + 2, subY=round(y + size * .8, 1), subSpacing=2),
                notes=[dict(x=x + 2, y=round(y + size * .8 + ss * .55 + note_size * 1.25 + note_size * 1.6 * i, 1), size=note_size, text=t) for i, t in enumerate(notes)])


def legend(logo, brand, brand_sub, x, bottom, w, cols, key, scale=.8, key_cols=4, **k):
    """横排图例，(x, bottom) 是左边和底边"""
    return dict(x=x, bottom=bottom, w=w, scale=scale, layout='row', cols=cols, keyCols=key_cols, logo=logo, brand=brand, brandSub=brand_sub, title='线路图', titleSub='System Map', linesTitle='线路号', keyTitle='图标', headH=117, titleSize=45, key=key, **k)
