#!/usr/bin/env python3
"""南京地铁风格的北京轨道交通图（1–19、22 号线，昌平、亦庄、房山、燕房、S1、西郊、T1、两条机场线，440 站）。

走线是手工设计的，坐标、站名位置都写在 beijing_design.py；站序对过官方线网图。
依次运行：beijing_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名 → beijing_check.py 核对交叉和过河。
运行: python3 maps/build/beijing.py  →  maps/beijing.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, 'beijing_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/beijing.json'], ['node', 'tools/assign-labels.mjs', 'maps/beijing.json'], [sys.executable, os.path.join(H, 'beijing_check.py')]):
    subprocess.run(c, cwd=R, check=True)
