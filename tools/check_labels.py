#!/usr/bin/env python3
"""像素级标签自检（配合 check-labels.mjs）。对每个站名：
  · 量出文字实际墨迹的包围盒；
  · 数它压到线路 / 车站 / 徽标 / 图标的像素数；
  · 找出墨迹包围盒相互重叠的站名，以及左右挨得太近、会连着读的站名；
  · 若数据里记了参考图的首选方位（label.prefer），列出最终没按它摆的站。
用法: python3 tools/check_labels.py <check-labels.mjs 的输出目录> [--crops N]"""
import sys, json, os, numpy as np, cv2
d = sys.argv[1]
base = cv2.imread(os.path.join(d, 'base.png')); lab = cv2.imread(os.path.join(d, 'labels.png'))
obst = base.min(axis=2) < 235
ink = lab.min(axis=2) < 200
boxes = json.load(open(os.path.join(d, 'boxes.json')))
H, W = ink.shape
res = []
for b in boxes:
    x0, y0, x1, y1 = [int(round(v)) for v in b['box']]
    x0, y0, x1, y1 = max(0, x0 - 8), max(0, y0 - 5), min(W, x1 + 8), min(H, y1 + 5)
    sub = ink[y0:y1, x0:x1]
    if not sub.any(): b['tight'] = None; continue
    ys, xs = np.nonzero(sub)
    b['tight'] = (x0 + xs.min(), y0 + ys.min(), x0 + xs.max() + 1, y0 + ys.max() + 1)
    b['hit'] = int((sub & obst[y0:y1, x0:x1]).sum())
hits = sorted([b for b in boxes if b.get('hit', 0) > 3], key=lambda b: -b['hit'])
print(f'压到线路/车站/徽标的站名: {len(hits)}')
for b in hits: print(f"  {b['name']} ({b['id']}) 压 {b['hit']} 像素  pos={b['pos']} fixed={b['fixed']}")
pairs = []
T = [b for b in boxes if b.get('tight')]
for i, a in enumerate(T):
    for c in T[i + 1:]:
        ox = min(a['tight'][2], c['tight'][2]) - max(a['tight'][0], c['tight'][0]); oy = min(a['tight'][3], c['tight'][3]) - max(a['tight'][1], c['tight'][1])
        if ox > 0 and oy > 0: pairs.append((ox * oy, a, c))
print(f'相互重叠的站名: {len(pairs)}')
for ar, a, c in sorted(pairs, key=lambda z: -z[0]): print(f"  {a['name']} × {c['name']}  重叠 {ar} 像素²")
close = []
for i, a in enumerate(T):
    for c in T[i + 1:]:
        gap = max(a['tight'][0], c['tight'][0]) - min(a['tight'][2], c['tight'][2]); lap = min(a['tight'][3], c['tight'][3]) - max(a['tight'][1], c['tight'][1])
        if 0 <= gap < 7 and lap > .5 * min(a['tight'][3] - a['tight'][1], c['tight'][3] - c['tight'][1]): close.append((gap, a, c))
print(f'左右间隔不到 7 px、会连着读的站名: {len(close)}')
for g, a, c in sorted(close, key=lambda z: z[0]): print(f"  {a['name']} | {c['name']}  间隔 {g} px")
FAM = {'N': 'N NE NW', 'S': 'S SE SW', 'E': 'E NE SE', 'W': 'W SW NW', 'NE': 'NE E N', 'NW': 'NW W N', 'SE': 'SE E S', 'SW': 'SW W S'}
near = [b for b in boxes if b['prefer'] and b['pos'] and b['pos'] != b['prefer'] and b['pos'] in FAM[b['prefer']].split()]
print(f'与参考图同侧、只差半格的站名: {len(near)}')
diff = [b for b in boxes if b['prefer'] and b['pos'] and b['pos'] not in FAM[b['prefer']].split()]
print(f'摆到参考图另一侧的站名: {len(diff)}')
for b in diff: print(f"  {b['name']} ({b['id']})  参考 {b['prefer']} → 实际 {b['pos']}")
json.dump([dict(id=b['id'], name=b['name'], hit=b.get('hit', 0)) for b in hits] , open(os.path.join(d, 'hits.json'), 'w'), ensure_ascii=False)
if '--crops' in sys.argv:
    full = cv2.imread(sys.argv[sys.argv.index('--crops') + 1])
    todo = hits[:40] + [a for _, a, c in pairs]
    tiles = []
    for b in todo:
        cx, cy = int(b['x']), int(b['y']); x0, y0 = max(0, cx - 200), max(0, cy - 130)
        t = full[y0:y0 + 260, x0:x0 + 400]
        t = cv2.copyMakeBorder(t, 0, 260 - t.shape[0], 0, 400 - t.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.rectangle(t, (0, 0), (399, 259), (0, 0, 255), 1); tiles.append(t)
    for k in range(0, len(tiles), 9):
        g = tiles[k:k + 9]
        while len(g) % 3: g.append(np.full((260, 400, 3), 255, np.uint8))
        cv2.imwrite(os.path.join(d, f'crops{k // 9}.png'), np.vstack([np.hstack(g[i:i + 3]) for i in range(0, len(g), 3)]))
