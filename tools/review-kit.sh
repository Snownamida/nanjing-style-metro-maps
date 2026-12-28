#!/bin/bash
# 生成一轮评审材料：重建数据 → 渲染 → 自检 → 全图分块（含官方参考图的对应分块）。
# 用法: tools/review-kit.sh <输出目录> [RATP 300dpi 位图]
set -e
cd "$(dirname "$0")/.."
OUT="$1"; RATP="$2"; mkdir -p "$OUT"
for m in beijing paris paris_full lyon osaka kyoto tokyo hsr mars; do python3 maps/build/$m.py > /dev/null; done
node tools/render.mjs maps/nanjing.json maps/beijing.json maps/paris.json maps/paris-full.json maps/lyon.json maps/osaka.json maps/kyoto.json maps/tokyo.json maps/hsr.json maps/mars.json --png > /dev/null
{
  node tools/check-capsules.mjs maps/nanjing.json maps/beijing.json maps/paris.json maps/paris-full.json maps/lyon.json maps/osaka.json maps/kyoto.json maps/tokyo.json maps/hsr.json maps/mars.json
  for m in nanjing beijing paris paris-full lyon osaka kyoto tokyo hsr mars; do
    echo "== $m 标签自检"; node tools/check-labels.mjs maps/$m.json "$OUT/chk-$m" > /dev/null; python3 tools/check_labels.py "$OUT/chk-$m" | grep -v "参考 " ;
  done
} > "$OUT/auto-checks.txt" 2>&1
python3 tools/tiles.py out/nanjing.png "$OUT" nanjing 1300 --ref reference/nanjing-official-2026-09.jpg 1 0 0
if [ -n "$RATP" ]; then python3 tools/tiles.py out/paris.png "$OUT" paris 1300 --ref "$RATP" 1.2626 -158 429; else python3 tools/tiles.py out/paris.png "$OUT" paris 1300; fi
python3 tools/tiles.py out/paris-full.png "$OUT" paris-full 1150
python3 tools/tiles.py out/beijing.png "$OUT" beijing 1150
python3 tools/tiles.py out/lyon.png "$OUT" lyon 1150
python3 tools/tiles.py out/osaka.png "$OUT" osaka 1150
python3 tools/tiles.py out/kyoto.png "$OUT" kyoto 1150
python3 tools/tiles.py out/tokyo.png "$OUT" tokyo 1150
python3 tools/tiles.py out/hsr.png "$OUT" hsr 1150
python3 tools/tiles.py out/mars.png "$OUT" mars 1350
for m in nanjing beijing paris paris-full lyon osaka kyoto tokyo hsr mars; do magick out/$m.png -resize 1600x "$OUT/${m}_overview.jpg"; done
cat "$OUT/auto-checks.txt"
