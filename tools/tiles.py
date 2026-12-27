#!/usr/bin/env python3
"""把成图切成互相重叠、覆盖全图的放大分块，供逐块检查 / 评审用；可同时切出参考图的对应区域。
用法: python3 tools/tiles.py <成图.png> <输出目录> <前缀> <分块边长> [--ref 参考图 k ox oy]
  参考图上的像素 = (成图像素 - (ox, oy)) * k
输出: <前缀>_r<行>c<列>.png（及 <前缀>_r<行>c<列>_ref.png）和 <前缀>_index.txt"""
import sys, os, math, cv2
img = cv2.imread(sys.argv[1]); out, pre, T = sys.argv[2], sys.argv[3], int(sys.argv[4])
os.makedirs(out, exist_ok=True)
ref = None
if '--ref' in sys.argv:
    i = sys.argv.index('--ref'); ref = cv2.imread(sys.argv[i + 1]); k, ox, oy = map(float, sys.argv[i + 2:i + 5])
H, W = img.shape[:2]
nx = max(1, math.ceil((W - 80) / (T - 80))); ny = max(1, math.ceil((H - 80) / (T - 80)))
sx = (W - T) / (nx - 1) if nx > 1 else 0; sy = (H - T) / (ny - 1) if ny > 1 else 0
lines = []
for r in range(ny):
    for c in range(nx):
        x, y = int(round(c * sx)), int(round(r * sy)); t = img[y:y + T, x:x + T]
        if (t.min(axis=2) < 225).mean() < 0.002 and (t.std() < 6): continue          # 空白块跳过
        name = f'{pre}_r{r}c{c}.png'; cv2.imwrite(os.path.join(out, name), t)
        line = f'{name}: 成图区域 x={x}..{x + T}, y={y}..{y + T}'
        if ref is not None:
            x0, y0, x1, y1 = [int(round(v)) for v in ((x - ox) * k, (y - oy) * k, (x + T - ox) * k, (y + T - oy) * k)]
            X0, Y0 = max(0, x0), max(0, y0); X1, Y1 = min(ref.shape[1], x1), min(ref.shape[0], y1)
            if X1 - X0 > 40 and Y1 - Y0 > 40:
                rt = cv2.resize(ref[Y0:Y1, X0:X1], (int((X1 - X0) / k), int((Y1 - Y0) / k)), interpolation=cv2.INTER_AREA)
                rt = cv2.copyMakeBorder(rt, int((Y0 - y0) / k), 0, int((X0 - x0) / k), 0, cv2.BORDER_CONSTANT, value=(255, 255, 255))
                cv2.imwrite(os.path.join(out, name.replace('.png', '_ref.png')), rt); line += f' | 参考图对应块 {name.replace(".png", "_ref.png")}'
        lines.append(line)
open(os.path.join(out, pre + '_index.txt'), 'w').write('\n'.join(lines) + '\n')
print(pre, f'{len(lines)} 块（{ny}×{nx} 网格，边长 {T}）')
