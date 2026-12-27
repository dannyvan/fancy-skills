#!/usr/bin/env node
/**
 * fancy-ui 通用多视口与弹窗防穿透自动化巡检脚本
 *
 * 依赖：调用环境或目标项目中已安装 playwright（或 @playwright/test / playwright-core）。
 * 用法：
 *   node <skill>/scripts/viewport_audit.mjs --base-url http://127.0.0.1:5173 --routes /,/items --out-dir .agent-scratch/ui-audit
 */

import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';
import { fileURLToPath, pathToFileURL } from 'node:url';

export const VIEWPORT_PRESETS = {
  'duo-cover-portrait': { label: '折叠屏外屏短竖屏', width: 382, height: 600, hasTouch: true, isMobile: true },
  'duo-cover-landscape': { label: '折叠屏外屏超矮横屏', width: 594, height: 382, hasTouch: true, isMobile: true },
  'phone-portrait': { label: '主力直板手机竖屏', width: 402, height: 874, hasTouch: true, isMobile: true },
  'duo-inner-portrait': { label: '折叠屏内屏竖屏', width: 669, height: 885, hasTouch: true, isMobile: false },
  'duo-inner-landscape': { label: '折叠屏内屏横屏', width: 910, height: 600, hasTouch: true, isMobile: false },
  'tablet-portrait': { label: '平板竖屏', width: 820, height: 1180, hasTouch: true, isMobile: false },
  'tablet-landscape': { label: '平板横屏', width: 1180, height: 820, hasTouch: true, isMobile: false },
  laptop: { label: '笔记本桌面', width: 1440, height: 900, hasTouch: false, isMobile: false },
  'desktop-27': { label: '27 寸超宽屏', width: 2560, height: 1440, hasTouch: false, isMobile: false },
};

const DEFAULT_PRESETS = [
  'duo-cover-portrait',
  'phone-portrait',
  'duo-inner-portrait',
  'duo-inner-landscape',
  'tablet-portrait',
  'tablet-landscape',
  'laptop',
  'desktop-27',
];

const DEFAULT_TOUCH_SELECTOR =
  'nav a, nav button, [role="navigation"] a, [role="navigation"] button, body > header a, body > header button, [role="banner"] a, [role="banner"] button';
const VALID_SHOTS = new Set(['none', 'failures', 'key', 'all']);
const PLAYWRIGHT_PACKAGES = ['playwright', '@playwright/test', 'playwright-core'];

function printHelp() {
  console.log(`用法：node viewport_audit.mjs --base-url <URL> [选项]

选项：
  --base-url <url>          待巡检站点根地址（必填，如 http://127.0.0.1:5173）
  --routes <list>           逗号分隔的路由列表（默认 /）
  --presets <list>          逗号分隔的视口预设名（默认 8 组标准视口；传 all 含外屏超矮横屏共 9 组）
  --dialog-trigger <sel>    可选：在每个路由尝试点击打开弹窗的 CSS 选择器，并测试防滚动穿透
  --pwa-safe-area           注入模拟 PWA 独立模式标记与四向安全区变量（需项目使用 --safe-* 变量）
  --touch-selector <sel>    触控热区检查选择器（默认导航与顶栏主交互元素）
  --min-touch <px>          触控热区最小边长阈值（默认 40）
  --wait-ms <ms>            路由稳定等待时间（默认 400）
  --out-dir <dir>           截图与报告输出目录（不传则仅输出检查结果不落盘截图）
  --shots <mode>            截图策略：none | failures | key | all（默认 key）
  --json                    以 JSON 格式输出完整报告
  --help                    显示本帮助

可用预设：
${Object.entries(VIEWPORT_PRESETS).map(([k, v]) => `  ${k.padEnd(21)} ${v.width}x${v.height}  ${v.label}`).join('\n')}`);
}

function readNextValue(argv, index, flag) {
  const val = argv[index + 1];
  if (val === undefined || val.startsWith('--')) {
    throw new Error(`参数 ${flag} 缺少取值`);
  }
  return val;
}

export function parseArgs(argv) {
  const args = {
    baseUrl: '',
    routes: ['/'],
    presets: [...DEFAULT_PRESETS],
    dialogTrigger: '',
    pwaSafeArea: false,
    touchSelector: DEFAULT_TOUCH_SELECTOR,
    minTouch: 40,
    waitMs: 400,
    outDir: '',
    shots: 'key',
    json: false,
    help: false,
  };
  for (let i = 0; i < argv.length; i += 1) {
    const a = argv[i];
    if (a === '--help' || a === '-h') args.help = true;
    else if (a === '--base-url') { args.baseUrl = readNextValue(argv, i, a); i += 1; }
    else if (a === '--routes') {
      const raw = readNextValue(argv, i, a); i += 1;
      args.routes = raw.split(',').map((s) => s.trim()).filter(Boolean);
    } else if (a === '--presets') {
      const raw = readNextValue(argv, i, a).trim(); i += 1;
      args.presets = raw === 'all' ? Object.keys(VIEWPORT_PRESETS) : raw.split(',').map((s) => s.trim()).filter(Boolean);
    } else if (a === '--dialog-trigger') { args.dialogTrigger = readNextValue(argv, i, a); i += 1; }
    else if (a === '--pwa-safe-area') args.pwaSafeArea = true;
    else if (a === '--touch-selector') { args.touchSelector = readNextValue(argv, i, a); i += 1; }
    else if (a === '--min-touch') {
      const n = Number(readNextValue(argv, i, a)); i += 1;
      if (!Number.isFinite(n) || n < 0) throw new Error(`无效的 --min-touch 值: ${n}`);
      args.minTouch = n;
    } else if (a === '--wait-ms') {
      const n = Number(readNextValue(argv, i, a)); i += 1;
      if (!Number.isFinite(n) || n < 0) throw new Error(`无效的 --wait-ms 值: ${n}`);
      args.waitMs = n;
    } else if (a === '--out-dir') { args.outDir = readNextValue(argv, i, a); i += 1; }
    else if (a === '--shots') {
      const mode = readNextValue(argv, i, a); i += 1;
      if (!VALID_SHOTS.has(mode)) throw new Error(`无效的 --shots 策略: ${mode}（可选 none|failures|key|all）`);
      args.shots = mode;
    } else if (a === '--json') args.json = true;
    else throw new Error(`未知参数: ${a}`);
  }
  if (!args.help && args.baseUrl) {
    try {
      new URL(args.baseUrl);
    } catch {
      throw new Error(`无效的 --base-url 地址: ${args.baseUrl}`);
    }
  }
  if (!args.routes.length) throw new Error('--routes 至少需要一个路由');
  for (const name of args.presets) {
    if (!VIEWPORT_PRESETS[name]) throw new Error(`未知视口预设: ${name}`);
  }
  return args;
}

export function loadPlaywright({ cwd = process.cwd(), nodePath = process.env.NODE_PATH || '' } = {}) {
  const scriptDir = path.dirname(fileURLToPath(import.meta.url));
  const envDirs = nodePath
    .split(path.delimiter)
    .map((s) => s.trim())
    .filter(Boolean);
  const dirs = [...new Set([cwd, ...envDirs, scriptDir])];
  const searched = [];

  for (const dir of dirs) {
    const anchor = fs.existsSync(path.join(dir, 'package.json'))
      ? path.join(dir, 'package.json')
      : path.join(dir, '__anchor__.cjs');
    searched.push(dir);
    let req;
    try {
      req = createRequire(anchor);
    } catch {
      continue;
    }
    for (const pkg of PLAYWRIGHT_PACKAGES) {
      try {
        const mod = req(pkg);
        if (mod?.chromium) return mod;
      } catch {
        /* 尝试下一个包名或目录 */
      }
    }
  }
  throw new Error(
    `未找到 playwright（已尝试 ${PLAYWRIGHT_PACKAGES.join(' / ')}，搜索目录：${searched.join(', ')}）。请先安装 playwright 或通过 NODE_PATH 指定其 node_modules 目录。`,
  );
}

export function safeName(text) {
  const slug = text
    .replace(/^\/+/, 'root_')
    .replace(/[^a-zA-Z0-9_-]+/g, '_')
    .replace(/_+/g, '_')
    .replace(/^_|_$/g, '') || 'root';
  const hash = crypto.createHash('sha256').update(String(text)).digest('hex').slice(0, 6);
  return `${slug.slice(0, 48)}_${hash}`;
}

export function isCliEntry(metaUrl = import.meta.url, argv1 = process.argv[1]) {
  if (!argv1) return false;
  try {
    const selfPath = fs.realpathSync(fileURLToPath(metaUrl));
    const entryPath = fs.realpathSync(path.resolve(argv1));
    return selfPath === entryPath;
  } catch {
    return metaUrl === pathToFileURL(path.resolve(argv1)).href;
  }
}

async function injectPwaSafeArea(page, preset) {
  const landscape = preset.width > preset.height;
  const insets = preset.hasTouch
    ? landscape
      ? { top: 0, right: 59, bottom: 21, left: 59 }
      : { top: 47, right: 0, bottom: 34, left: 0 }
    : { top: 0, right: 0, bottom: 0, left: 0 };
  await page.addStyleTag({
    content: `:root { --safe-top: ${insets.top}px; --safe-right: ${insets.right}px; --safe-bottom: ${insets.bottom}px; --safe-left: ${insets.left}px; }`,
  });
  await page.evaluate(() => {
    document.documentElement.dataset.displayMode = 'standalone';
    if (document.body) document.body.dataset.displayMode = 'standalone';
  });
  return insets;
}

async function auditDialogLock(page, triggerSel, preset) {
  const trigger = page.locator(triggerSel).first();
  if ((await trigger.count()) === 0 || !(await trigger.isVisible())) {
    return { tested: false, reason: 'trigger_not_visible' };
  }

  const maxScrollY = await page.evaluate(() => Math.max(0, Math.round(document.documentElement.scrollHeight - window.innerHeight)));
  if (maxScrollY < 40) {
    return { tested: false, reason: 'page_not_scrollable', maxScrollY };
  }

  // 先尝试滚到页面中段（留出上下双向余量）；若触发器会离开视口，则回退为先点开再评估。
  const targetY = Math.min(Math.max(40, Math.round(maxScrollY / 2)), maxScrollY - 20);
  await page.evaluate((y) => window.scrollTo(0, y), targetY);
  await page.waitForTimeout(80);
  const triggerStillInView = await trigger.evaluate((el) => {
    const r = el.getBoundingClientRect();
    return r.top >= 0 && r.bottom <= window.innerHeight && r.left >= 0 && r.right <= window.innerWidth;
  });
  if (!triggerStillInView) {
    // 若点击会由浏览器自动滚回触发器，改在打开前把页面固定在触发器可见范围内的最大可用滚动位。
    await trigger.scrollIntoViewIfNeeded();
    await page.waitForTimeout(60);
  }

  await trigger.click();
  await page.waitForTimeout(220);

  const openState = await page.evaluate(() => {
    const root = document.documentElement;
    const body = document.body;
    const rootStyle = window.getComputedStyle(root);
    const bodyStyle = body ? window.getComputedStyle(body) : null;
    const locked =
      root.hasAttribute('data-scroll-locked') ||
      Boolean(body?.hasAttribute('data-scroll-locked')) ||
      Boolean(document.querySelector('dialog:modal')) ||
      rootStyle.overflowY === 'hidden' ||
      bodyStyle?.overflowY === 'hidden';
    const dialogs = [...document.querySelectorAll('dialog[open], [role="dialog"][aria-modal="true"]')].filter((el) => {
      const s = window.getComputedStyle(el);
      return s.display !== 'none' && s.visibility !== 'hidden';
    });
    const topDialog = dialogs.at(-1) || null;
    const rect = topDialog?.getBoundingClientRect?.() || null;
    return {
      openY: Math.round(window.scrollY),
      locked,
      dialogRect: rect ? { left: rect.left, top: rect.top, right: rect.right, bottom: rect.bottom, width: rect.width, height: rect.height } : null,
    };
  });

  // 在遮罩外缘（若全屏弹窗则用左上角内边距区）与弹窗体中心分别执行双向滚轮测试。
  const probePoints = [];
  if (openState.dialogRect && openState.dialogRect.left > 8) {
    probePoints.push({ x: Math.max(4, Math.round(openState.dialogRect.left / 2)), y: Math.round(preset.height / 2) });
  } else {
    probePoints.push({ x: 8, y: 8 });
  }
  if (openState.dialogRect) {
    probePoints.push({
      x: Math.round(openState.dialogRect.left + openState.dialogRect.width / 2),
      y: Math.round(openState.dialogRect.top + Math.min(24, openState.dialogRect.height / 2)),
    });
  }

  let maxDeltaY = 0;
  for (const pt of probePoints) {
    await page.mouse.move(pt.x, pt.y);
    await page.mouse.wheel(0, 480);
    await page.waitForTimeout(80);
    const yDown = await page.evaluate(() => Math.round(window.scrollY));
    maxDeltaY = Math.max(maxDeltaY, Math.abs(yDown - openState.openY));

    await page.mouse.wheel(0, -480);
    await page.waitForTimeout(80);
    const yUp = await page.evaluate(() => Math.round(window.scrollY));
    maxDeltaY = Math.max(maxDeltaY, Math.abs(yUp - openState.openY));
  }

  // 在触屏预设下，额外派发可取消的 touchstart/touchmove 到遮罩点，验证防穿透监听器确实调用了 preventDefault。
  const touchCheck = preset.hasTouch
    ? await page.evaluate((pt) => {
        if (typeof TouchEvent === 'undefined') return { supported: false };
        const el = document.elementFromPoint(pt.x, pt.y) || document.body;
        try {
          const mkTouch = (y) => new Touch({ identifier: 1, target: el, clientX: pt.x, clientY: y, pageX: pt.x, pageY: y });
          el.dispatchEvent(new TouchEvent('touchstart', { bubbles: true, cancelable: true, touches: [mkTouch(pt.y)], targetTouches: [mkTouch(pt.y)], changedTouches: [mkTouch(pt.y)] }));
          const moveEv = new TouchEvent('touchmove', { bubbles: true, cancelable: true, touches: [mkTouch(pt.y - 60)], targetTouches: [mkTouch(pt.y - 60)], changedTouches: [mkTouch(pt.y - 60)] });
          el.dispatchEvent(moveEv);
          el.dispatchEvent(new TouchEvent('touchend', { bubbles: true, cancelable: true, touches: [], targetTouches: [], changedTouches: [mkTouch(pt.y - 60)] }));
          return { supported: true, prevented: moveEv.defaultPrevented };
        } catch {
          return { supported: false };
        }
      }, probePoints[0])
    : null;

  await page.keyboard.press('Escape');
  await page.waitForTimeout(140);
  const afterCloseY = await page.evaluate(() => Math.round(window.scrollY));
  const closeDeltaY = Math.abs(afterCloseY - openState.openY);

  return {
    tested: true,
    locked: openState.locked,
    openY: openState.openY,
    maxDeltaY,
    closeDeltaY,
    touchCheck,
    bleedThrough: maxDeltaY > 1 || closeDeltaY > 1 || (touchCheck?.supported === true && touchCheck.prevented === false),
  };
}

async function runAudit(args) {
  const { chromium } = loadPlaywright();
  const browser = await chromium.launch({ headless: true });
  const results = [];
  const keyPresets = new Set(['duo-cover-portrait', 'duo-inner-portrait', 'tablet-landscape', 'desktop-27']);
  if (args.outDir) fs.mkdirSync(args.outDir, { recursive: true });

  try {
    for (const presetKey of args.presets) {
      const preset = VIEWPORT_PRESETS[presetKey];
      const context = await browser.newContext({
        viewport: { width: preset.width, height: preset.height },
        hasTouch: preset.hasTouch,
        isMobile: preset.isMobile,
        deviceScaleFactor: preset.hasTouch ? 2 : 1,
      });
      try {
        const page = await context.newPage();

        for (const route of args.routes) {
          const errors = [];
          const onPageError = (err) => errors.push(`pageerror: ${err?.message || err}`);
          const onConsole = (msg) => {
            if (msg.type() === 'error') errors.push(`console.error: ${msg.text()}`);
          };
          page.on('pageerror', onPageError);
          page.on('console', onConsole);

          let metrics = { innerWidth: preset.width, scrollWidth: preset.width, overflowPx: 0, smallTargets: [], safeAreaIssues: [] };
          let dialogCheck = null;
          let screenshot = null;

          try {
            const url = new URL(route, args.baseUrl).toString();
            await page.goto(url, { waitUntil: 'networkidle', timeout: 25000 }).catch(async () => {
              await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
            });
            const insets = args.pwaSafeArea ? await injectPwaSafeArea(page, preset) : null;
            await page.waitForTimeout(args.waitMs);

            metrics = await page.evaluate(
              ({ touchSelector, minTouch, checkTouch, safeInsets }) => {
                const docEl = document.documentElement;
                const overflowPx = Math.max(0, Math.round(docEl.scrollWidth - window.innerWidth));
                const isElementHidden = (el) => {
                  if (el.closest('[aria-hidden="true"], [inert]')) return true;
                  if (el.disabled) return true;
                  let cur = el;
                  while (cur && cur.nodeType === 1) {
                    const s = window.getComputedStyle(cur);
                    if (s.display === 'none' || s.visibility === 'hidden' || Number(s.opacity) === 0) return true;
                    cur = cur.parentElement;
                  }
                  return false;
                };
                const effectiveRect = (el) => {
                  const r = el.getBoundingClientRect();
                  let w = r.width;
                  let h = r.height;
                  for (const pseudo of ['::before', '::after']) {
                    const ps = window.getComputedStyle(el, pseudo);
                    if (ps.content && ps.content !== 'none' && ps.position === 'absolute') {
                      const pw = Number.parseFloat(ps.width);
                      const ph = Number.parseFloat(ps.height);
                      if (Number.isFinite(pw) && pw > w) w = pw;
                      if (Number.isFinite(ph) && ph > h) h = ph;
                    }
                  }
                  return { left: r.left, right: r.right, top: r.top, bottom: r.bottom, width: w, height: h };
                };

                const smallTargets = [];
                if (checkTouch && touchSelector) {
                  for (const el of document.querySelectorAll(touchSelector)) {
                    if (isElementHidden(el)) continue;
                    const rect = effectiveRect(el);
                    if (rect.width <= 0 || rect.height <= 0) continue;
                    // 忽略完全在视口外的折叠/离屏元素
                    if (rect.right <= 0 || rect.left >= window.innerWidth || rect.bottom <= 0 || rect.top >= window.innerHeight) continue;
                    if (rect.width < minTouch - 0.5 || rect.height < minTouch - 0.5) {
                      const label = (el.getAttribute('aria-label') || el.textContent || el.tagName).trim().slice(0, 28);
                      smallTargets.push({ label, width: Math.round(rect.width), height: Math.round(rect.height) });
                    }
                  }
                }

                const safeAreaIssues = [];
                if (safeInsets && (safeInsets.top > 0 || safeInsets.bottom > 0)) {
                  const fixedBars = [...document.querySelectorAll('nav, header')].filter((el) => {
                    if (isElementHidden(el)) return false;
                    const pos = window.getComputedStyle(el).position;
                    return pos === 'fixed' || pos === 'sticky';
                  });
                  for (const bar of fixedBars) {
                    const br = bar.getBoundingClientRect();
                    if (br.width <= 0 || br.height <= 0) continue;
                    if (br.bottom > window.innerHeight + 1 || br.top < -1) {
                      safeAreaIssues.push({ tag: bar.tagName, reason: 'bar_outside_viewport', top: Math.round(br.top), bottom: Math.round(br.bottom) });
                    }
                  }
                }

                return {
                  innerWidth: window.innerWidth,
                  scrollWidth: docEl.scrollWidth,
                  overflowPx,
                  smallTargets: smallTargets.slice(0, 12),
                  safeAreaIssues,
                };
              },
              { touchSelector: args.touchSelector, minTouch: args.minTouch, checkTouch: preset.hasTouch, safeInsets: insets },
            );

            // 常态截图放在打开弹窗前，避免无法 Esc 关闭的弹窗污染常态图。
            const preFailed = metrics.overflowPx > 1 || errors.length > 0 || metrics.smallTargets.length > 0 || metrics.safeAreaIssues.length > 0;
            const wantPreShot =
              Boolean(args.outDir) &&
              (args.shots === 'all' || (args.shots === 'key' && keyPresets.has(presetKey)) || (args.shots === 'failures' && preFailed));
            if (wantPreShot) {
              screenshot = path.join(args.outDir, `${safeName(route)}__${presetKey}.png`);
              await page.screenshot({ path: screenshot, fullPage: false });
            }

            if (args.dialogTrigger) {
              dialogCheck = await auditDialogLock(page, args.dialogTrigger, preset);
            }
          } catch (err) {
            errors.push(`audit_error: ${err?.message || err}`);
          } finally {
            page.off('pageerror', onPageError);
            page.off('console', onConsole);
          }

          const failed =
            metrics.overflowPx > 1 ||
            errors.length > 0 ||
            metrics.smallTargets.length > 0 ||
            metrics.safeAreaIssues.length > 0 ||
            Boolean(dialogCheck?.bleedThrough);

          if (failed && !screenshot && args.outDir && (args.shots === 'failures' || args.shots === 'key')) {
            try {
              screenshot = path.join(args.outDir, `${safeName(route)}__${presetKey}.png`);
              await page.screenshot({ path: screenshot, fullPage: false });
            } catch {
              screenshot = null;
            }
          }

          results.push({
            route,
            preset: presetKey,
            viewport: `${preset.width}x${preset.height}`,
            overflowPx: metrics.overflowPx,
            smallTargets: metrics.smallTargets,
            safeAreaIssues: metrics.safeAreaIssues,
            dialogCheck,
            errors,
            passed: !failed,
            screenshot,
          });
        }
      } finally {
        await context.close();
      }
    }
  } finally {
    await browser.close();
  }

  const summary = {
    total: results.length,
    passed: results.filter((r) => r.passed).length,
    failed: results.filter((r) => !r.passed).length,
    overflowCount: results.filter((r) => r.overflowPx > 1).length,
    touchIssueCount: results.filter((r) => r.smallTargets.length > 0).length,
    safeAreaIssueCount: results.filter((r) => r.safeAreaIssues.length > 0).length,
    bleedThroughCount: results.filter((r) => r.dialogCheck?.bleedThrough).length,
    errorCount: results.filter((r) => r.errors.length > 0).length,
  };
  const report = { baseUrl: args.baseUrl, pwaSafeArea: args.pwaSafeArea, summary, results };
  if (args.outDir) {
    fs.writeFileSync(path.join(args.outDir, 'report.json'), `${JSON.stringify(report, null, 2)}\n`);
  }
  return report;
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help) {
    printHelp();
    return;
  }
  if (!args.baseUrl) {
    printHelp();
    process.exitCode = 2;
    return;
  }
  const report = await runAudit(args);
  if (args.json) {
    console.log(JSON.stringify(report, null, 2));
  } else {
    const s = report.summary;
    console.log(
      `多视口巡检完成：共 ${s.total} 格，通过 ${s.passed}，失败 ${s.failed}（溢出 ${s.overflowCount} / 热区 ${s.touchIssueCount} / 安全区 ${s.safeAreaIssueCount} / 穿透 ${s.bleedThroughCount} / 异常 ${s.errorCount}）`,
    );
    for (const r of report.results.filter((item) => !item.passed)) {
      console.log(
        `  [FAIL] ${r.route} @ ${r.preset} (${r.viewport}) overflow=${r.overflowPx}px smallTargets=${r.smallTargets.length} safeArea=${r.safeAreaIssues.length} bleed=${Boolean(r.dialogCheck?.bleedThrough)} errors=${r.errors.length}`,
      );
    }
  }
  if (report.summary.failed > 0) process.exitCode = 1;
}

if (isCliEntry()) {
  main().catch((err) => {
    console.error(`[fancy-ui] 巡检失败: ${err?.message || err}`);
    process.exitCode = 1;
  });
}
