// 列出每条线的每一个拐点：在哪个站上 / 哪两站之间、转了多少度、前后两段各多长
import { readFileSync } from 'node:fs';
import { createRequire } from 'node:module';
const require = createRequire(import.meta.url);
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const MetroMap = require(path.join(path.dirname(fileURLToPath(import.meta.url)), '../src/metromap.js'));
const map = JSON.parse(readFileSync(process.argv[2], 'utf8'));
const { model } = MetroMap.render(map, { withModel: true });
const DIR = ['东', '东南', '南', '西南', '西', '西北', '北', '东北'];
const zh = (id) => (model.stations[id].name || id).replace(/\n/g, '');
let n = 0;
for (const L of model.lines) {
  const P = L.pts, dir = (a, b) => { const k = Math.round(Math.atan2(b.y - a.y, b.x - a.x) * 4 / Math.PI); return DIR[(k + 8) % 8]; };
  const out = [];
  for (let i = 1; i + 1 < P.length; i++) {
    const d1 = dir(P[i - 1], P[i]), d2 = dir(P[i], P[i + 1]); if (d1 === d2) continue;
    let t = Math.abs(Math.atan2(P[i].y - P[i - 1].y, P[i].x - P[i - 1].x) - Math.atan2(P[i + 1].y - P[i].y, P[i + 1].x - P[i].x)) * 180 / Math.PI; if (t > 180) t = 360 - t;
    let a = i - 1, b = i + 1; while (a > 0 && !P[a].s) a--; while (b < P.length - 1 && !P[b].s) b++;
    const where = P[i].s ? `在「${zh(P[i].s)}」站上` : `${zh(P[a].s || P[0].s || '')}—${zh(P[b].s || '')} 之间`;
    out.push(`${d1}→${d2} ${Math.round(t)}°  ${where}  (${P[i].x.toFixed(0)},${P[i].y.toFixed(0)})`); n++;
  }
  console.log(`\n## ${L.id}${L.branchOf ? ' 支线' : ''}（${out.length} 个拐）`); out.forEach((o) => console.log('  ' + o));
}
console.log('\n合计', n);
