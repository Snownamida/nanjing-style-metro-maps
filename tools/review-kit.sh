#!/bin/bash
# 生成一轮评审材料：重建数据 → 渲染 → 自检 → 核对 → 全图分块、总览、站序表和评审说明。城市清单在 maps/build/maps.json。
# 用法: tools/review-kit.sh <输出目录> [图名 …]        不写图名就做全部，例如 tools/review-kit.sh /tmp/r1 kyoto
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
: > "$OUT/auto-checks.txt"
while read -r m build tile; do
  echo "$m …" >&2
  [ "$build" = - ] || python3 "maps/build/$build" > /dev/null
  node tools/render.mjs "maps/$m.json" --png > /dev/null
  {
    echo "== $m"; node tools/check-capsules.mjs "maps/$m.json"
    node tools/check-labels.mjs "maps/$m.json" "$OUT/chk-$m" > /dev/null; python3 tools/check_labels.py "$OUT/chk-$m" | { grep -v "参考 " || true; }
    [ ! -f "maps/build/${build%.py}_check.py" ] || python3 "maps/build/${build%.py}_check.py"
  } >> "$OUT/auto-checks.txt" 2>&1
  ref=()
  [ "$m" != nanjing ] || ref=(--ref reference/nanjing-official-2026-09.jpg 1 0 0)
  [ "$m" != paris ] || [ -z "$RATP" ] || ref=(--ref "$RATP" 1.2626 -158 429)
  python3 tools/tiles.py "out/$m.png" "$OUT" "$m" "$tile" "${ref[@]}"
  magick "out/$m.png" -resize 1600x "$OUT/${m}_overview.jpg"
  python3 tools/review-brief.py "$m" "$OUT"
done <<< "$LIST"
cat "$OUT/auto-checks.txt"
