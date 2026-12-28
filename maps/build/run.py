#!/usr/bin/env python3
"""重新生成一张图的数据：连线 → 拐点站挪到圆弧上 → 摆其余站名 → 核对。

  python3 maps/build/run.py <图名>            例如 kyoto、paris-full；写出 maps/<图名>.json
  python3 maps/build/run.py <图名> check      只核对
  python3 maps/build/run.py <图名> build      只生成，不核对

每张图一个目录 maps/build/<图名>/（横线写成下划线）：
  design.py  手写的设计：坐标、并排、站名位置、河道、图例
  names.py   站名（新图的外文名在 reference/<图名>/net.json）
  draw.py    照设计连线。没有这个文件的用共用引擎 lib/engine.py
  check.py   核对。没有这个文件、又用共用引擎的，用 lib/netcheck.py
  base.py    画之前的准备（只有巴黎）；post.py 摆完站名之后的微调（只有巴黎全图）
南京没有目录，直接改 maps/nanjing.json。
"""
import os, subprocess, sys
BUILD = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(BUILD, '..', '..')


def main(name, what='all'):
    c = name.replace('-', '_'); d = os.path.join(BUILD, c); has = lambda f: os.path.exists(os.path.join(d, f + '.py')); env = dict(os.environ, PYTHONPATH=BUILD)
    if not os.path.isdir(d): sys.exit(f'{name} 没有生成脚本' + ('，直接改 maps/nanjing.json' if name == 'nanjing' else ''))
    run = lambda *a: subprocess.run(a, cwd=ROOT, check=True, env=env)
    if what in ('all', 'build'):
        if has('base'): run(sys.executable, '-m', c + '.base')
        if c == 'paris': run(sys.executable, 'tools/topology/extract.py')
        run(sys.executable, '-m', c + '.draw') if has('draw') else run(sys.executable, '-c', f'from lib import engine; engine.build({c!r})')
        for t in ('fix-corner-stations', 'assign-labels'): run('node', f'tools/{t}.mjs', f'maps/{name}.json')
        if has('post'): run(sys.executable, '-m', c + '.post')
    if what in ('all', 'check'):
        if has('check'): run(sys.executable, '-m', c + '.check')
        elif not has('draw'): run(sys.executable, '-c', f'from lib import netcheck; netcheck.run({c!r})')


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3): sys.exit(__doc__)
    try: main(*sys.argv[1:])
    except subprocess.CalledProcessError as e: sys.exit(e.returncode)
