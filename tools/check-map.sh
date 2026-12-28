#!/bin/bash
# 一张图：重建 → 渲染 PNG → 全部自检和核对。任何一步出错就停，退出码非 0。review-kit.sh 调用它（要单独成文件，出错即停才管用）。
# 用法: tools/check-map.sh <图名> <自检图目录>
set -e -o pipefail
cd "$(dirname "$0")/.."; m="$1"; chk="$2"; dir="maps/build/${m//-/_}"; export PYTHONHASHSEED=0
if [ -d "$dir" ]; then python3 maps/build/run.py "$m" build; fi                 # 画图脚本自己的警告也要看：不是横竖斜、两线对不上……
node tools/render.mjs "maps/$m.json" --png | { grep -v "^wrote" || true; }
node tools/check-capsules.mjs "maps/$m.json"
node tools/check-labels.mjs "maps/$m.json" "$chk" > /dev/null
python3 tools/check_labels.py "$chk" | { grep -v "参考 " || true; }
if [ -d "$dir" ]; then python3 maps/build/run.py "$m" check; fi
