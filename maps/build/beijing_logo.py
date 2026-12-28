"""北京图图例里的标志：自己画的，不是官方标志。
外形取法南京地铁标志（南京市花梅花），换成北京市花月季：五片宽瓣依次叠压，叠压处留一道白弧线，瓣尖微挑；
里面借北京地铁标志的字母结构：开口圆环 G 套着 D，G 的横杠伸进 D 里收出 B 的腰。弧线都直接算坐标，不用蒙版（有的 PDF 阅读器不认）。"""
import math
RED = '#cc3929'
S, C = lambda a: math.sin(math.radians(a)), lambda a: math.cos(math.radians(a))


def letters(col, w):
    r = 37.5; a = math.radians(-21); y = 5
    x0, y0, x1 = r * math.cos(a), r * math.sin(a), math.sqrt(r * r - y * y)
    s = f'fill="none" stroke="{col}" stroke-width="{w}" stroke-linecap="butt" stroke-linejoin="miter"'
    return (f'<path d="M{x0:.2f} {y0:.2f}A{r} {r} 0 1 0 {x1:.2f} {y}H9.5" {s}/>'                    # G：开口的圆环，横杠一直伸进 D 里，收出 B 的腰
            f'<path d="M-15 -17H4C14 -17 18.5 -7 18.5 2.5C18.5 13 14 20 4 20H-15Z" {s}/>')           # D


def petal(cx, cy, r, a, tip):
    """一片瓣：圆，朝外的方向带一个尖（tip 是尖到圆心的距离与 r 之比，1 为没有尖）"""
    if tip <= 1: return f'M{cx - r:.2f} {cy:.2f}a{r} {r} 0 1 0 {2 * r} 0a{r} {r} 0 1 0 {-2 * r} 0Z'
    b = math.degrees(math.acos(1 / tip))                                    # 从尖引两条切线
    p = lambda t, k=1: f'{cx + k * r * C(t):.2f} {cy + k * r * S(t):.2f}'
    return f'M{p(a + b)}A{r} {r} 0 1 1 {p(a - b)}L{p(a, tip)}Z'


def inside(px, py, cx, cy, r, a, tip):
    """点是否落在一片瓣里（圆 + 朝外的尖）"""
    dx, dy = px - cx, py - cy
    if math.hypot(dx, dy) <= r: return True
    u, v = dx * C(a) + dy * S(a), -dx * S(a) + dy * C(a)                    # 转到瓣的轴向
    b = math.acos(1 / tip); u0, v0 = r * math.cos(b), r * math.sin(b)
    return u0 <= u <= r * tip and abs(v) <= v0 * (r * tip - u) / (r * tip - u0)


def rose(n=5, R=24.5, r=20.5, tip=1.14, seam=2.9, inner=24, core=26, rd=5.0, col=RED):
    P = [(R * S(360 * i / n), -R * C(360 * i / n), 360 * i / n - 90) for i in range(n)]
    o = f'<g fill="{col}" stroke="{col}" stroke-width="{rd}" stroke-linejoin="round"><circle r="{core}"/>' + ''.join(f'<path d="{petal(x, y, r - rd / 2, a, tip)}"/>' for x, y, a in P) + '</g>'
    for i, (x, y, a) in enumerate(P):
        q = P[(i + 1) % n]
        T = [a + t for t in range(0, 180) if inside(x + r * C(a + t), y + r * S(a + t), q[0], q[1], r + .6, q[2], tip) and math.hypot(x + r * C(a + t), y + r * S(a + t)) > inner - 1.5]
        f = lambda t: f'{x + r * C(t):.2f} {y + r * S(t):.2f}'
        o += f'<path d="M{f(T[0])}A{r} {r} 0 0 1 {f(T[-1])}" fill="none" stroke="#fff" stroke-width="{seam}"/>'
    return o + f'<circle r="{inner}" fill="{col}"/>'


LOGO = rose() + '<g transform="translate(0 0) scale(0.64)">' + letters('#fff', 10) + '</g>'
