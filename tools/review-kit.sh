#!/bin/bash
# 生成一轮评审材料：重建数据 → 渲染 → 自检 → 核对 → 全图分块、总览、站序表和评审说明。城市清单在 maps/build/maps.json。
# 用法: tools/review-kit.sh <输出目录> [图名 …]        不写图名就做全部，例如 tools/review-kit.sh /tmp/r1 kyoto
# 每张图的自检输出会和定稿时的基线（maps/build/baseline/）比，只有基线里没有的才需要解释。定稿后用 ACCEPT=1 更新基线。
# 环境变量 RATP=<RATP 300dpi 位图>：巴黎地铁图同时切出官方图的对应分块
set -e -o pipefail
cd "$(dirname "$0")/.."
OUT="${1:?用法: tools/review-kit.sh <输出目录> [图名 …]}"; shift; mkdir -p "$OUT"
LIST=$(python3 - "$@" <<'PY'
import json, sys
M = json.load(open('maps/build/maps.json')); want = sys.argv[1:]; bad = set(want) - {m['map'] for m in M}
if bad: sys.exit('清单里没有：' + '、'.join(sorted(bad)))
for m in M:
    if not want or m['map'] in want: print(m['map'], m['build'] or '-', m['tile'])
PY
)
: > "$OUT/auto-checks.txt"; BASE=maps/build/baseline; mkdir -p "$BASE"; export PYTHONHASHSEED=0      # 集合的打印次序固定下来，才能逐行比
magick out/nanjing.png -resize 1900x "$OUT/style-nanjing.jpg"          # 风格参照
while read -r m build tile; do
  echo "$m …" >&2
  {
    [ "$build" = - ] || python3 "maps/build/$build"                                        # 画图脚本自己的警告也要看：不是横竖斜、两线对不上……
    node tools/render.mjs "maps/$m.json" --png | { grep -v "^wrote" || true; }
    node tools/check-capsules.mjs "maps/$m.json"
    node tools/check-labels.mjs "maps/$m.json" "$OUT/chk-$m" > /dev/null; python3 tools/check_labels.py "$OUT/chk-$m" | { grep -v "参考 " || true; }
    [ ! -f "maps/build/${build%.py}_check.py" ] || python3 "maps/build/${build%.py}_check.py"
  } 2>&1 | awk '!seen[$0]++' > "$OUT/check-$m.txt" || { cat "$OUT/check-$m.txt"; exit 1; }
  {
    echo "== $m"
    if [ -n "$ACCEPT" ]; then cp "$OUT/check-$m.txt" "$BASE/$m.txt"; echo "已记为基线"
    elif [ ! -f "$BASE/$m.txt" ]; then echo "没有基线，全部要看："; cat "$OUT/check-$m.txt"
    elif cmp -s "$BASE/$m.txt" "$OUT/check-$m.txt"; then echo "自检和基线一致"
    else echo "和基线不同（< 基线  > 现在）："; diff "$BASE/$m.txt" "$OUT/check-$m.txt" | grep '^[<>]' || true; fi
  } >> "$OUT/auto-checks.txt"
  ref=()
  [ "$m" != nanjing ] || [ ! -f reference/nanjing-official-2026-09.jpg ] || ref=(--ref reference/nanjing-official-2026-09.jpg 1 0 0)
  [ "$m" != paris ] || [ -z "$RATP" ] || ref=(--ref "$RATP" 1.2626 -158 429)
  python3 tools/tiles.py "out/$m.png" "$OUT" "$m" "$tile" "${ref[@]}"
  magick "out/$m.png" -resize 1600x "$OUT/${m}_overview.jpg"
  python3 tools/review-brief.py "$m" "$OUT"
done <<< "$LIST"
cat "$OUT/auto-checks.txt"
