#!/usr/bin/env node
// 渲染命令行：node tools/render.mjs maps/nanjing.json [--png] [--pdf] [--scale 1] [--out out/]
// SVG 由 src/metromap.js 生成；PNG 用无头 Chrome 截图（字体渲染与浏览器一致），没有 Chrome 时退回 rsvg-convert。
import { readFileSync, writeFileSync, mkdirSync, existsSync, rmSync } from 'node:fs';
import { createRequire } from 'node:module';
import { execFileSync } from 'node:child_process';
import path from 'node:path';
import os from 'node:os';
import { fileURLToPath } from 'node:url';

const require = createRequire(import.meta.url);
const here = path.dirname(fileURLToPath(import.meta.url));
const MetroMap = require(path.join(here, '../src/metromap.js'));

const args = process.argv.slice(2);
const files = args.filter((a) => a.endsWith('.json'));
const flag = (n) => args.includes(n);
const opt = (n, d) => (args.includes(n) ? args[args.indexOf(n) + 1] : d);
const outDir = path.resolve(opt('--out', path.join(here, '../out')));
const scale = Number(opt('--scale', 1));
mkdirSync(outDir, { recursive: true });
// 无头 Chrome 偶尔会起不来或不出文件：最多试三次，以输出文件确实更新为准
function chrome(argv, target) {
  for (let i = 1; ; i++) {
    try {
      rmSync(target, { force: true });
      execFileSync(CHROME, ['--headless=new', '--disable-gpu', ...argv], { stdio: 'ignore', timeout: 180000 });
      if (existsSync(target)) return;
      throw new Error('Chrome 没有写出 ' + target);
    } catch (e) { if (i === 3) throw e; console.warn(`Chrome 第 ${i} 次没成功，重试`); }
  }
}
const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';

for (const file of files) {
  const map = JSON.parse(readFileSync(file, 'utf8'));
  const unplaced = Object.keys(map.stations || {}).filter((k) => map.stations[k].pin && !map.stations[k].label);
  if (unplaced.length) console.warn(`${file}：${unplaced.length} 站写了 pin 却没有 label，站名位置不会生效，先运行 tools/assign-labels.mjs（${unplaced.slice(0, 5).join('、')}…）`);
  if (/clip-path|mask|url\(/i.test(JSON.stringify(map.furniture || {}))) console.warn(`${file}：标志或文字里有 clip-path / mask / url()，渲染时会被去掉，请改成直接画出形状`);
  const { svg, model } = MetroMap.render(map, { withModel: true });
  if (flag('--check')) {
    const w = model.warnings || [];
    console.log(`标签冲突 ${w.length} 处:`, w.map((o) => `${o.name}(${o.id})@${o.pos}:${o.cost}`).join('  '));
  }
  const base = path.join(outDir, path.basename(file, '.json'));
  writeFileSync(base + '.svg', svg);
  console.log('wrote', base + '.svg', `(${map.meta.width}×${map.meta.height})`);
  if (flag('--png')) {
    const W = Math.round(Number(map.meta.width) * scale), H = Math.round(Number(map.meta.height) * scale);
    if (!(W > 0 && W <= 20000 && H > 0 && H <= 20000)) throw new Error('地图尺寸无效');
    if (existsSync(CHROME)) {
      const html = path.join(os.tmpdir(), 'metromap-' + path.basename(base) + '.render.html'); // 截图用的临时页，放系统临时目录
      // 成图以 <img> + data 地址载入：不当作 HTML 解析，也不会执行其中任何脚本
      const uri = 'data:image/svg+xml;base64,' + Buffer.from(svg, 'utf8').toString('base64');
      writeFileSync(html, `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:"><style>html,body{margin:0;background:#fff}img{display:block;width:${W}px;height:${H}px}</style><img src="${uri}">`);
      chrome(['--hide-scrollbars', '--force-device-scale-factor=1', `--window-size=${W},${H}`, `--screenshot=${base}.png`, 'file://' + html], base + '.png'); rmSync(html, { force: true });
    } else {
      execFileSync('rsvg-convert', ['-w', String(W), '-h', String(H), '-o', base + '.png', base + '.svg']);
    }
    console.log('wrote', base + '.png');
  }
  if (flag('--pdf')) {                                  // 矢量 PDF：一页，页面大小等于画幅，字体嵌入
    if (!existsSync(CHROME)) throw new Error('--pdf 需要 Google Chrome');
    const W = Math.round(Number(map.meta.width)), H = Math.round(Number(map.meta.height));
    if (!(W > 0 && W <= 19000 && H > 0 && H <= 19000)) throw new Error('地图尺寸无效');
    const html = path.join(os.tmpdir(), 'metromap-' + path.basename(base) + '.print.html');
    const uri = 'data:image/svg+xml;base64,' + Buffer.from(svg, 'utf8').toString('base64');
    const esc = (t) => String(t).replace(/[&<>"]/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' })[c]);
    writeFileSync(html, `<!doctype html><meta charset="utf-8"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; img-src data:"><title>${esc(map.meta.name || '')}</title><style>@page{size:${W}px ${H}px;margin:0}html,body{margin:0}img{display:block;width:${W}px;height:${H - 1}px}</style><img src="${uri}">`);
    chrome(['--no-pdf-header-footer', `--print-to-pdf=${base}.pdf`, 'file://' + html], base + '.pdf'); rmSync(html, { force: true });
    console.log('wrote', base + '.pdf');
  }
}
