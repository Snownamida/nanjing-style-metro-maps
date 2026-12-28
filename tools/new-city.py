#!/usr/bin/env python3
"""给新城市起骨架：由 reference/<城市>/net.json 生成 maps/build/<城市>/design.py，并登记到 maps.json，马上就能出一张地理草图。

用法: python3 tools/new-city.py <城市> <图名>      例如 seoul 首尔地铁线路图；已有的文件不会覆盖
之前要先在 reference/sources.json 登记（写 "format": "net"）并取数，全过程见 docs/NEW_CITY.md。
"""
import colorsys, json, math, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'); B = os.path.join(R, 'maps', 'build')
if len(sys.argv) != 3 or not re.fullmatch('[a-z][a-z0-9_]*', sys.argv[1]): sys.exit(__doc__)
c, name = sys.argv[1:]; f = os.path.join(R, 'reference', c, 'net.json')
if not os.path.exists(f): sys.exit(f'没有 {os.path.relpath(f, R)}，先用 tools/sources/osm.py fetch 取数')
net = json.load(open(f)); G, pos = net['lines'], net['pos']; at = {}
for l, s in G.items():
    for n in s: at.setdefault(n, set()).add(l)
bad = [n for n in [*at, *G, name] if re.search(r'[\x00-\x1f@"\\]', n)]
if bad: sys.exit(f'站名、线号或图名里有不该出现的字符，先在 sources.json 的 rename 里改掉：{bad}')
gap = sorted(math.dist(pos[a], pos[b]) for s in G.values() for a, b in zip(s, s[1:])); k = 70 / gap[len(gap) // 2]      # 站距中位数画成 70 px
fix = {n: 1 for s in G.values() for n in (s[0], s[-1])} | {n: 1 for n in at if len(at[n]) > 1}
hexc = lambda i: '#%02x%02x%02x' % tuple(round(v * 255) for v in colorsys.hsv_to_rgb(i / len(G), .8, .75))
V = {'@SHORT@': re.sub('(运营)?(线路图|全图)$', '', name)[:5], '@CITY@': c, '@NAME@': name, '@ORDER@': repr(list(G)), '@COLOR@': repr({l: hexc(i) for i, l in enumerate(G)}) + '      # 占位色，换成官方色',
     '@FIX@': ''.join(f' {n!r}: ({round(pos[n][0] * k)}, {round(pos[n][1] * k)}),\n' for n in fix)}
o = os.path.join(B, c, 'design.py')
if os.path.exists(o): print('已经有了，跳过', os.path.relpath(o, R))
else:
    os.makedirs(os.path.dirname(o), exist_ok=True); s = open(os.path.join(B, 'template', 'design.py')).read()
    s = re.sub('|'.join(map(re.escape, V)), lambda m: V[m.group()], s)          # 一次换完：站名来自公开数据，不能让换进去的内容再被当成占位符
    open(o, 'w').write(s); print('→', os.path.relpath(o, R))
p = os.path.join(B, 'maps.json'); M = json.load(open(p)); m = c.replace('_', '-')
if m not in [x['map'] for x in M]:
    M.append(dict(map=m, name=re.sub('(地铁|轨道交通)?(运营)?(线路图|全图)?$', '', name) or name, tile=1150)); open(p, 'w').write('[\n' + ',\n'.join('  ' + json.dumps(x, ensure_ascii=False).replace('{', '{ ').replace('}', ' }') for x in M) + '\n]\n'); print('已登记到 maps/build/maps.json')
print(f'下一步：python3 maps/build/run.py {m}，再 node tools/render.mjs maps/{m}.json --png')
