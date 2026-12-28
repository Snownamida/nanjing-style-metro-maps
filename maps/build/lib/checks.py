"""各城市 *_check.py 共用的核对：图上的线线交叉、过河，和真实位置比。

真实位置用车站坐标直线相连来近似，所以会有误报（两站之间轨道绕弯时）。查清楚的误报写进各城市的 KNOWN，
正常情况下这里什么都不报；一有输出就要逐条解释或改图。拿得到轨道几何时优先用轨道（见 tokyo/check.py）。
"""


def side(p, q, r): return (q[0] - p[0]) * (r[1] - p[1]) - (q[1] - p[1]) * (r[0] - p[0])


def cross(a, b, c, d):
    """线段 ab 和 cd 是否真正相交（只碰到端点不算）"""
    return side(a, b, c) * side(a, b, d) < 0 and side(c, d, a) * side(c, d, b) < 0


def crossings(edges, at):
    """没有共用车站的两段之间的交叉。at(站) → 坐标"""
    return {frozenset((a, b)) for i, a in enumerate(edges) for b in edges[i + 1:] if not set(a) & set(b) and cross(at(a[0]), at(a[1]), at(b[0]), at(b[1]))}


def owners(lines):
    """{线: 站序} → {(甲, 乙): [线]}，每两站之间一段，不分方向"""
    ed = {}
    for l, s in lines.items():
        for a, b in zip(s, s[1:]): ed.setdefault(frozenset((a, b)), []).append(l)
    return ed


class Report:
    """known 是 {一段文字: 原因}：输出里含有这段文字的条目算已知误报，不再打印；登记了却没出现的会提醒删掉。"""

    def __init__(self, known=None): self.known = known or {}; self.used = set(); self.bad = 0

    def __call__(self, *parts):
        t = ' '.join(map(str, parts)); hit = [k for k in self.known if k in t]
        if hit: self.used.update(hit); return
        self.bad += 1; print(t)

    def done(self, text):
        for k in self.known:
            if k not in self.used: print('已知误报没有再出现，可以从 KNOWN 里删掉：', k)
        print(text + (f'；{self.bad} 处要看' if self.bad else '，没有新问题') + (f'（另有 {len(self.used)} 处已知误报）' if self.used else ''))


def compare(ed, real, drawn, rivers, report):
    """ed: owners() 的结果；real(站)、drawn(站) → 坐标；rivers: [(河名, 真实的各段折线, 图上的各段折线)]"""
    E = [tuple(sorted(e)) for e in ed if len(e) == 2]
    R, G = crossings(E, real), crossings(E, drawn)
    for tag, s in (('图上多出交叉', G - R), ('图上缺少交叉', R - G)):
        for c in sorted(s, key=lambda c: sorted(c)): report(tag, ' × '.join('–'.join(e) + str(ed[frozenset(e)]) for e in sorted(c)))
    for name, ways, lines in rivers:
        for a, b in E:
            r, g = (sum(cross(at(a), at(b), p, q) for w in part for p, q in zip(w, w[1:])) for at, part in ((real, ways), (drawn, lines)))
            if r % 2 != g % 2: report('过河不一致', name, a, '–', b, '真实', r, '图上', g)
    report.done(f'核对完 {len(E)} 段，真实交叉 {len(R)} 图上 {len(G)}')
