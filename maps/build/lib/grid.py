"""地图生成脚本的公共工具：用「网格坐标 + 站序 + 走向记号」描述线路，输出 metromap.js 认识的 JSON。

路径写法（每条线一个 list）：
  'Nom'                       不给坐标的站：在前后两个定位站之间沿折线按弧长均匀分布
  ('Nom', gx, gy)             定位的站（网格单位）
  ('Nom', gx, gy, dx, dy)     定位的站，且本线在此处相对站心平移 (dx,dy) 像素（并行区段用）
  ('Nom', None, None, dx, dy) 站坐标别处已定义，仅声明本线的平移
  (gx, gy)                    折点
  '~HD' '~DH' '~VD' '~DV' '~HV' '~VH'
                              两个定位点之间的走法：H 横、V 竖、D 45° 斜；例如 '~HD' = 先横后斜。
                              折点由脚本算出，保证线路只有横、竖、45° 三种走向。

Builder.check() 会报告所有不是横 / 竖 / 45° 的线段；side_report() 用来核对车站在河的哪一岸。
"""
import json, math, os


class Builder:
    def __init__(self, unit, ox, oy):
        self.u, self.ox, self.oy = unit, ox, oy
        self.stations = {}   # name -> dict(可含 x,y 像素及其他属性)
        self.grid = {}       # name -> (gx, gy)
        self.lines = []
        self.problems = []

    def px(self, gx, gy):
        return [round(self.ox + gx * self.u, 1), round(self.oy + gy * self.u, 1)]

    # ── 路径解析 ────────────────────────────────────────────────
    def _nodes(self, items):
        nodes = []
        for it in items:
            if isinstance(it, str):
                if it.startswith('~'):
                    nodes.append(dict(t='T', k=it[1:]))
                else:
                    self.stations.setdefault(it, {})
                    nodes.append(dict(t='S', n=it, dx=0, dy=0))
            elif isinstance(it[0], str):
                name = it[0]
                self.stations.setdefault(name, {})
                if it[1] is not None and name not in self.grid:
                    self.grid[name] = (it[1], it[2])
                nodes.append(dict(t='S', n=name, dx=it[3] if len(it) > 3 else 0, dy=it[4] if len(it) > 4 else 0))
            else:
                nodes.append(dict(t='B', g=(it[0], it[1]), r=it[2] if len(it) > 2 else None))
        return nodes

    def _g(self, nd):
        """节点的网格坐标（含本线平移）；未定位返回 None"""
        if nd['t'] == 'B':
            return nd['g']
        if nd['t'] == 'S' and nd['n'] in self.grid:
            gx, gy = self.grid[nd['n']]
            return (gx + nd['dx'] / self.u, gy + nd['dy'] / self.u)
        return None

    def _path(self, items, lid):
        nodes = self._nodes(items)
        # 1) 展开走向记号
        out = []
        for i, nd in enumerate(nodes):
            if nd['t'] != 'T':
                out.append(nd); continue
            P = next((self._g(n) for n in reversed(nodes[:i]) if n['t'] != 'T' and self._g(n)), None)
            Q = next((self._g(n) for n in nodes[i + 1:] if n['t'] != 'T' and self._g(n)), None)
            if P is None or Q is None:
                self.problems.append(f'{lid}: 记号 ~{nd["k"]} 两侧缺少定位点'); continue
            dx, dy = Q[0] - P[0], Q[1] - P[1]
            sx, sy = (1 if dx > 0 else -1), (1 if dy > 0 else -1)
            k = nd['k']
            if k == 'HV': b = (Q[0], P[1])
            elif k == 'VH': b = (P[0], Q[1])
            elif k == 'HD': b = (Q[0] - sx * abs(dy), P[1])
            elif k == 'DH': b = (P[0] + sx * abs(dy), Q[1])
            elif k == 'VD': b = (P[0], Q[1] - sy * abs(dx))
            elif k == 'DV': b = (Q[0], P[1] + sy * abs(dx))
            else:
                self.problems.append(f'{lid}: 不认识的记号 ~{k}'); continue
            if (k in ('HD', 'DH') and abs(dy) > abs(dx) + 1e-6) or (k in ('VD', 'DV') and abs(dx) > abs(dy) + 1e-6):
                self.problems.append(f'{lid}: ~{k} 在 {P}→{Q} 之间走不通')
            out.append(dict(t='B', g=b, r=None))
        nodes = out
        # 2) 未定位的站按弧长均匀分布在前后两个定位站之间
        fixed_idx = [i for i, n in enumerate(nodes) if n['t'] == 'S' and n['n'] in self.grid]
        result = []
        if not fixed_idx:
            self.problems.append(f'{lid}: 没有任何定位站'); return []
        for a, b in zip(fixed_idx[:-1], fixed_idx[1:]):
            seg = nodes[a:b + 1]
            poly = [self._g(n) for n in seg if self._g(n)]
            free = [n for n in seg[1:-1] if n['t'] == 'S']
            bends = [n for n in seg[1:-1] if n['t'] == 'B']
            L = [0]
            for p, q in zip(poly[:-1], poly[1:]):
                L.append(L[-1] + math.hypot(q[0] - p[0], q[1] - p[1]))
            total = L[-1]
            placed = []
            for j, n in enumerate(free):
                d = total * (j + 1) / (len(free) + 1)
                k = max(i for i in range(len(L) - 1) if L[i] <= d + 1e-9)
                t = (d - L[k]) / (L[k + 1] - L[k]) if L[k + 1] > L[k] else 0
                g = (poly[k][0] + (poly[k + 1][0] - poly[k][0]) * t, poly[k][1] + (poly[k + 1][1] - poly[k][1]) * t)
                self.grid[n['n']] = (round(g[0], 3), round(g[1], 3))
                placed.append((d, n))
            merged = [(L[i + 1], bn) for i, bn in enumerate(bends)] + placed
            merged.sort(key=lambda z: z[0])
            if not result:
                result.append(nodes[a])
            result += [n for _, n in merged] + [nodes[b]]
        if len(fixed_idx) == 1:
            result = [nodes[fixed_idx[0]]]
        # 3) 走向自检 + 输出
        pts = [self._g(n) for n in result]
        for p, q in zip(pts[:-1], pts[1:]):
            dx, dy = abs(q[0] - p[0]), abs(q[1] - p[1])
            if min(dx, dy, abs(dx - dy)) > 0.13:
                self.problems.append(f'{lid}: 斜率不规整 ({p[0]:.2f},{p[1]:.2f})→({q[0]:.2f},{q[1]:.2f})')
        path = []
        for n in result:
            if n['t'] == 'B':
                p = self.px(*n['g'])
                if n['r'] is not None: p.append(n['r'])
                path.append(p)
            else:
                st = self.stations[n['n']]
                st['x'], st['y'] = self.px(*self.grid[n['n']])
                path.append({'s': n['n'], 'dx': n['dx'], 'dy': n['dy']} if (n['dx'] or n['dy']) else n['n'])
        return path

    def line(self, id, color, path, branches=(), **kw):
        L = dict(id=id, name=kw.pop('name', id), color=color, path=self._path(path, id))
        if branches:
            L['branches'] = [dict(path=self._path(b['path'], id), badges=b.get('badges', [])) if isinstance(b, dict) else self._path(b, id) for b in branches]
        L.update(kw)
        self.lines.append(L)
        return L

    def set(self, name, **kw):
        if name not in self.stations:
            self.problems.append(f'set(): 没有车站 {name}')
        self.stations.setdefault(name, {}).update(kw)

    def label(self, name, dx, dy, anchor='start'):
        self.set(name, label=dict(dx=dx, dy=dy, anchor=anchor))

    # ── 自检 ────────────────────────────────────────────────────
    def check(self):
        for p in self.problems:
            print('  ⚠', p)
        print(f'走向/数据问题 {len(self.problems)} 处')

    def side_report(self, river, left, ignore=(), islands=(), width=1.0, name='河'):
        """river: 顺流方向的网格折线；left: 应在左岸的站名集合；其余站应在右岸。"""
        bad = []
        for n, (x, y) in self.grid.items():
            if n in ignore: continue
            best = None
            for (ax, ay), (bx, by) in zip(river[:-1], river[1:]):
                vx, vy = bx - ax, by - ay
                t = max(0, min(1, ((x - ax) * vx + (y - ay) * vy) / (vx * vx + vy * vy)))
                px_, py_ = ax + vx * t, ay + vy * t
                d = math.hypot(x - px_, y - py_)
                cross = vx * (y - ay) - vy * (x - ax)   # 屏幕坐标 y 向下：cross<0 为顺流左手侧
                if best is None or d < best[0]: best = (d, cross)
            d, cross = best
            if n in islands:
                if d > width / 2: bad.append(f'{n} 应在岛上，离河心 {d:.2f}')
                continue
            if d < width / 2 + 0.25: bad.append(f'{n} 贴在{name}上（离河心 {d:.2f}）')
            is_left = cross < 0
            if is_left != (n in left): bad.append(f'{n} 在{"左" if is_left else "右"}岸，应在{"左" if n in left else "右"}岸')
        for b in bad: print('  ⚠', b)
        print(f'{name}岸核对：问题 {len(bad)} 处')
        return bad

    def dump(self, path, meta, terrain, furniture, names=None, theme: 'str | dict' = 'nanjing', transfers=None):
        names = names or {}
        missing = [k for k in self.stations if k not in names]
        st = {}
        for k, v in self.stations.items():
            o = dict(v)
            zh = names.get(k)
            if isinstance(zh, (list, tuple)): o.setdefault('name', zh[0]); o.setdefault('en', zh[1])
            elif zh: o.setdefault('name', zh); o.setdefault('en', k)
            else: o.setdefault('name', k)
            st[k] = o
        m = dict(meta=meta, theme=theme, terrain=terrain, lines=self.lines, stations=st, furniture=furniture)
        if transfers: m['transfers'] = transfers
        json.dump(m, open(path, 'w'), ensure_ascii=False, indent=1)
        print(os.path.basename(path), len(st), 'stations', len(self.lines), 'lines', '| 缺译名:', missing[:20])
