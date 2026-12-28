#!/usr/bin/env python3
"""给新城市起骨架：由 reference/<城市>/osm_stops_xy.json 生成 maps/build/<城市>*.py，并登记到 maps.json，马上就能出一张地理草图。

用法: python3 tools/new-city.py <城市> <图名>      例如 seoul 首尔地铁线路图；已有的文件不会覆盖
之前要先在 reference/sources.json 登记并取数，全过程见 docs/NEW_CITY.md。
"""
import colorsys, json, math, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); B = os.path.join(R, 'maps', 'build')
if len(sys.argv) != 3 or not re.fullmatch('[a-z][a-z0-9_]*', sys.argv[1]): sys.exit(__doc__)
c, name = sys.argv[1:]; f = os.path.join(R, 'reference', c, 'osm_stops_xy.json')
if not os.path.exists(f): sys.exit(f'没有 {os.path.relpath(f, R)}，先用 tools/sources/osm.py fetch 取数')
G = json.load(open(f)); G = {l: v for l, v in G.items() if l not in ('lines', 'pos')} or sys.exit('这个骨架只认“{线: [[站, x, y]]}”格式，sources.json 里不要写 format')
at, pos = {}, {}
for l, v in G.items():
    for n, x, y in v: at.setdefault(n, set()).add(l); pos.setdefault(n, []).append((x, y))
bad = [n for n in [*at, *G, name] if re.search(r'[\x00-\x1f@"\\]', n)]
if bad: sys.exit(f'站名、线号或图名里有不该出现的字符，先在 sources.json 的 rename 里改掉：{bad}')
avg = lambda k: [sum(p[i] for p in pos[k]) / len(pos[k]) for i in (0, 1)]
gap = sorted(math.dist(a[1:], b[1:]) for v in G.values() for a, b in zip(v, v[1:])); k = 70 / gap[len(gap) // 2]                            # 站距中位数画成 70 px
fix = {n: 1 for v in G.values() for n in (v[0][0], v[-1][0])} | {n: 1 for n in at if len(at[n]) > 1}
hexc = lambda i: '#%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hsv_to_rgb(i / len(G), .8, .75))
short = re.sub('(运营)?(线路图|全图)$', '', name)[:5]
V = {'@SHORT@': short, '@CITY@': c, '@NAME@': name, '@ORDER@': repr(list(G)), '@COLOR@': repr({l: hexc(i) for i, l in enumerate(G)}) + '      # 占位色，换成官方色', '@HUBS@': ', '.join(repr(n) for n in at if len(at[n]) > 2),
     '@FIX@': ''.join(f' {n!r}: ({round(avg(n)[0] * k)}, {round(avg(n)[1] * k)}),\n' for n in fix)}
for t, o in (('city', f'{c}.py'), ('design', f'{c}_design.py'), ('draw', f'{c}_draw.py'), ('check', f'{c}_check.py')):
    o = os.path.join(B, o)
    if os.path.exists(o): print('已经有了，跳过', os.path.relpath(o, R)); continue
    s = open(os.path.join(B, 'template', t + '.py')).read()
    s = re.sub('|'.join(map(re.escape, V)), lambda m: V[m.group()], s)          # 一次换完：站名来自公开数据，不能让换进去的内容再被当成占位符
    open(o, 'w').write(s); print('→', os.path.relpath(o, R))
o = os.path.join(B, f'{c}_names.py')
if not os.path.exists(o): open(o, 'w').write(f'"""{name}的站名：键是 OpenStreetMap 上的原名，值是（中文名, 外文名）。没填的先用原名顶着。"""\nNAMES = {{\n' + ''.join(f'    {n!r}: ({n!r}, {n!r}),\n' for n in at) + '}\n'); print('→', os.path.relpath(o, R))
p = os.path.join(B, 'maps.json'); M = json.load(open(p))
if c not in [m['map'] for m in M]:
    M.append(dict(map=c, name=re.sub('(地铁|轨道交通)?(运营)?(线路图|全图)?$', '', name) or name, build=c + '.py', tile=1150)); open(p, 'w').write('[\n' + ',\n'.join('  ' + json.dumps(m, ensure_ascii=False).replace('{', '{ ').replace('}', ' }') for m in M) + '\n]\n'); print('已登记到 maps/build/maps.json')
print(f'下一步：python3 maps/build/{c}.py，再 node tools/render.mjs maps/{c}.json --png')
