"""从 pdftocairo 导出的 SVG 里按颜色取出路径（折线化），供矢量官方图描摹用。"""
import re, math
import xml.etree.ElementTree as ET

NUM = re.compile(r'[-+]?(?:\d*\.\d+|\d+\.?)(?:[eE][-+]?\d+)?')

def parse_color(c):
    if not c or c == 'none': return None
    m = re.match(r'rgb\(([\d.]+)%,\s*([\d.]+)%,\s*([\d.]+)%\)', c)
    if m: return tuple(round(float(v) * 2.55) for v in m.groups())
    if c.startswith('#') and len(c) == 7: return tuple(int(c[i:i + 2], 16) for i in (1, 3, 5))
    return None

def parse_matrix(t):
    if not t: return (1, 0, 0, 1, 0, 0)
    m = re.match(r'matrix\(([^)]+)\)', t)
    if m:
        return tuple(float(v) for v in NUM.findall(m.group(1)))
    m = re.match(r'translate\(([^)]+)\)', t)
    if m:
        v = [float(x) for x in NUM.findall(m.group(1))] + [0]
        return (1, 0, 0, 1, v[0], v[1])
    return (1, 0, 0, 1, 0, 0)

def mul(a, b):  # a ∘ b
    return (a[0]*b[0]+a[2]*b[1], a[1]*b[0]+a[3]*b[1], a[0]*b[2]+a[2]*b[3], a[1]*b[2]+a[3]*b[3], a[0]*b[4]+a[2]*b[5]+a[4], a[1]*b[4]+a[3]*b[5]+a[5])

def ap(m, p): return (m[0]*p[0]+m[2]*p[1]+m[4], m[1]*p[0]+m[3]*p[1]+m[5])

def flatten(d, m, step=12):
    """返回若干子路径，每条是 [(x,y),...]"""
    toks = re.findall(r'[MLCZHVmlczhv]|' + NUM.pattern, d)
    subs, cur, i, cmd, pos, start = [], [], 0, None, (0, 0), (0, 0)
    def num():
        nonlocal i
        v = float(toks[i]); i += 1; return v
    while i < len(toks):
        if toks[i].isalpha(): cmd = toks[i]; i += 1
        if cmd in 'Mm':
            x, y = num(), num()
            if cmd == 'm': x += pos[0]; y += pos[1]
            if cur: subs.append(cur)
            pos = start = (x, y); cur = [ap(m, pos)]; cmd = 'L' if cmd == 'M' else 'l'
        elif cmd in 'Ll':
            x, y = num(), num()
            if cmd == 'l': x += pos[0]; y += pos[1]
            pos = (x, y); cur.append(ap(m, pos))
        elif cmd in 'Hh':
            x = num(); x = x + pos[0] if cmd == 'h' else x
            pos = (x, pos[1]); cur.append(ap(m, pos))
        elif cmd in 'Vv':
            y = num(); y = y + pos[1] if cmd == 'v' else y
            pos = (pos[0], y); cur.append(ap(m, pos))
        elif cmd in 'Cc':
            c = [num() for _ in range(6)]
            if cmd == 'c': c = [c[k] + pos[k % 2] for k in range(6)]
            p0, p1, p2, p3 = pos, (c[0], c[1]), (c[2], c[3]), (c[4], c[5])
            for k in range(1, step + 1):
                t = k / step; u = 1 - t
                cur.append(ap(m, (u**3*p0[0]+3*u*u*t*p1[0]+3*u*t*t*p2[0]+t**3*p3[0], u**3*p0[1]+3*u*u*t*p1[1]+3*u*t*t*p2[1]+t**3*p3[1])))
            pos = p3
        elif cmd in 'Zz':
            if cur: cur.append(cur[0]); subs.append(cur); cur = []
            pos = start
        else:
            i += 1
    if cur: subs.append(cur)
    return subs

def load(path):
    """→ list of dict(stroke, fill, width, subs)"""
    root = ET.parse(path).getroot()
    out = []
    def walk(el, m, inh):
        tag = el.tag.split('}')[-1]
        if tag in ('defs', 'clipPath', 'mask', 'symbol'): return
        m2 = mul(m, parse_matrix(el.get('transform')))
        st = dict(inh)
        for k in ('stroke', 'fill', 'stroke-width', 'fill-opacity', 'stroke-dasharray'):
            if el.get(k) is not None: st[k] = el.get(k)
        if tag == 'path' and el.get('d'):
            sc = math.sqrt(abs(m2[0]*m2[3]-m2[1]*m2[2]))
            out.append(dict(stroke=parse_color(st.get('stroke')), fill=parse_color(st.get('fill')), width=float(st.get('stroke-width', 1)) * sc,
                            dash=st.get('stroke-dasharray'), subs=flatten(el.get('d'), m2)))
        for ch in el: walk(ch, m2, st)
    walk(root, (1, 0, 0, 1, 0, 0), {})
    return out

def length(sub): return sum(math.hypot(b[0]-a[0], b[1]-a[1]) for a, b in zip(sub[:-1], sub[1:]))
def area(sub): return abs(sum(a[0]*b[1]-b[0]*a[1] for a, b in zip(sub[:-1], sub[1:]))) / 2
