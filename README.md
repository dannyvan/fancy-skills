# fancy-skills

轻量、自包含的 AI Agent 技能（Skills）与原生工具组件库，开箱即用，兼容 **Claude Code**、**Codex**、**Gemini / Antigravity** 及主流 Agent 运行环境。

## 已收录技能

### `fancy-pptx` — 原生 PPTX 制作与美化技能
不依赖重型无头浏览器与外部素材库，纯 Python 生成 **100% 原生可编辑**的 PowerPoint（`.pptx`）文件：

- **多主题配色系统**：内置商务深蓝、极简科技灰蓝、日企高密度图解、暖调培训 4 套预设主题，并支持传入主品牌色一键派生协调色板。
- **8 大高阶版式模板**（`patterns.py`）：五柱架构映射、四步闭环与兜底机制、四层管道与追踪泳道、KPI + 原生图表、日企 Ponchi-e 一页图解、开放中轴对照、四阶段路线图、3×2 Bento 网格。
- **高清线性图标库**（`icons.py`）：内置 22+ 商业与技术线性图标，4 倍超采样抗锯齿渲染，按当前主题色实时着色。
- **支持三种工作模式**：从零制作 / 彻底重构、基于现有 `.pptx`/`.potx` 母版占位符填充、成熟成品原地保样式局部替换与调序。
- **自动化双检门禁**：`check_deck.py` 静态检测越界、占位符、三端字体声明（`latin` / `ea` / `cs`）、纵向文本溢出估算与同页文本框碰撞重叠；配合逐页渲染核验交付。

### `fancy-ui` — 全端视口、PWA 与防穿透 UI 适配扩展技能
建立在 `oil-ui-pro` 之上的个人多端适配与验收扩展层，不重复视觉设计流程，专注补齐跨设备与主屏幕独立模式工程基线：

- **五端标准视口矩阵**（`references/device-matrix.md`）：完整覆盖折叠屏外竖/超矮横/内竖/内横、主力直板手机、平板竖横、笔记本与 27 寸超宽屏 8–9 组形态与触控热区规则。
- **PWA 与弹窗防穿透基线**（`references/pwa-and-scroll-lock.md`）：沉淀四向安全区变量、`data-display-mode` 同步、动态 `theme-color` 与 iOS/iPadOS WebKit 复合弹窗滚动锁（不破坏 `scrollY` 与吸顶顶栏）。
- **自动化多视口巡检脚本**（`scripts/viewport_audit.mjs`）：基于 Playwright 一键巡检任意路由集合在全视口下的横向溢出、触控热区、弹窗滚动穿透与模拟 PWA 安全区并产出报告与截图。

## 快速安装

```bash
git clone https://github.com/dannyvan/fancy-skills.git
cd fancy-skills
./install.sh
```

`install.sh` 会自动将 `skills/` 下的技能软链接到：
- `~/.agents/skills/`
- `~/.gemini/config/skills/`
- `~/.claude/skills/`

**运行依赖**：
- `fancy-pptx`：脚本通过 `uv run --with python-pptx --with pillow` 按需运行，无需手动维护虚拟环境；逐页渲染预览在 macOS 下使用系统自带 `qlmanage`。
- `fancy-ui`：巡检脚本需 Node.js 18+ 且目标项目或环境中已安装 `playwright`（或 `@playwright/test` / `playwright-core`）；无浏览器依赖时仍可按内置参考清单执行源码审查。

## 目录结构

```text
fancy-skills/
├── README.md
├── install.sh
├── skills/
│   ├── fancy-pptx/
│   │   ├── SKILL.md
│   │   ├── references/
│   │   │   ├── style-guide.md         # 视觉基线、版式原则与避坑指南
│   │   │   └── review-checklist.md    # 独立视觉与逻辑审稿清单
│   │   └── scripts/
│   │       ├── pptx_kit.py            # 多主题、原生图表、母版与原地编辑工具
│   │       ├── patterns.py            # 8 大高阶版式组件库
│   │       ├── icons.py               # 4x 超采样线性图标生成器
│   │       └── check_deck.py          # 静态越界、溢出与碰撞质检脚本
│   └── fancy-ui/
│       ├── SKILL.md
│       ├── README.md
│       ├── references/
│       │   ├── device-matrix.md       # 五端 8–9 组标准视口矩阵与断点原则
│       │   ├── pwa-and-scroll-lock.md # PWA 独立模式四向安全区与 WebKit 防穿透规范
│       │   └── audit-checklist.md     # 多视口验收清单与真机抽查边界
│       └── scripts/
│           └── viewport_audit.mjs     # 通用 Playwright 多视口与弹窗穿透巡检脚本
```

## 新增技能

1. 在 `skills/<skill-name>/` 下创建 `SKILL.md`（包含 `name` 与 `description` frontmatter）。
2. 将可复用脚本放在 `scripts/`、规范或清单放在 `references/`，保持技能完全自包含。
3. 运行 `./install.sh` 建立软链接后即可在各 Agent 中触发使用。
