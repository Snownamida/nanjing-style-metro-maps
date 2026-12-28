#!/usr/bin/env node
// 和上一次提交比，哪些站的位置、站名摆法变了：挪一个站，别处自动摆的站名可能跟着翻面。
// 用法: node tools/diff-labels.mjs <图名> [提交，默认 HEAD]
import { execFileSync } from 'node:child_process';
import { readFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..'), [m, rev = 'HEAD'] = process.argv.slice(2);
if (!m) { console.error('用法: node tools/diff-labels.mjs <图名> [提交]'); process.exit(1); }
const now = JSON.parse(readFileSync(path.join(root, 'maps', m + '.json'), 'utf8')).stations;
let old;
try { old = JSON.parse(execFileSync('git', ['-C', root, 'show', `${rev}:maps/${m}.json`], { maxBuffer: 1 << 28, stdio: ['ignore', 'pipe', 'ignore'] })).stations; } catch { console.log(`${rev} 里没有 maps/${m}.json，没有可比的`); process.exit(0); }
let n = 0; const say = (id, t) => { n++; console.log(`${(now[id] || old[id]).name || id}：${t}`); };
for (const id of new Set([...Object.keys(old), ...Object.keys(now)])) {
  const a = old[id], b = now[id];
  if (!a) say(id, '新增'); else if (!b) say(id, '没有了');
  else {
    const t = [], L = (s) => JSON.stringify(s.label || null);
    if (Math.hypot((a.x || 0) - (b.x || 0), (a.y || 0) - (b.y || 0)) > 0.05) t.push(`站点 (${a.x}, ${a.y}) → (${b.x}, ${b.y})`);
    if (L(a) !== L(b)) t.push(`站名 ${L(a)} → ${L(b)}`);
    if (a.name !== b.name || a.en !== b.en) t.push(`文字 ${a.name} / ${a.en} → ${b.name} / ${b.en}`.replace(/\n/g, '⏎'));
    if (t.length) say(id, t.join('；'));
  }
}
console.log(n ? `${n} 站有变化` : '没有变化');
