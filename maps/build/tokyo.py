#!/usr/bin/env python3
"""南京地铁风格的东京地铁图（东京地下铁 9 条线、都营地铁 4 条线、JR 山手线，229 站）。

走线是手工设计的，坐标、站名位置都写在 tokyo_design.py；站序和轨道来自 OpenStreetMap。
依次运行：tokyo_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆站名 → tokyo_check.py 核对站序、交叉和过河。
运行: python3 maps/build/tokyo.py  →  maps/tokyo.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, 'tokyo_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/tokyo.json'], ['node', 'tools/assign-labels.mjs', 'maps/tokyo.json'], [sys.executable, os.path.join(H, 'tokyo_check.py')]):
    subprocess.run(c, cwd=R, check=True)
