#!/bin/bash
# 生成一轮评审材料：重建数据 → 渲染 → 自检 → 核对 → 全图分块、总览、站序表和评审说明。城市清单在 maps/build/maps.json。
# 用法: tools/review-kit.sh <输出目录> [图名 …]        不写图名就做全部已定稿的（清单里标 draft 的草稿要点名才做），例如 tools/review-kit.sh /tmp/r1 kyoto
# 每张图的自检输出会和定稿时的基线（maps/build/baseline/）比，只有基线里没有的才需要解释。定稿后用 ACCEPT=1 更新基线。
# 环境变量 JOBS=<几张同时做>，默认 6；RATP=<RATP 300dpi 位图>：巴黎地铁图同时切出官方图的对应分块
set -e -o pipefail
cd "$(dirname "$0")/.."
OUT="${1:?用法: tools/review-kit.sh <输出目录> [图名 …]}"; shift; mkdir -p "$OUT"; OUT="$(cd "$OUT" && pwd)"
LIST=$(python3 - "$@" <<'PY'
import json, sys
M = json.load(open('maps/build/maps.json')); want = sys.argv[1:]; bad = set(want) - {m['map'] for m in M}
if bad: sys.exit('清单里没有：' + '、'.join(sorted(bad)))
for m in M:
    if m['map'] in want or not want and not m.get('draft'): print(m['map'], m['tile'])
PY
)
export OUT ACCEPT RATP PYTHONHASHSEED=0 BASE=maps/build/baseline; mkdir -p "$BASE"
magick out/nanjing.png -resize 1900x "$OUT/style-nanjing.jpg"          # 风格参照
one() {                                                                # 一张图：输出写进自己的文件，最后按清单次序拼
  m="$1"; tile="$2"
  if ! tools/check-map.sh "$m" "$OUT/chk-$m" 2>&1 | awk '!seen[$0]++' > "$OUT/check-$m.txt"; then cat "$OUT/check-$m.txt"; echo "$m 没有跑完；它的基线没有动" >&2; return 1; fi
  {
    echo "== $m"
    if [ -n "$ACCEPT" ]; then cp "$OUT/check-$m.txt" "$BASE/$m.txt"; echo "已记为基线"
    elif [ ! -f "$BASE/$m.txt" ]; then echo "没有基线，全部要看："; cat "$OUT/check-$m.txt"
    elif cmp -s "$BASE/$m.txt" "$OUT/check-$m.txt"; then echo "自检和基线一致"
    else echo "和基线不同（< 基线  > 现在）："; diff "$BASE/$m.txt" "$OUT/check-$m.txt" | grep '^[<>]' || true; fi
  } > "$OUT/auto-$m.txt"
  ref=()
  [ "$m" != nanjing ] || [ ! -f reference/nanjing-official-2026-09.jpg ] || ref=(--ref reference/nanjing-official-2026-09.jpg 1 0 0)
  [ "$m" != paris ] || [ -z "$RATP" ] || ref=(--ref "$RATP" 1.2626 -158 429)
  python3 tools/tiles.py "out/$m.png" "$OUT" "$m" "$tile" "${ref[@]}"
  magick "out/$m.png" -resize 1600x "$OUT/${m}_overview.jpg"
  python3 tools/review-brief.py "$m" "$OUT"
}
export -f one
run() { xargs -P "${JOBS:-6}" -L 1 bash -c 'set -e -o pipefail; one "$1" "$2"' _; }
{ grep -v '^paris-full ' <<< "$LIST" || true; } | run                               # 巴黎全图要用巴黎地铁的结果，放在后面做
{ grep '^paris-full ' <<< "$LIST" || true; } | run
: > "$OUT/auto-checks.txt"; while read -r m _; do cat "$OUT/auto-$m.txt" >> "$OUT/auto-checks.txt"; done <<< "$LIST"
cat "$OUT/auto-checks.txt"
