#!/usr/bin/env python3
"""PDF 和 PNG 画得一样吗：有的问题只在 PDF 里出现（例如标志里的遮罩被画成白线）。需要 pdftoppm（poppler）。

用法: python3 tools/check-pdf.py [图名 …]      不写就查 out/ 里全部
把 PDF 按 PNG 的尺寸栅格化后比。PDF 页面取整会带来一两像素的整体错位，所以容许 3 像素以内的位移。
"""
import glob, os, subprocess, sys, tempfile, cv2, numpy as np
O = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'out'); bad = 0
for m in sys.argv[1:] or sorted(os.path.basename(f)[:-4] for f in glob.glob(O + '/*.pdf')):
    a = cv2.imread(f'{O}/{m}.png'); h, w = a.shape[:2]
    with tempfile.TemporaryDirectory() as t:
        subprocess.run(['pdftoppm', '-png', '-singlefile', '-scale-to-x', str(w), '-scale-to-y', str(h), f'{O}/{m}.pdf', t + '/p'], check=True); b = cv2.imread(t + '/p.png')
    k = np.ones((7, 7), np.uint8); miss = lambda x, y: ((x.astype(int) > cv2.dilate(y, k).astype(int) + 60) | (x.astype(int) < cv2.erode(y, k).astype(int) - 60)).any(2)
    d = miss(a, b) | miss(b, a)                                   # 一张图上的颜色，另一张图 3 像素之内找不到
    n, _, st, _ = cv2.connectedComponentsWithStats(d.astype(np.uint8)); big = [tuple(int(v) for v in s[:4]) for s in st[1:] if s[4] > 12 and min(s[2], s[3]) > 1]
    bad += len(big); print(f'{m}：' + (f'{len(big)} 处不同（x, y, 宽, 高）{big[:8]}' if big else '一致'))
sys.exit(bool(bad))
