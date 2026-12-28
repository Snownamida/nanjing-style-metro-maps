// 用无头 Chrome 出 PNG / PDF。以输出文件写完整为准，写完就结束这个 Chrome：
// 有的版本截图早已写好，退出时却要卡十几秒，还可能返回非零。每次用独立的临时用户目录，几张图可以同时渲染。
import { spawn } from 'node:child_process';
import { existsSync, mkdtempSync, openSync, readSync, fstatSync, closeSync, rmSync } from 'node:fs';
import path from 'node:path';
import os from 'node:os';
export const CHROME = '/Applications/Google Chrome.app/Contents/MacOS/Google Chrome';
const sleep = (ms) => new Promise((r) => setTimeout(r, ms));
// PNG 以 IEND 块结尾，PDF 以 %%EOF 结尾
function complete(file) {
  if (!existsSync(file)) return false;
  const fd = openSync(file, 'r');
  try {
    const n = fstatSync(fd).size, b = Buffer.alloc(Math.min(16, n));
    readSync(fd, b, 0, b.length, n - b.length);
    return b.includes(file.endsWith('.pdf') ? '%%EOF' : 'IEND');
  } finally { closeSync(fd); }
}
export async function chrome(argv, target, limit = 180000) {
  for (let i = 1; ; i++) {
    rmSync(target, { force: true });
    const profile = mkdtempSync(path.join(os.tmpdir(), 'metromap-chrome-'));
    const p = spawn(CHROME, ['--headless=new', '--disable-gpu', '--no-first-run', `--user-data-dir=${profile}`, ...argv], { stdio: 'ignore' });
    let gone = false; const exit = new Promise((r) => { p.on('exit', () => { gone = true; r(); }); p.on('error', () => { gone = true; r(); }); });
    for (const t0 = Date.now(); !gone && !complete(target) && Date.now() - t0 < limit;) await sleep(100);
    const ok = complete(target);
    if (!gone) { p.kill('SIGKILL'); await exit; }
    await sleep(100);
    try { rmSync(profile, { recursive: true, force: true, maxRetries: 5, retryDelay: 200 }); } catch { /* 子进程还没退干净，留给系统清理 */ }
    if (ok) return;
    if (i === 3) throw new Error('Chrome 没有写出 ' + target);
    console.warn(`Chrome 第 ${i} 次没成功，重试`);
  }
}
