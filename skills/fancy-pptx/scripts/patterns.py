"""咨询风高阶版式零件库（基于 pptx_kit）。

封装常用结构化版式，传入业务数据即可生成整页组件，避免每次从零计算坐标。
"""

from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
import pptx_kit as kit


def draw_five_pillars_mapped(slide, pillars, theme=None):
    """五柱原则卡片 + 垂直虚线映射到底部架构层节点。

    pillars: list of (num, keyword, title, body, layer_label, accent_color)
    """
    t = theme or kit.get_theme()
    pw, gap, start_x, y, ph = 2.25, 0.195, 0.65, 1.50, 3.92

    for idx, (num, kw, title, body, layer, accent) in enumerate(pillars):
        x = start_x + idx * (pw + gap)
        kit.add_rect(slide, x, y, pw, ph, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, x, y, pw, 0.06, fill=accent)

        kit.add_text_box(slide, x + 0.16, y + 0.18, 0.55, 0.38, num,
                         size=18, bold=True, color=accent, font_name=kit.FONT_MONO)
        kit.add_rect(slide, x + 0.82, y + 0.23, 1.25, 0.28, fill=t.ice,
                     line=t.border, line_w=0.6, rounded=True, radius=0.5)
        kit.add_text_box(slide, x + 0.82, y + 0.23, 1.25, 0.28, kw, size=8.8, bold=True,
                         color=accent, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)

        kit.add_text_box(slide, x + 0.16, y + 0.72, pw - 0.32, 0.56, title,
                         size=12.5, bold=True, color=t.navy, line_spacing=1.2)
        kit.add_rect(slide, x + 0.16, y + 1.34, pw - 0.32, 0.015, fill=t.ice_dark)
        kit.add_text_box(slide, x + 0.16, y + 1.48, pw - 0.32, 2.25, body,
                         size=10.2, color=t.text, line_spacing=1.38)

        cx = x + pw / 2
        kit.add_line(slide, cx, y + ph, cx, 5.88, color=accent, width=1.0, dashed=True)
        kit.add_circle(slide, cx - 0.05, 5.83, 0.10, fill=accent)

        kit.add_rect(slide, x, 5.98, pw, 0.78, fill=kit.C_WHITE, line=accent, line_w=1.0, rounded=True, radius=0.12)
        kit.add_text_box(slide, x + 0.08, 6.06, pw - 0.16, 0.24, "落地层次",
                         size=8.2, color=kit.C_LIGHT_MUTED, align=PP_ALIGN.CENTER)
        kit.add_text_box(slide, x + 0.08, 6.32, pw - 0.16, 0.32, layer,
                         size=10.5, bold=True, color=accent, align=PP_ALIGN.CENTER)


def draw_four_step_loop_with_guards(slide, loop_title, steps, guard_title, guards, theme=None):
    """四步横排闭环流程 + 底部三栏风险兜底机制卡片。"""
    t = theme or kit.get_theme()
    kit.add_text_box(slide, 0.65, 1.42, 4.5, 0.28, loop_title, size=11, bold=True, color=t.primary)
    sw, sgap, sy, sh = 2.74, 0.357, 1.76, 2.48
    for i, (num, stitle, srole, sdesc, scol) in enumerate(steps):
        sx = 0.65 + i * (sw + sgap)
        kit.add_rect(slide, sx, sy, sw, sh, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, sx, sy, sw, 0.06, fill=scol)
        kit.add_text_box(slide, sx + 0.18, sy + 0.18, 0.55, 0.36, num,
                         size=18, bold=True, color=scol, font_name=kit.FONT_MONO)
        kit.add_rect(slide, sx + sw - 1.42, sy + 0.22, 1.24, 0.26, fill=t.ice, rounded=True, radius=0.5)
        kit.add_text_box(slide, sx + sw - 1.42, sy + 0.22, 1.24, 0.26, srole, size=8.2, bold=True,
                         color=scol, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        kit.add_text_box(slide, sx + 0.18, sy + 0.68, sw - 0.36, 0.34, stitle,
                         size=13.5, bold=True, color=t.navy)
        kit.add_rect(slide, sx + 0.18, sy + 1.08, sw - 0.36, 0.012, fill=t.border)
        kit.add_text_box(slide, sx + 0.18, sy + 1.20, sw - 0.36, 1.15, sdesc,
                         size=10.2, color=t.text, line_spacing=1.35)
        if i < len(steps) - 1:
            kit.add_slim_arrow(slide, "right", sx + sw + 0.05, sy + sh / 2, sgap - 0.10, t.primary, 1.4)

    kit.add_text_box(slide, 0.65, 4.46, 4.5, 0.28, guard_title, size=11, bold=True, color=t.primary)
    gw, ggap, gy, gh = 3.88, 0.196, 4.82, 2.04
    for i, (gtitle, gtag, gcol, gdesc) in enumerate(guards):
        gx = 0.65 + i * (gw + ggap)
        kit.add_rect(slide, gx, gy, gw, gh, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, gx, gy, 0.06, gh, fill=gcol)
        kit.add_text_box(slide, gx + 0.20, gy + 0.18, 2.2, 0.34, gtitle,
                         size=13, bold=True, color=t.navy)
        kit.add_rect(slide, gx + gw - 1.38, gy + 0.20, 1.20, 0.26, fill=t.ice,
                     line=gcol, line_w=0.6, rounded=True, radius=0.5)
        kit.add_text_box(slide, gx + gw - 1.38, gy + 0.20, 1.20, 0.26, gtag, size=8.2, bold=True,
                         color=gcol, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        kit.add_rect(slide, gx + 0.20, gy + 0.60, gw - 0.38, 0.012, fill=t.border)
        kit.add_text_box(slide, gx + 0.20, gy + 0.72, gw - 0.38, 1.18, gdesc,
                         size=10, color=t.text, line_spacing=1.35)


def draw_pipeline_and_lanes(slide, layers, lanes, summary_text, theme=None):
    """顶部 4 层横向数据管道 + 中部三步节点追踪泳道 + 底部总结条。"""
    t = theme or kit.get_theme()
    lw, lgap, ly, lh = 2.74, 0.357, 1.46, 1.98
    for i, (lcode, ltitle, lbody, lcolor) in enumerate(layers):
        lx = 0.65 + i * (lw + lgap)
        kit.add_rect(slide, lx, ly, lw, lh, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, lx, ly, lw, 0.42, fill=lcolor)
        kit.add_text_box(slide, lx + 0.14, ly + 0.07, 0.72, 0.28, lcode,
                         size=11, bold=True, color=kit.C_WHITE, font_name=kit.FONT_MONO)
        kit.add_text_box(slide, lx + 0.85, ly + 0.08, lw - 0.98, 0.26, ltitle,
                         size=9.8, bold=True, color=kit.C_WHITE, align=PP_ALIGN.RIGHT)
        kit.add_text_box(slide, lx + 0.14, ly + 0.52, lw - 0.28, 1.36, lbody,
                         size=10, color=t.text, line_spacing=1.35)
        if i < len(layers) - 1:
            kit.add_slim_arrow(slide, "right", lx + lw + 0.05, ly + lh / 2, lgap - 0.10, t.primary, 1.4)

    for l_idx, (ltitle, lcol, nodes) in enumerate(lanes):
        ry = 3.64 + l_idx * 1.20
        kit.add_rect(slide, 0.65, ry, 12.033, 1.04, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, 0.65, ry, 2.35, 1.04, fill=lcol)
        kit.add_text_box(slide, 0.80, ry + 0.16, 2.05, 0.72, ltitle,
                         size=11.5, bold=True, color=kit.C_WHITE, anchor=MSO_ANCHOR.MIDDLE)
        for ni, (ncode, ndesc) in enumerate(nodes):
            nx = 3.22 + ni * 3.16
            kit.add_rect(slide, nx, ry + 0.14, 2.78, 0.76, fill=t.ice,
                         line=t.border, line_w=0.6, rounded=True, radius=0.08)
            kit.add_rect(slide, nx + 0.10, ry + 0.23, 0.54, 0.24, fill=lcol, rounded=True, radius=0.4)
            kit.add_text_box(slide, nx + 0.10, ry + 0.23, 0.54, 0.24, ncode, size=8.2, bold=True,
                             color=kit.C_WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, font_name=kit.FONT_MONO)
            kit.add_text_box(slide, nx + 0.72, ry + 0.16, 1.98, 0.70, ndesc, size=9.2, bold=(ni == len(nodes) - 1),
                             color=t.navy if ni == len(nodes) - 1 else t.text,
                             anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.2)
            if ni < len(nodes) - 1:
                kit.add_slim_arrow(slide, "right", nx + 2.82, ry + 0.52, 0.30, lcol, 1.2)

    kit.add_rect(slide, 0.65, 6.08, 12.033, 0.78, fill=t.ice_dark, line=t.border, line_w=0.8)
    kit.add_rect(slide, 0.65, 6.08, 0.06, 0.78, fill=t.primary)
    kit.add_text_box(slide, 0.86, 6.14, 11.65, 0.66, summary_text,
                     size=10.5, bold=True, color=t.navy, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.32)


def draw_kpi_and_chart_split(slide, kpis, chart_kind, categories, series_dict, chart_title, insight_text, theme=None):
    """左 KPI 指标卡 + 右原生数据图表 + 底部核心洞察条（专攻经营分析/数据汇报）。

    kpis: list of (label, value, delta_note, accent_color) (建议 3 个)
    """
    t = theme or kit.get_theme()
    for idx, (label, val, note, col) in enumerate(kpis[:3]):
        ky = 1.48 + idx * 1.48
        kit.add_rect(slide, 0.65, ky, 4.10, 1.32, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, 0.65, ky, 0.06, 1.32, fill=col)
        kit.add_text_box(slide, 0.86, ky + 0.14, 3.70, 0.26, label, size=10, bold=True, color=t.muted)
        kit.add_text_box(slide, 0.86, ky + 0.42, 3.70, 0.48, val, size=24, bold=True, color=t.navy, font_name=kit.FONT_MONO)
        kit.add_text_box(slide, 0.86, ky + 0.94, 3.70, 0.26, note, size=9.5, bold=True, color=col)

    kit.add_rect(slide, 4.95, 1.48, 7.733, 4.28, fill=kit.C_WHITE, line=t.border, line_w=0.8)
    kit.add_native_chart(slide, chart_kind, 5.15, 1.64, 7.333, 3.96, categories, series_dict, theme=t, title=chart_title)

    kit.add_rect(slide, 0.65, 5.96, 12.033, 0.88, fill=t.ice_dark, line=t.border, line_w=0.8)
    kit.add_rect(slide, 0.65, 5.96, 0.06, 0.88, fill=t.primary)
    kit.add_text_box(slide, 0.86, 6.02, 11.65, 0.76, insight_text,
                     size=10.5, bold=True, color=t.navy, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.32)


def draw_ponchie_one_pager(slide, left_title, left_items, center_title, center_blocks, right_title, right_items, theme=None):
    """日企 Ponchi-e 高信息密度一页图解：左现状痛点 -> 中核心方案 -> 右预期收益。

    left_items:   list of (title, desc)
    center_blocks: list of (badge, title, desc)
    right_items:  list of (metric_or_tag, desc)
    """
    t = theme or kit.get_theme()
    cols = [
        (0.65, 3.55, left_title, kit.C_SLATE),
        (4.52, 4.45, center_title, t.primary),
        (9.29, 3.393, right_title, t.teal),
    ]
    for cx, cw, ctitle, ccol in cols:
        kit.add_rect(slide, cx, 1.48, cw, 5.36, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, cx, 1.48, cw, 0.44, fill=ccol)
        kit.add_text_box(slide, cx + 0.16, 1.54, cw - 0.32, 0.32, ctitle, size=12, bold=True, color=kit.C_WHITE)

    kit.add_slim_arrow(slide, "right", 4.22, 4.16, 0.28, t.primary, 1.5)
    kit.add_slim_arrow(slide, "right", 8.99, 4.16, 0.28, t.teal, 1.5)

    for i, (lt, ld) in enumerate(left_items[:4]):
        ly = 2.08 + i * 1.16
        kit.add_rect(slide, 0.81, ly, 3.23, 1.02, fill=t.ice, line=t.border, line_w=0.6)
        kit.add_text_box(slide, 0.93, ly + 0.10, 3.00, 0.26, lt, size=10.5, bold=True, color=t.navy)
        kit.add_text_box(slide, 0.93, ly + 0.38, 3.00, 0.56, ld, size=9.2, color=t.muted, line_spacing=1.22)

    for i, (cb, ct, cd) in enumerate(center_blocks[:3]):
        cy = 2.08 + i * 1.54
        kit.add_rect(slide, 4.68, cy, 4.13, 1.38, fill=t.ice, line=t.primary, line_w=0.9, rounded=True, radius=0.05)
        kit.add_rect(slide, 4.82, cy + 0.14, 0.96, 0.26, fill=t.primary, rounded=True, radius=0.5)
        kit.add_text_box(slide, 4.82, cy + 0.14, 0.96, 0.26, cb, size=8.5, bold=True,
                         color=kit.C_WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        kit.add_text_box(slide, 5.88, cy + 0.12, 2.80, 0.30, ct, size=11.5, bold=True, color=t.navy)
        kit.add_text_box(slide, 4.82, cy + 0.48, 3.85, 0.78, cd, size=9.6, color=t.text, line_spacing=1.28)

    for i, (rt, rd) in enumerate(right_items[:4]):
        ry = 2.08 + i * 1.16
        kit.add_rect(slide, 9.45, ry, 3.073, 1.02, fill=kit.C_TEAL_BG, line=t.teal, line_w=0.6)
        kit.add_text_box(slide, 9.57, ry + 0.10, 2.83, 0.28, rt, size=11, bold=True, color=t.teal)
        kit.add_text_box(slide, 9.57, ry + 0.40, 2.83, 0.54, rd, size=9.2, color=t.text, line_spacing=1.22)


def draw_comparison_matrix(slide, left_header, right_header, rows, theme=None):
    """开放中轴对照版式（左现状痛点 vs 右方案破局，告别双边框卡片墙）。

    rows: list of (topic_tag, left_text, right_text) (建议 4-5 行)
    """
    t = theme or kit.get_theme()
    # 顶部左右标题栏
    kit.add_rect(slide, 0.65, 1.48, 5.75, 0.46, fill=kit.C_SLATE)
    kit.add_text_box(slide, 0.85, 1.54, 5.35, 0.34, left_header, size=12.5, bold=True, color=kit.C_WHITE)
    kit.add_rect(slide, 6.93, 1.48, 5.75, 0.46, fill=t.primary)
    kit.add_text_box(slide, 7.13, 1.54, 5.35, 0.34, right_header, size=12.5, bold=True, color=kit.C_WHITE)

    # 开放中轴细线
    kit.add_line(slide, 6.666, 1.48, 6.666, 6.82, color=t.border, width=1.2)

    n = len(rows)
    row_h = min(1.12, 4.75 / max(1, n))
    for i, (tag, ltxt, rtxt) in enumerate(rows):
        ry = 2.08 + i * (row_h + 0.12)
        kit.add_rect(slide, 0.65, ry, 5.75, row_h, fill=t.ice)
        kit.add_rect(slide, 6.93, ry, 5.75, row_h, fill=kit.C_WHITE, line=t.border, line_w=0.6)
        kit.add_rect(slide, 6.93, ry, 0.05, row_h, fill=t.teal)

        kit.add_text_box(slide, 0.82, ry + 0.10, 1.35, 0.26, tag, size=9, bold=True, color=kit.C_SLATE)
        kit.add_text_box(slide, 0.82, ry + 0.36, 5.40, row_h - 0.44, ltxt, size=10.2, color=t.text, line_spacing=1.24)
        kit.add_text_box(slide, 7.12, ry + 0.12, 5.40, row_h - 0.22, rtxt,
                         size=10.5, bold=True, color=t.navy, anchor=MSO_ANCHOR.MIDDLE, line_spacing=1.26)
        kit.add_slim_arrow(slide, "right", 6.44, ry + row_h / 2, 0.44, t.primary, 1.3)


def draw_roadmap_phases(slide, phases, bottom_note, theme=None):
    """4 阶段里程碑路线图 + 底部协同提示条。

    phases: list of (code, title, owner, accent_color, body_text, deliverable_text) (len == 4)
    """
    t = theme or kit.get_theme()
    pw, pgap, py, ph = 2.74, 0.357, 1.56, 3.92
    kit.add_line(slide, 1.5, py + 0.32, 11.8, py + 0.32, color=t.border, width=1.8)
    for i, (code, title, owner, col, body, deliv) in enumerate(phases[:4]):
        px = 0.65 + i * (pw + pgap)
        kit.add_circle(slide, px + 0.16, py + 0.06, 0.52, fill=col)
        kit.add_text_box(slide, px + 0.16, py + 0.06, 0.52, 0.52, code, size=12, bold=True,
                         color=kit.C_WHITE, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE, font_name=kit.FONT_MONO)

        kit.add_rect(slide, px, py + 0.72, pw, ph, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, px, py + 0.72, pw, 0.05, fill=col)
        kit.add_text_box(slide, px + 0.16, py + 0.88, pw - 0.32, 0.34, title, size=13, bold=True, color=t.navy)
        kit.add_rect(slide, px + 0.16, py + 1.28, 1.55, 0.26, fill=t.ice, rounded=True, radius=0.5)
        kit.add_text_box(slide, px + 0.16, py + 1.28, 1.55, 0.26, owner, size=8.5, bold=True,
                         color=col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        kit.add_rect(slide, px + 0.16, py + 1.64, pw - 0.32, 0.012, fill=t.border)
        kit.add_text_box(slide, px + 0.16, py + 1.76, pw - 0.32, 2.15, body, size=9.8, color=t.text, line_spacing=1.40)
        kit.add_rect(slide, px + 0.14, py + ph + 0.16, pw - 0.28, 0.44, fill=t.ice_dark, rounded=True, radius=0.08)
        kit.add_text_box(slide, px + 0.22, py + ph + 0.18, pw - 0.44, 0.40, deliv,
                         size=8.8, bold=True, color=col, anchor=MSO_ANCHOR.MIDDLE)

    kit.add_rect(slide, 0.65, 6.32, 12.033, 0.56, fill=kit.C_WHITE, line=t.border, line_w=0.8)
    kit.add_rect(slide, 0.65, 6.32, 0.06, 0.56, fill=t.teal)
    kit.add_text_box(slide, 0.84, 6.36, 11.7, 0.48, bottom_note,
                     size=10, bold=True, color=t.navy, anchor=MSO_ANCHOR.MIDDLE)


def draw_bento_grid(slide, cells, theme=None):
    """3x2 Bento 能力/指标网格（支持插入高清 icons 图标）。

    cells: list of (icon_name, title, metric_or_tag, desc, accent_color) (最多 6 个)
    """
    import icons
    t = theme or kit.get_theme()
    cw, ch, gx, gy = 3.88, 2.52, 0.196, 0.22
    for idx, (iname, title, tag, desc, col) in enumerate(cells[:6]):
        row, col_i = idx // 3, idx % 3
        x = 0.65 + col_i * (cw + gx)
        y = 1.48 + row * (ch + gy)
        kit.add_rect(slide, x, y, cw, ch, fill=kit.C_WHITE, line=t.border, line_w=0.8)
        kit.add_rect(slide, x, y, cw, 0.05, fill=col)
        icons.add_icon(slide, iname, x + 0.20, y + 0.22, size_in=0.34, color=col)
        kit.add_rect(slide, x + cw - 1.36, y + 0.24, 1.16, 0.26, fill=t.ice, rounded=True, radius=0.5)
        kit.add_text_box(slide, x + cw - 1.36, y + 0.24, 1.16, 0.26, tag, size=8.5, bold=True,
                         color=col, align=PP_ALIGN.CENTER, anchor=MSO_ANCHOR.MIDDLE)
        kit.add_text_box(slide, x + 0.20, y + 0.70, cw - 0.40, 0.36, title, size=13.5, bold=True, color=t.navy)
        kit.add_rect(slide, x + 0.20, y + 1.12, cw - 0.40, 0.012, fill=t.border)
        kit.add_text_box(slide, x + 0.20, y + 1.24, cw - 0.40, 1.10, desc, size=10.2, color=t.text, line_spacing=1.35)
