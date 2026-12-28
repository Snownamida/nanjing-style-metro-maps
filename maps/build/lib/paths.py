"""仓库里几个固定位置。脚本都由 maps/build/run.py 启动，它把 maps/build 放进模块搜索路径。"""
import json, os
BUILD = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(BUILD)); MAPS = os.path.join(ROOT, 'maps'); REF = os.path.join(ROOT, 'reference')


def ref(city, name): return os.path.join(REF, city, name)
def load(path): return json.load(open(path))
def save(path, data): json.dump(data, open(path, 'w'), ensure_ascii=False, indent=1)
