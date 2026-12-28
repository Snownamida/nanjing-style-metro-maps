#!/usr/bin/env python3
"""由地图数据生成评审用的两份材料：站序表 facts-<图名>.md，和填好图名、目录、块数的说明 brief-<图名>.md。review-kit.sh 会自动调用。

用法: python3 tools/review-brief.py <图名> <评审目录>
docs/MAPS.md 里的二级标题要和 maps/build/maps.json 的 name 相同，“### 试过更差的摆法”这个小标题也不能改，脚本靠它们取内容。
站序表是从图上数据来的，用来对“看到的”和“写进去的”；数据本身对不对由 <城市>/check.py 管。
brief 里“已经定下的”一栏取自 docs/MAPS.md 该图的“试过更差的摆法”，发出去之前自己看一遍。
"""
import glob, json, os, re, sys
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
if len(sys.argv) != 3: sys.exit(__doc__)
m, out = sys.argv[1:]; M = json.load(open(f'{R}/maps/{m}.json')); S = M['stations']; at = {}; title = next(x['name'] for x in json.load(open(f'{R}/maps/build/maps.json')) if x['map'] == m)
nm = lambda k: S[k].get('name', k).replace('\n', ' '); ids = lambda p: [q if isinstance(q, str) else q['s'] for q in p if isinstance(q, str) or isinstance(q, dict) and 's' in q]
T = [f'# {title}：站序与换乘', '', '## 站序', '']
for l in M['lines']:
    for i, p in enumerate([l['path']] + [b if isinstance(b, list) else b['path'] for b in l.get('branches', [])]):
        s = ids(p); T.append(f'- {l["name"]}{" 支线" if i else ""}（{len(s)} 站）：' + '–'.join(map(nm, s)))
        for k in s: at.setdefault(k, []); at[k] += [l['name']] * (l['name'] not in at[k])
T += ['', '## 换乘', ''] + [f'- {nm(k)}：{"、".join(v)}' for k, v in at.items() if len(v) > 1]
tr = [t for t in M.get('transfers', []) if t.get('from') in S and t.get('to') in S]
if tr: T += ['', '## 站名不同或要出站的换乘', ''] + [f'- {nm(t["from"])}（{"、".join(at.get(t["from"], []))}）↔ {nm(t["to"])}（{"、".join(at.get(t["to"], []))}）' for t in tr]
doc = open(f'{R}/docs/MAPS.md').read(); draft = f'{R}/maps/build/{m.replace("-", "_")}/notes.md'
if os.path.exists(draft): doc = open(draft).read() + '\n' + doc                      # 还没并进 MAPS.md 的说明草稿，格式相同，优先用它
sec = re.search(rf'^## {re.escape(title)}.*?(?=^## |\Z)', doc, re.S | re.M); tried = re.search(r'^### 试过更差的摆法\n+(.*?)(?=^### |\Z)', sec.group(), re.S | re.M) if sec else None
notes = re.split(r'^### ', sec.group(), flags=re.M)[0].split('\n', 1)[1].strip().replace('图主', '这张图的主人') if sec else '（docs/MAPS.md 里还没有这张图）'
T[1:1] = ['', '## 收录范围、事实和有意的取舍', '', '取自 docs/MAPS.md。', '', notes]; open(f'{out}/facts-{m}.md', 'w').write('\n'.join(T) + '\n')
b = open(f'{R}/docs/review-brief.md').read().split('\n---\n', 1)[1].strip(); n = len(glob.glob(f'{out}/{m}_r*c*.png')) - len(glob.glob(f'{out}/{m}_r*c*_ref.png'))
for x, y in (('<图名>_', m + '_'), ('<图名>', title), ('<目录>', os.path.abspath(out)), ('<N>', str(n)), ('<站序表>', f'facts-{m}.md'), ('- <取舍> —— <谁定的，或试过什么、为什么更差>', tried.group(1).strip().replace('图主', '这张图的主人') if tried else '- （没有登记）')): b = b.replace(x, y)
open(f'{out}/brief-{m}.md', 'w').write(b + '\n'); print(f'brief-{m}.md、facts-{m}.md，{n} 块')
