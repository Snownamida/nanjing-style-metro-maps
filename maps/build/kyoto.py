#!/usr/bin/env python3
"""南京地铁风格的京都轨道交通图（地铁 2 条，JR、阪急、近铁、京阪、岚电、叡电、嵯峨野观光小火车，加 3 条缆车，共 20 条线 148 站）。

走线是手工设计的，坐标、站名位置都写在 kyoto_design.py；站序来自 OpenStreetMap。
依次运行：kyoto_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名 → kyoto_check.py 核对站序、交叉和过河。
运行: python3 maps/build/kyoto.py  →  maps/kyoto.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, 'kyoto_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/kyoto.json'], ['node', 'tools/assign-labels.mjs', 'maps/kyoto.json'], [sys.executable, os.path.join(H, 'kyoto_check.py')]):
    subprocess.run(c, cwd=R, check=True)
