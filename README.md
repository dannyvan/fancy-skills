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

**运行依赖**：脚本通过 `uv run --with python-pptx --with pillow` 按需运行，无需手动维护虚拟环境；逐页渲染预览在 macOS 下使用系统自带 `qlmanage`。

## 目录结构

```text
fancy-skills/
├── README.md
├── install.sh
└── skills/
    └── fancy-pptx/
        ├── SKILL.md
        ├── references/
        │   ├── style-guide.md         # 视觉基线、版式原则与避坑指南
        │   └── review-checklist.md    # 独立视觉与逻辑审稿清单
        └── scripts/
            ├── pptx_kit.py            # 多主题、原生图表、母版与原地编辑工具
            ├── patterns.py            # 8 大高阶版式组件库
            ├── icons.py               # 4x 超采样线性图标生成器
            └── check_deck.py          # 静态越界、溢出与碰撞质检脚本
```

## 新增技能

1. 在 `skills/<skill-name>/` 下创建 `SKILL.md`（包含 `name` 与 `description` frontmatter）。
2. 将可复用脚本放在 `scripts/`、规范或清单放在 `references/`，保持技能完全自包含。
3. 运行 `./install.sh` 建立软链接后即可在各 Agent 中触发使用。
