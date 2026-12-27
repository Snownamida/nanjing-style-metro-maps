#!/usr/bin/env python3
"""把参考图与成图的同一区域并排放大，便于逐处核对。
用法: python3 tools/cmp-crop.py <参考图> <成图> <输出.png> x y w h [倍数]"""
import sys, cv2, numpy as np
ref, me, out = cv2.imread(sys.argv[1]), cv2.imread(sys.argv[2]), sys.argv[3]
x, y, w, h = map(int, sys.argv[4:8]); k = float(sys.argv[8]) if len(sys.argv) > 8 else 3
def crop(im):
    c = np.full((h, w, 3), 255, np.uint8); t = im[max(0, y):y + h, max(0, x):x + w]; c[:t.shape[0], :t.shape[1]] = t
    return cv2.resize(c, None, fx=k, fy=k, interpolation=cv2.INTER_CUBIC)
a, b = crop(ref), crop(me)
cv2.imwrite(out, np.hstack([a, np.full((a.shape[0], 12, 3), (0, 0, 255), np.uint8), b]))
