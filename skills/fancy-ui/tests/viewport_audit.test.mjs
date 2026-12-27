import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { isCliEntry, loadPlaywright, parseArgs, safeName } from '../scripts/viewport_audit.mjs';

const scriptPath = fileURLToPath(new URL('../scripts/viewport_audit.mjs', import.meta.url));

test('parseArgs 支持 0 值参数、all 预设与非法参数报错', () => {
  const parsed = parseArgs(['--base-url', 'http://127.0.0.1:5173', '--min-touch', '0', '--wait-ms', '0', '--presets', 'all']);
  assert.equal(parsed.minTouch, 0);
  assert.equal(parsed.waitMs, 0);
  assert.equal(parsed.presets.length, 9);

  assert.throws(() => parseArgs(['--base-url', '--routes', '/']), /缺少取值/);
  assert.throws(() => parseArgs(['--base-url', 'not-a-url']), /无效的 --base-url/);
  assert.throws(() => parseArgs(['--base-url', 'http://127.0.0.1:5173', '--shots', 'invalid']), /无效的 --shots/);
});

test('safeName 对不同路由与查询串不发生文件名碰撞', () => {
  assert.notEqual(safeName('/?a=1'), safeName('/a/1'));
  assert.notEqual(safeName('/'), safeName('/root'));
});

test('isCliEntry 与真实脚本经软链接调用时均正确触发 CLI', () => {
  const tmpDir = fs.mkdtempSync(path.join(os.tmpdir(), 'fancy-ui-link test-'));
  const linkPath = path.join(tmpDir, 'viewport_audit.mjs');
  try {
    fs.symlinkSync(scriptPath, linkPath);
    assert.equal(isCliEntry(new URL('../scripts/viewport_audit.mjs', import.meta.url).href, linkPath), true);
    const out = execFileSync(process.execPath, [linkPath, '--help'], { encoding: 'utf8' });
    assert.match(out, /用法：node viewport_audit\.mjs/);
  } finally {
    fs.rmSync(tmpDir, { recursive: true, force: true });
  }
});

test('loadPlaywright 未找到依赖时列出已搜索目录', () => {
  const emptyDir = fs.mkdtempSync(path.join(os.tmpdir(), 'fancy-ui-empty-'));
  try {
    assert.throws(() => loadPlaywright({ cwd: emptyDir, nodePath: '' }), /未找到 playwright/);
  } finally {
    fs.rmSync(emptyDir, { recursive: true, force: true });
  }
});
