---
name: fancy-pptx
description: 当需要从零制作、重构或美化各类 PPTX（对外售前提案、客户汇报、技术架构评审、产品介绍、培训课件、项目总结与复盘）时使用。完全自包含，读取内置 references/style-guide.md，按场景选择主题配色并复用 scripts/pptx_kit.py 与 scripts/patterns.py 原生模板库，通过 check_deck.py 与 qlmanage 双检交付。
---

# 通用 PPT 制作与美化技能（fancy-pptx）

## 第一步：读取内置规范

动手画图或写代码前，先读取 [references/style-guide.md](references/style-guide.md)，对齐视觉基线、版式原则、内容闭环与技术禁区。

## 第二步：选择制作模式、主题与大纲

1. **三选一制作模式**：
   - **新建 / 彻底重构**：选用 `pptx_kit.get_theme("business_blue" | "tech_slate" | "jp_ponchie" | "warm_training")` 或 `pptx_kit.theme_from_hex("#004493")` 一键派生客户主题色。
   - **保留客户既有母版填内容**：调用 `pptx_kit.inspect_template(<template.pptx>)` 探测版式，再用 `fill_template_slide` 往占位符填入内容。
   - **成熟成品局部微调**：直接加载原文件，用 `replace_text_preserve_style`、`delete_slide`、`move_slide` 原地保格式修改。
2. **先出大纲表再写代码**（超过 5 页必做）：规划 `页码 | Action Title | 选用版式 | 核心证据/数据`，强校验相邻两页版式不重复。

## 第三步：复用原生组件库、版式库与高清图标（`scripts/`）

在任意工作目录下，均可通过 `PYTHONPATH=~/.agents/skills/fancy-pptx/scripts uv run --with python-pptx --with pillow python ...` 直接导入并使用以下组件：

- **`scripts/pptx_kit.py`**：多主题 `Theme`、原生图表 `add_native_chart`（柱/条/折线/饼）、母版填充与原地保样式替换、三端字体 `set_run_font`、去阴影 `disable_shadow`、无竖线表格 `clean_table_borders`、细线箭头 `add_slim_arrow`、页眉页脚 `add_header_footer`、跨平台逐页渲染 `render_preview_pngs`。
- **`scripts/icons.py`**：内置 22+ 高清 4x 超采样抗锯齿线性图标（`database` / `company` / `user` / `users` / `link` / `unlink` / `shield` / `check` / `alert` / `chart` / `trend` / `layers` / `flow` / `clock` / `calendar` / `filter` / `merge` / `target` / `search` / `settings` / `file` / `globe`），支持按任意主题色实时着色插入。
- **`scripts/patterns.py`**：8 大高阶版式模板：
  - `draw_five_pillars_mapped`（五柱架构映射）
  - `draw_four_step_loop_with_guards`（四步闭环 + 三栏兜底）
  - `draw_pipeline_and_lanes`（四层管道 + 三步追踪泳道）
  - `draw_kpi_and_chart_split`（左 KPI + 右原生图表 + 底部洞察）
  - `draw_ponchie_one_pager`（日企高密度一页图解）
  - `draw_comparison_matrix`（开放中轴对照）
  - `draw_roadmap_phases`（4 阶段里程碑路线图）
  - `draw_bento_grid`（3×2 Bento 指标/能力格，带高清线性图标）

## 第四步：机械质检 + 视觉渲染 + 独立审稿（强制）

1. **静态机械质检**：运行 `uv run --with python-pptx python ~/.agents/skills/fancy-pptx/scripts/check_deck.py <output.pptx>`，检查越界、占位符、`a:ea` 字体、**纵向溢出估算**与**同页文本框碰撞重叠**，确保 `Errors == 0` 且处理所有实质性警告。
2. **逐页视觉渲染与独立审稿**：调用 `pptx_kit.render_preview_pngs` 逐页渲染 PNG（macOS 走 `qlmanage`，其他系统走 LibreOffice），严格对照 [references/review-checklist.md](references/review-checklist.md) 逐条核查无误后交付。
