#!/usr/bin/env python3
"""南京地铁风格的巴黎轨道交通全图（地铁、RER、市郊铁路、有轨电车、奥利机场内线、C1 缆车、蒙马特缆车，47 条线 501 站）。

范围和 RATP 官方图一样，郊外断开并标明去向。走线是手工设计的：坐标、枢纽、号牌写在 paris_full_design.py（地铁部分的定点沿用 paris_design.py），
站名位置写在 paris_full_labels.py，译名写在 paris_full_names.py。
依次运行：paris_full_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名 → 按 NUDGE 挪几个像素。
运行: python3 maps/build/paris_full.py  →  maps/paris-full.json（要先有 maps/paris.json）
"""
import json, os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..'); M = os.path.join(R, 'maps', 'paris-full.json')
run = lambda *c: subprocess.run(c, cwd=R, check=True)
run(sys.executable, os.path.join(H, 'paris_full_draw.py'))
for t in ('fix-corner-stations', 'assign-labels'): run('node', f'tools/{t}.mjs', 'maps/paris-full.json')
from paris_full_labels import NUDGE
m = json.load(open(M))
for k, (dx, dy) in NUDGE.items():
    for f in ('label', 'pin'):
        s = m['stations'][k].get(f)
        if isinstance(s, dict) and 'dx' in s: s['dx'] = round(s['dx'] + dx, 1); s['dy'] = round(s['dy'] + dy, 1)
json.dump(m, open(M, 'w'), ensure_ascii=False, indent=1)
