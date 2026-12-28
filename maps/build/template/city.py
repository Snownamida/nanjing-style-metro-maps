#!/usr/bin/env python3
"""@NAME@。走线是手工设计的，坐标、站名位置都写在 @CITY@_design.py；站序来自 OpenStreetMap。
依次运行：@CITY@_draw.py 连线 → fix-corner-stations 把拐点站挪到圆弧上 → assign-labels 摆其余站名。核对另跑 @CITY@_check.py（review-kit.sh 会一并跑）。
运行: python3 maps/build/@CITY@.py  →  maps/@CITY@.json
"""
import os, subprocess, sys
H = os.path.dirname(os.path.abspath(__file__)); R = os.path.join(H, '..', '..')
for c in ([sys.executable, os.path.join(H, '@CITY@_draw.py')], ['node', 'tools/fix-corner-stations.mjs', 'maps/@CITY@.json'], ['node', 'tools/assign-labels.mjs', 'maps/@CITY@.json']):
    subprocess.run(c, cwd=R, check=True)
