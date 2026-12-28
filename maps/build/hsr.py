#!/usr/bin/env python3
"""南京地铁风格的中国高速铁路图（城市级，388 个站点，截至 2026-12-28 调图）。

走线是手工设计的，坐标、线网、站名位置都写在 hsr_design.py。
依次运行：hsr_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名。
运行: python3 maps/build/hsr.py  →  maps/hsr.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, 'hsr_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/hsr.json'], ['node', 'tools/assign-labels.mjs', 'maps/hsr.json']):
    subprocess.run(c, cwd=R, check=True)
