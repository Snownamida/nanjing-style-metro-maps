#!/usr/bin/env python3
"""南京地铁风格的里昂轨道交通图（地铁 A–D、缆车 F1/F2、电车 T1–T7、机场快线 RX，147 站）。

走线是手工设计的，坐标、站名位置都写在 lyon_design.py；站序来自 OpenStreetMap。
依次运行：lyon_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名 → lyon_check.py 核对交叉和过河。
运行: python3 maps/build/lyon.py  →  maps/lyon.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, 'lyon_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/lyon.json'], ['node', 'tools/assign-labels.mjs', 'maps/lyon.json'], [sys.executable, os.path.join(H, 'lyon_check.py')]):
    subprocess.run(c, cwd=R, check=True)
