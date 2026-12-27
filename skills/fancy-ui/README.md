# fancy-ui

建立在 `oil-ui-pro` 之上的全端 Web / PWA 适配与多视口验收扩展技能，沉淀五端设备矩阵、PWA 独立模式四向安全区、iOS/iPadOS WebKit 弹窗防滚动穿透基线，以及基于 Playwright 的自动化多视口巡检脚本。

## 适用边界与数据安全

- **适用范围**：需要同时兼顾折叠屏（外竖、超矮横、内竖、内横）、直板手机、平板竖横、笔记本与 27 寸超宽屏的 Web/PWA 项目适配与逐页核查。
- **不适用范围**：视觉方向探索与品牌设计交 `oil-ui-pro`，业务流程梳理交 `oil-ux`，不用于纯后端或无界面改动。
- **权限与数据边界**：仅读取和检查目标项目本地页面与样式；巡检脚本只在本地开发服务或 mock 地址运行，不联网外传数据，不读取或写入生产凭据。

## 安装方式

### 方式一：命令行安装

```bash
npx skills add dannyvan/fancy-skills --skill fancy-ui
```

### 方式二：交给 Agent 安装

把仓库地址 `https://github.com/dannyvan/fancy-skills` 交给支持安装技能的 Agent，说明安装其中的 `fancy-ui` 技能即可。

### 方式三：本地仓库软链接

```bash
git clone https://github.com/dannyvan/fancy-skills.git
cd fancy-skills
./install.sh
```

## 使用说明

在目标 Web/PWA 项目中直接说明需要做五端视口适配、修复平板/手机弹窗滚动穿透、补齐 PWA 独立模式或全站多视口巡检即可触发本技能。

巡检脚本用法示例：

```bash
node scripts/viewport_audit.mjs \
  --base-url http://127.0.0.1:5173 \
  --routes /,/list,/detail \
  --dialog-trigger '[data-testid="open-settings"]' \
  --pwa-safe-area \
  --out-dir .agent-scratch/ui-audit
```

输出包括终端汇总、`report.json` 机器可读报告与按策略保存的代表视口截图。

## 配置与参数

无需任何密钥或外部服务配置。巡检脚本通过命令行参数按需配置：

- `--base-url`：本地开发或 mock 服务地址（必填）。
- `--routes`：待核查的逗号分隔路由清单。
- `--presets`：视口预设清单（默认 8 组标准五端视口，传 `all` 额外包含折叠屏外屏超矮横屏）。
- `--dialog-trigger`：弹窗触发器选择器，用于自动验证滚动锁防穿透。
- `--pwa-safe-area`：注入模拟四向安全区与独立模式标识。
- `--min-touch`：触控热区最小边长阈值（默认 `40` px）。

## 兼容性与依赖

- **宿主兼容性**：文本规范与参考清单宿主中立，兼容支持标准 Skill 格式的各类 Agent 运行环境。
- **运行依赖**：自动化巡检脚本需要 Node.js 18+，且目标项目或当前执行环境中已安装 `playwright` 及其浏览器内核；若环境无浏览器依赖，可跳过脚本，按内置参考清单执行源码审查并标明未验证实际视觉。
