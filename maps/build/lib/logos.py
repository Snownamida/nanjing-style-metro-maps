"""图例标志。都是给这套图画的，不是运营方的官方标志。规则由图主定，照南京地铁标志来：

  · 外形恰好是五阶二面体对称：转 72° 重合、左右翻转重合，转 36° 不重合（十阶不算），看上去也得是五大份（一圈十五个差不多的尖不算）。不一定是花，但要和这座城市真有关联
  · 里面是纯白、等宽线条的轴对称图形，尽量借当地标志或铁路的结构

这里是早先十张图的标志；之后的新图写在 maps/build/<图>/logo.py，同样给出 PARTS = {名: (外形, 里面)} 和 LOGO。
运行 python3 maps/build/lib/logos.py 把所有标志逐个核对对称性（要 rsvg-convert 和 opencv）。
"""
import math, re


def _petal(half, start=(0, 4)):
    """左半瓣的贝塞尔控制点 → 左右严格对称的整瓣（尖朝上）"""
    n = [float(v) for v in half.split()]; p = [start] + list(zip(n[::2], n[1::2])); r = [(-x, y) for x, y in p[::-1]]
    seg = lambda q: ''.join('C' + ' '.join(f'{x:g} {y:g}' for x, y in q[i:i + 3]) for i in range(1, len(q), 3))
    return f'M{start[0]:g} {start[1]:g}' + seg(p) + seg(r) + 'Z'


def _turn(d, color, core, edge):
    """一瓣转五次，中间补一个圆；edge 是同色描边，把尖角磨圆"""
    return ''.join(f'<path transform="rotate({72 * i})" d="{d}" fill="{color}" stroke="{color}" stroke-width="{edge}" stroke-linejoin="round"/>' for i in range(5)) + f'<circle r="{core}" fill="{color}"/>'


def _wave(color):
    r = lambda t: 42.5 + 4.6 * math.cos(5 * t) + 4.4 * math.cos(10 * t)      # 五个大浪、五个小浪相间
    return '<path d="M' + 'L'.join(f'{r(t) * math.sin(t):.2f} {-r(t) * math.cos(t):.2f}' for t in (2 * math.pi * k / 400 for k in range(400))) + f'Z" fill="{color}"/>'


def _mane(color):
    """五大束鬃毛，每束三绺、中间一绺最长，束间一道深沟。沟要深：填浅了或三绺一样长，看上去就成了十五阶"""
    at = lambda a, r: (r * math.sin(math.radians(a)), -r * math.cos(math.radians(a)))
    half = [(0, 56, 1), (9.5, 45, 0), (17, 49, 1), (36, 32.5, 0)]      # 半束：角度、半径、是不是绺尖
    P = sorted((a + 72 * i, r, t) for i in range(5) for a, r, t in half + [(72 - a, r, t) for a, r, t in half[1:-1]]); d = 'M%.2f %.2f' % at(*P[0][:2])
    for i, p in enumerate(P):
        q = P[(i + 1) % len(P)]; q = (q[0] + 360 * (i == len(P) - 1),) + q[1:]
        (a, r, _), (b, v, _) = (p, q) if p[2] else (q, p)      # 尖、谷
        c = [at(a + (b - a) * .28, v + (r - v) * .62), at(b + (a - b) * .35, v + (r - v) * .5)]      # 根部鼓、尖部收
        d += 'C%.2f %.2f %.2f %.2f %.2f %.2f' % (*(c if p[2] else c[::-1])[0], *(c if p[2] else c[::-1])[1], *at(*q[:2]))
    return f'<path d="{d}Z" fill="{color}" stroke="{color}" stroke-width="3" stroke-linejoin="round"/>'


def _ink(d, w): return f'<path d="{d}" fill="none" stroke="#fff" stroke-width="{w}" stroke-linejoin="round"/>'


PARTS = {      # 名: (外形, 里面)
    # 都花染井吉野樱；东京地下铁标志的绕圈 M
    '东京地下铁': (_turn(_petal('-9 -8 -22 -21 -19 -34 -17 -42 -11 -47 -6 -48 -4 -45 -2 -42.5 0 -39.5'), '#0096d2', 21, 2.4),
              _ink('M-21 18.5C-29 0 -26 -17 -15.5 -17C-5 -17 11 -2 11 9.5C11 17 5.5 20.5 0 20.5C-5.5 20.5 -11 17 -11 9.5C-11 -2 5 -17 15.5 -17C26 -17 29 0 21 18.5', 7.6)),
    # 都树银杏；东京都标志的 T
    '都营': (_turn(_petal('-10 -20 -15 -27 -21 -32 -23 -37 -21 -42 -16.5 -43.5 -14 -48.5 -8.5 -51 -4.2 -49 -2.6 -46 -1.2 -42 0 -36', (-6, -10)), '#1b9a3c', 32, 1),
           _ink('M0 27V19C0 8 -8 0 -21.5 0A21.5 21.5 0 0 1 21.5 0C8 0 0 8 0 19', 7.6)),
    # 水都的浪；市徽澪标，立在水里的航道标
    '大阪': (_wave('#1d2088'), _ink('M-16 21L20 -19.5H-20L16 21M0 -10V29', 6.6)),
    # 市树高雄枫；伏见稻荷的千本鸟居，层层相套，也像隧道。图上有九家公司，所以不用哪一家的标志
    '京都': (_turn(_petal('-9 -8 -17 -20 -19 -32 -14 -32 -10.5 -30.5 -9.5 -30 -9 -40 -4 -48 0 -57'), '#b3263f', 25, 1.4),
           _ink('M-23 -17C-12 -13.5 12 -13.5 23 -17M-16.8 -14.5L-18.2 24M16.8 -14.5L18.2 24M-13.4 -3.5C-7 -1.6 7 -1.6 13.4 -3.5M-8.4 -2L-9.2 24M8.4 -2L9.2 24', 5.2)),
    # 市花月季；城门的门洞就是隧道，里面两根钢轨
    '北京': (_turn(_petal('-14 -10 -26 -20 -23.5 -33 -21 -42 -8 -43 0 -50'), '#c8372c', 22, 1.2),
           _ink('M-27 -9C-19 -10 -15.5 -15 -14.5 -21.5H14.5C15.5 -15 19 -10 27 -9ZM-20 24V11A20 17 0 0 1 20 11V24M-3.4 9L-8.5 24M3.4 9L8.5 24', 5.8)),
    # 市徽百合；环城路的圆环，塞纳河在城里拐的弯
    '巴黎': (_turn(_petal('-8 -10 -20 -22 -16 -34 -13 -42 -4 -44 0 -53'), '#1a9c88', 25, 1.5),
           _ink('M0 -22A22 22 0 1 0 0 22A22 22 0 1 0 0 -22ZM-30 9C-15 9 -13 -7 0 -7C13 -7 15 9 30 9', 6.8)),
    # 市徽是红底银白狮子：五束鬃毛；一笔画下眉、鼻梁、鼻子，再接嘴。两道线汇成一道，也像罗讷河和索恩河
    '里昂': (_mane('#c8202f'), _ink('M-26.2 -18.1C-19.8 -16.8 -14.2 -15.5 -12.7 -10L-9.7 1.2L0 5.5L9.7 1.2L12.7 -10C14.2 -15.5 19.8 -16.8 26.2 -18.1M0 5.1V15.4M-14.6 16.3C-9 21.9 -.4 20.6 0 14.1C.4 20.6 9 21.9 14.6 16.3', 6.6)),
    # 五角星；路徽的开口圆环和钢轨截面
    '高铁': (_turn('M0 4L-19 -24L0 -56L19 -24Z', '#d7000f', 30, 5), _ink('M-19 14A23.6 23.6 0 1 1 19 14M0 -29V-19M-8.5 -7H8.5M0 -7V20M-13.5 21H13.5', 6.4)),
    # 祝融是火神，五舌火焰；日出和伸向地平线的两根钢轨
    '火星': (_turn(_petal('-10 -6 -23 -14 -20.5 -28 -18.5 -39 -5 -38 0 -54'), '#d6452b', 22, 1.2),
           _ink('M-24 1H24M-12.5 1A12.5 12.5 0 0 1 12.5 1M-6 1L-12.5 24M6 1L12.5 24', 6.6)),
}
LOGO = {k: a + b for k, (a, b) in PARTS.items()}

if __name__ == '__main__':
    import glob, os, runpy, subprocess, sys, tempfile
    B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); sys.path.insert(0, B)
    for f in sorted(glob.glob(B + '/*/logo.py')): PARTS.update({f'{os.path.basename(os.path.dirname(f))} {k}': v for k, v in runpy.run_path(f).get('PARTS', {}).items()})      # 新图的标志放在自己目录里
    import cv2, numpy as np
    d = tempfile.mkdtemp()

    def raster(s):
        open(d + '/a.svg', 'w').write(f'<svg xmlns="http://www.w3.org/2000/svg" width="600" height="600" viewBox="-60 -60 120 120"><rect x="-60" y="-60" width="120" height="120" fill="#fff"/>{s}</svg>')
        subprocess.run(['rsvg-convert', d + '/a.svg', '-o', d + '/a.png'], check=True); return cv2.imread(d + '/a.png', 0) < 128

    def turned(a, deg): return cv2.warpAffine(a.astype(np.uint8) * 255, cv2.getRotationMatrix2D((299.5, 299.5), deg, 1), (600, 600)) > 127
    def waves(A):
        """外形半径绕一圈的起伏里，五、十、十五、二十阶各占多少"""
        t, r = np.arange(720) * math.pi / 360, np.arange(50, 300)[:, None]; hit = A[(299.5 - r * np.cos(t)).round().astype(int), (299.5 + r * np.sin(t)).round().astype(int)]
        f = np.abs(np.fft.rfft((hit * r).max(0) / 5)) / 360; return [f[n] for n in (5, 10, 15, 20)]
    for k, (a, b) in PARTS.items():
        A, B = raster(a), raster(b.replace('#fff', '#000')); w = set(re.findall(r'stroke-width="([\d.]+)"', b)); off = lambda x, y: (x != y).sum() / y.sum()
        v = off(turned(A, 72), A), off(A[:, ::-1], A), off(turned(A, 36), A), off(B[:, ::-1], B)
        h = waves(A); ok = h[0] > 1.5 * h[2] and v[0] < .02 and v[1] < .02 and v[2] > .1 and v[3] < .02 and len(w) == 1
        print(k, '合格' if ok else '不合格', '转72° 差 {:.1%}，左右翻转差 {:.1%}，转36° 差 {:.1%}，里面左右翻转差 {:.1%}'.format(*v), '起伏 五阶 {:.1f} 十阶 {:.1f} 十五阶 {:.1f} 二十阶 {:.1f}'.format(*h), '线宽', *w)
    for f in os.listdir(d): os.remove(d + '/' + f)
    os.rmdir(d)
