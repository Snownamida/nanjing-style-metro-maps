#!/usr/bin/env node
// 像素级标签自检：把“站名”和“线路/车站/徽标/图标”分开渲染成两张图，再交给 check_labels.py 逐站比对。
// 用法: node tools/check-labels.mjs maps/paris.json [输出目录]
import { readFileSync, writeFileSync, mkdirSync } from 'node:fs';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';
const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const MetroMap = require(path.join(here, '../src/metromap.js'));
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const file = process.argv[2];
const out = path.resolve(process.argv[3] || path.join(os.tmpdir(), 'metromap-check'));
mkdirSync(out, { recursive: true });
const map = JSON.parse(readFileSync(file, 'utf8'));
const W = Math.round(Number(map.meta.width)), H = Math.round(Number(map.meta.height));
if (!(W > 0 && W <= 20000 && H > 0 && H <= 20000)) throw new Error('地图尺寸无效');
function shot(svg, name) {
  const html = path.join(out, name + '.html');
  const uri = 'data:image/svg+xml;base64,' + Buffer.from(svg, 'utf8').toString('base64');
  writeFileSync(html, `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:"><style>html,body{margin:0;background:#fff}img{display:block;width:${W}px;height:${H}px}</style><img src="${uri}">`);
  execFileSync(CHROME, ['--headless=new', '--disable-gpu', '--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${W},${H}`, `--screenshot=${path.join(out, name + '.png')}`, 'file://' + html], { stdio: 'ignore' });
}
const base = MetroMap.render(map, { layers: ['lines', 'transfers', 'stations', 'badges', 'icons'], background: '#ffffff', withModel: true });
shot(base.svg, 'base');
shot(MetroMap.render(map, { layers: ['labels'], background: '#ffffff' }), 'labels');
const boxes = Object.values(base.model.stations).filter((s) => s._label).map((s) => ({
  id: s.id, name: s.name, x: s.x, y: s.y, pos: s._label.pos || null, fixed: !!(s.label && s.label.dx != null),
  prefer: (s.label && s.label.prefer) || null, box: [s._label.x0, s._label.y0, s._label.x1, s._label.y1] }));
writeFileSync(path.join(out, 'boxes.json'), JSON.stringify(boxes));
console.log(out);
