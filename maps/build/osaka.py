#!/usr/bin/env python3
"""南京地铁风格的大阪地铁图（Osaka Metro 9 条线，加直通的北大阪急行、近铁京阪奈线，121 站）。

走线是手工设计的，坐标、站名位置都写在 osaka_design.py；站序来自 OpenStreetMap。
依次运行：osaka_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名 → osaka_check.py 核对交叉和过河。
运行: python3 maps/build/osaka.py  →  maps/osaka.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, 'osaka_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/osaka.json'], ['node', 'tools/assign-labels.mjs', 'maps/osaka.json'], [sys.executable, os.path.join(H, 'osaka_check.py')]):
    subprocess.run(c, cwd=R, check=True)
