#!/usr/bin/env node
// 把 maps/*.json 打包成 editor/maps.js，这样直接双击 editor/index.html（file://）也能加载示例。
import { readdirSync, readFileSync, writeFileSync } from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
const root = path.join(path.dirname(fileURLToPath(import.meta.url)), '..');
const list = JSON.parse(readFileSync(path.join(root, 'maps/build/maps.json'), 'utf8')), order = list.map((m) => m.map), draft = new Set(list.filter((m) => m.draft).map((m) => m.map)); // 城市清单；草稿不打包
const files = readdirSync(path.join(root, 'maps')).filter((f) => f.endsWith('.json')).map((f) => f.replace(/\.json$/, '')).filter((f) => !draft.has(f));
files.sort((a, b) => (order.indexOf(a) + 99) % 99 - (order.indexOf(b) + 99) % 99 || a.localeCompare(b));
const out = {};
for (const f of files) out[f] = JSON.parse(readFileSync(path.join(root, 'maps', f + '.json'), 'utf8'));
writeFileSync(path.join(root, 'editor', 'maps.js'), 'window.METRO_MAPS = ' + JSON.stringify(out) + ';\n');
console.log('editor/maps.js ←', files.join(', '));

// 另外生成一个完全自包含的单文件版本（渲染器 + 示例都内联），拷到哪里都能直接打开。
const html = readFileSync(path.join(root, 'editor', 'index.html'), 'utf8');
const lib = readFileSync(path.join(root, 'src', 'metromap.js'), 'utf8');
const safe = (s) => s.replace(/<\/script/gi, '<\\/script');
const standalone = html
  .replace('<script src="../src/metromap.js"></script>', () => '<script>\n' + safe(lib) + '\n</script>')
  .replace('<script src="maps.js"></script>', () => '<script>window.METRO_MAPS = ' + safe(JSON.stringify(out)) + ';</script>');
writeFileSync(path.join(root, 'editor', 'standalone.html'), standalone);
console.log('editor/standalone.html（单文件版）');
