#!/usr/bin/env node
/**
 * fancy-ui 通用多视口与弹窗防穿透自动化巡检脚本
 *
 * 依赖：调用环境或目标项目中已安装 playwright（可通过 NODE_PATH 指定）。
 * 用法：
 *   node viewport_audit.mjs --base-url http://127.0.0.1:5173 --routes /,/items --out-dir .agent-scratch/ui-audit
 */

import fs from 'node:fs';
import path from 'node:path';
import { createRequire } from 'node:module';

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

function printHelp() {
  console.log(`用法：node viewport_audit.mjs --base-url <URL> [选项]

选项：
  --base-url <url>          待巡检站点根地址（必填，如 http://127.0.0.1:5173）
  --routes <list>           逗号分隔的路由列表（默认 /）
  --presets <list>          逗号分隔的视口预设名（默认 8 组标准视口；传 all 含外屏超矮横屏）
  --dialog-trigger <sel>    可选：在每个路由尝试点击打开弹窗的 CSS 选择器，并测试防滚动穿透
  --pwa-safe-area           注入模拟 PWA 独立模式标记与四向安全区变量
  --touch-selector <sel>    触控热区检查选择器（默认 nav a, nav button, header button）
  --min-touch <px>          触控热区最小边长阈值（默认 40）
  --wait-ms <ms>            路由稳定等待时间（默认 400）
  --out-dir <dir>           截图与报告输出目录（不传则仅输出检查结果不落盘截图）
  --shots <mode>            截图策略：none | failures | key | all（默认 key）
  --json                    以 JSON 格式输出完整报告
  --help                    显示本帮助

可用预设：
${Object.entries(VIEWPORT_PRESETS).map(([k, v]) => `  ${k.padEnd(21)} ${v.width}x${v.height}  ${v.label}`).join('\n')}`);
}

function parseArgs(argv) {
  const args = {
    baseUrl: '',
    routes: ['/'],
    presets: DEFAULT_PRESETS,
    dialogTrigger: '',
    pwaSafeArea: false,
    touchSelector: 'nav a, nav button, header button',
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
    else if (a === '--base-url') args.baseUrl = argv[++i] || '';
    else if (a === '--routes') args.routes = (argv[++i] || '/').split(',').map((s) => s.trim()).filter(Boolean);
    else if (a === '--presets') {
      const raw = (argv[++i] || '').trim();
      args.presets = raw === 'all' ? Object.keys(VIEWPORT_PRESETS) : raw.split(',').map((s) => s.trim()).filter(Boolean);
    } else if (a === '--dialog-trigger') args.dialogTrigger = argv[++i] || '';
    else if (a === '--pwa-safe-area') args.pwaSafeArea = true;
    else if (a === '--touch-selector') args.touchSelector = argv[++i] || args.touchSelector;
    else if (a === '--min-touch') args.minTouch = Number(argv[++i]) || 40;
    else if (a === '--wait-ms') args.waitMs = Number(argv[++i]) || 400;
    else if (a === '--out-dir') args.outDir = argv[++i] || '';
    else if (a === '--shots') args.shots = argv[++i] || 'key';
    else if (a === '--json') args.json = true;
    else throw new Error(`未知参数: ${a}`);
  }
  return args;
}

function loadPlaywright() {
  const candidates = [
    process.cwd(),
    path.join(process.cwd(), 'web'),
    path.dirname(new URL(import.meta.url).pathname),
  ];
  for (const dir of candidates) {
    try {
      const req = createRequire(path.join(dir, 'package.json'));
      return req('playwright');
    } catch {
      /* 尝试下一个候选目录 */
    }
  }
  throw new Error('未找到 playwright 模块，请先在项目安装 playwright 或通过 NODE_PATH 指定其路径');
}

function safeName(text) {
  return text.replace(/^\/+/, 'root_').replace(/[^a-zA-Z0-9_-]+/g, '_').replace(/_+/g, '_').replace(/^_|_$/g, '') || 'root';
}

async function injectPwaSafeArea(page, preset) {
  const landscape = preset.width > preset.height;
  const insets = preset.hasTouch
    ? landscape
      ? { top: '0px', right: '44px', bottom: '21px', left: '44px' }
      : { top: '47px', right: '0px', bottom: '34px', left: '0px' }
    : { top: '0px', right: '0px', bottom: '0px', left: '0px' };
  await page.addStyleTag({
    content: `:root { --safe-top: ${insets.top}; --safe-right: ${insets.right}; --safe-bottom: ${insets.bottom}; --safe-left: ${insets.left}; }`,
  });
  await page.evaluate(() => {
    document.documentElement.dataset.displayMode = 'standalone';
    if (document.body) document.body.dataset.displayMode = 'standalone';
  });
}

async function auditDialogLock(page, triggerSel) {
  const trigger = page.locator(triggerSel).first();
  if ((await trigger.count()) === 0 || !(await trigger.isVisible())) {
    return { tested: false, reason: 'trigger_not_visible' };
  }
  await page.evaluate(() => {
    window.scrollTo(0, Math.min(240, Math.max(0, document.documentElement.scrollHeight - window.innerHeight)));
  });
  const beforeY = await page.evaluate(() => Math.round(window.scrollY));
  await trigger.click();
  await page.waitForTimeout(200);
  await page.mouse.move(10, 10);
  await page.mouse.wheel(0, 600);
  await page.waitForTimeout(120);
  const afterY = await page.evaluate(() => Math.round(window.scrollY));
  const locked = await page.evaluate(() => document.documentElement.hasAttribute('data-scroll-locked') || Boolean(document.querySelector('dialog:modal')));
  await page.keyboard.press('Escape');
  await page.waitForTimeout(120);
  return {
    tested: true,
    locked,
    beforeY,
    afterY,
    bleedThrough: Math.abs(afterY - beforeY) > 1,
  };
}

async function runAudit(args) {
  for (const name of args.presets) {
    if (!VIEWPORT_PRESETS[name]) throw new Error(`未知视口预设: ${name}`);
  }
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
      const page = await context.newPage();

      for (const route of args.routes) {
        const errors = [];
        const onPageError = (err) => errors.push(`pageerror: ${err?.message || err}`);
        page.on('pageerror', onPageError);

        const url = new URL(route, args.baseUrl).toString();
        await page.goto(url, { waitUntil: 'networkidle', timeout: 25000 }).catch(async () => {
          await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 25000 });
        });
        if (args.pwaSafeArea) await injectPwaSafeArea(page, preset);
        await page.waitForTimeout(args.waitMs);

        const metrics = await page.evaluate(
          ({ touchSelector, minTouch, checkTouch }) => {
            const docEl = document.documentElement;
            const overflowPx = Math.max(0, Math.round(docEl.scrollWidth - window.innerWidth));
            const smallTargets = [];
            if (checkTouch && touchSelector) {
              const els = document.querySelectorAll(touchSelector);
              for (const el of els) {
                const style = window.getComputedStyle(el);
                if (style.display === 'none' || style.visibility === 'hidden' || Number(style.opacity) === 0) continue;
                const rect = el.getBoundingClientRect();
                if (rect.width <= 0 || rect.height <= 0) continue;
                if (rect.width < minTouch - 0.5 || rect.height < minTouch - 0.5) {
                  const label = (el.getAttribute('aria-label') || el.textContent || el.tagName).trim().slice(0, 28);
                  smallTargets.push({ label, width: Math.round(rect.width), height: Math.round(rect.height) });
                }
              }
            }
            return {
              innerWidth: window.innerWidth,
              scrollWidth: docEl.scrollWidth,
              overflowPx,
              smallTargets: smallTargets.slice(0, 12),
            };
          },
          { touchSelector: args.touchSelector, minTouch: args.minTouch, checkTouch: preset.hasTouch },
        );

        let dialogCheck = null;
        if (args.dialogTrigger) {
          dialogCheck = await auditDialogLock(page, args.dialogTrigger);
        }

        const failed =
          metrics.overflowPx > 1 ||
          errors.length > 0 ||
          metrics.smallTargets.length > 0 ||
          Boolean(dialogCheck?.bleedThrough);

        let screenshot = null;
        const shouldShoot =
          Boolean(args.outDir) &&
          (args.shots === 'all' ||
            (args.shots === 'failures' && failed) ||
            (args.shots === 'key' && (failed || keyPresets.has(presetKey))));
        if (shouldShoot) {
          screenshot = path.join(args.outDir, `${safeName(route)}__${presetKey}.png`);
          await page.screenshot({ path: screenshot, fullPage: false });
        }

        page.off('pageerror', onPageError);
        results.push({
          route,
          preset: presetKey,
          viewport: `${preset.width}x${preset.height}`,
          overflowPx: metrics.overflowPx,
          smallTargets: metrics.smallTargets,
          dialogCheck,
          errors,
          passed: !failed,
          screenshot,
        });
      }
      await context.close();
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
    console.log(`多视口巡检完成：共 ${s.total} 格，通过 ${s.passed}，失败 ${s.failed}（溢出 ${s.overflowCount} / 热区 ${s.touchIssueCount} / 穿透 ${s.bleedThroughCount} / 异常 ${s.errorCount}）`);
    for (const r of report.results.filter((item) => !item.passed)) {
      console.log(`  [FAIL] ${r.route} @ ${r.preset} (${r.viewport}) overflow=${r.overflowPx}px smallTargets=${r.smallTargets.length} bleed=${Boolean(r.dialogCheck?.bleedThrough)} errors=${r.errors.length}`);
    }
  }
  if (report.summary.failed > 0) process.exitCode = 1;
}

if (import.meta.url === `file://${process.argv[1]}`) {
  main().catch((err) => {
    console.error(`[fancy-ui] 巡检失败: ${err?.message || err}`);
    process.exitCode = 1;
  });
}
