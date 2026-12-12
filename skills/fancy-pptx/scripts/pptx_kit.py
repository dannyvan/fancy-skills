"""咨询风原生 PPTX 组件库（基于 python-pptx）。

提供多主题配色系统、原生图表封装、母版占位符探测、跨平台字体三端声明、
去阴影、细线箭头、无竖线表格、矢量微图标及 qlmanage 逐页渲染工具。
"""

from dataclasses import dataclass
import os
import subprocess
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE, MSO_CONNECTOR
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.chart.data import CategoryChartData
from pptx.oxml.ns import qn
from pptx.oxml import parse_xml


@dataclass(frozen=True)
class Theme:
    name: str
    navy: RGBColor
    primary: RGBColor
    accent: RGBColor
    canvas: RGBColor
    ice: RGBColor
    ice_dark: RGBColor
    border: RGBColor
    teal: RGBColor
    amber: RGBColor
    text: RGBColor
    muted: RGBColor


THEMES: dict[str, Theme] = {
    "business_blue": Theme(
        name="商务深蓝（默认）",
        navy=RGBColor(0x00, 0x28, 0x59),
        primary=RGBColor(0x00, 0x44, 0x93),
        accent=RGBColor(0x60, 0xAD, 0xFD),
        canvas=RGBColor(0xF6, 0xF8, 0xFB),
        ice=RGBColor(0xF0, 0xF5, 0xFA),
        ice_dark=RGBColor(0xE3, 0xED, 0xF8),
        border=RGBColor(0xDC, 0xE5, 0xF0),
        teal=RGBColor(0x0D, 0x94, 0x88),
        amber=RGBColor(0xD9, 0x77, 0x06),
        text=RGBColor(0x1E, 0x29, 0x3B),
        muted=RGBColor(0x52, 0x60, 0x71),
    ),
    "tech_slate": Theme(
        name="极简科技灰蓝",
        navy=RGBColor(0x0F, 0x17, 0x2A),
        primary=RGBColor(0x25, 0x63, 0xEB),
        accent=RGBColor(0x38, 0xBD, 0xF8),
        canvas=RGBColor(0xF8, 0xFA, 0xFC),
        ice=RGBColor(0xF1, 0xF5, 0xF9),
        ice_dark=RGBColor(0xE2, 0xE8, 0xF0),
        border=RGBColor(0xCB, 0xD5, 0xE1),
        teal=RGBColor(0x05, 0x96, 0x69),
        amber=RGBColor(0xEA, 0x58, 0x0C),
        text=RGBColor(0x0F, 0x17, 0x2A),
        muted=RGBColor(0x47, 0x55, 0x69),
    ),
    "jp_ponchie": Theme(
        name="日企高密度图解",
        navy=RGBColor(0x0B, 0x25, 0x45),
        primary=RGBColor(0x00, 0x5A, 0x9C),
        accent=RGBColor(0x00, 0xA3, 0xE0),
        canvas=RGBColor(0xFF, 0xFF, 0xFF),
        ice=RGBColor(0xF4, 0xF7, 0xFA),
        ice_dark=RGBColor(0xE6, 0xEE, 0xF6),
        border=RGBColor(0xC8, 0xD6, 0xE5),
        teal=RGBColor(0x0E, 0x7C, 0x7B),
        amber=RGBColor(0xD9, 0x77, 0x06),
        text=RGBColor(0x1A, 0x20, 0x2C),
        muted=RGBColor(0x4A, 0x55, 0x68),
    ),
    "warm_training": Theme(
        name="暖调培训分享",
        navy=RGBColor(0x1E, 0x29, 0x3B),
        primary=RGBColor(0xB4, 0x53, 0x09),
        accent=RGBColor(0xF5, 0x9E, 0x0B),
        canvas=RGBColor(0xFD, 0xFB, 0xF7),
        ice=RGBColor(0xF7, 0xF3, 0xEB),
        ice_dark=RGBColor(0xFE, 0xF3, 0xC7),
        border=RGBColor(0xE7, 0xDF, 0xD3),
        teal=RGBColor(0x0F, 0x76, 0x6E),
        amber=RGBColor(0xD9, 0x77, 0x06),
        text=RGBColor(0x29, 0x25, 0x24),
        muted=RGBColor(0x57, 0x53, 0x4E),
    ),
}


def get_theme(name: str = "business_blue") -> Theme:
    return THEMES.get(name, THEMES["business_blue"])


def theme_from_hex(primary_hex: str, navy_hex: str | None = None, accent_hex: str | None = None) -> Theme:
    """根据客户主品牌色（如 #004493）一键派生整套协调主题色。"""
    p = primary_hex.lstrip("#")
    r, g, b = int(p[0:2], 16), int(p[2:4], 16), int(p[4:6], 16)
    primary = RGBColor(r, g, b)
    if navy_hex:
        nh = navy_hex.lstrip("#")
        navy = RGBColor(int(nh[0:2], 16), int(nh[2:4], 16), int(nh[4:6], 16))
    else:
        navy = RGBColor(max(0, int(r * 0.55)), max(0, int(g * 0.55)), max(0, int(b * 0.65)))
    if accent_hex:
        ah = accent_hex.lstrip("#")
        accent = RGBColor(int(ah[0:2], 16), int(ah[2:4], 16), int(ah[4:6], 16))
    else:
        accent = RGBColor(min(255, int(r + (255 - r) * 0.45)), min(255, int(g + (255 - g) * 0.45)), min(255, int(b + (255 - b) * 0.45)))
    base = THEMES["business_blue"]
    return Theme(
        name=f"custom_{p}",
        navy=navy,
        primary=primary,
        accent=accent,
        canvas=base.canvas,
        ice=base.ice,
        ice_dark=base.ice_dark,
        border=base.border,
        teal=base.teal,
        amber=base.amber,
        text=base.text,
        muted=base.muted,
    )


# 向后兼容的默认色板常量
C_NAVY = THEMES["business_blue"].navy
C_NAVY_DEEP = RGBColor(0x00, 0x1A, 0x3D)
C_BLUE = THEMES["business_blue"].primary
C_SKY = THEMES["business_blue"].accent
C_CANVAS = THEMES["business_blue"].canvas
C_ICE = THEMES["business_blue"].ice
C_ICE_DARK = THEMES["business_blue"].ice_dark
C_BORDER = THEMES["business_blue"].border
C_TEAL = THEMES["business_blue"].teal
C_TEAL_BG = RGBColor(0xE6, 0xF7, 0xF5)
C_AMBER = THEMES["business_blue"].amber
C_AMBER_BG = RGBColor(0xFE, 0xF4, 0xDF)
C_SLATE = RGBColor(0x64, 0x74, 0x8B)
C_SLATE_BG = RGBColor(0xEB, 0xEF, 0xF5)
C_RED = RGBColor(0xC2, 0x41, 0x0C)
C_TEXT = THEMES["business_blue"].text
C_MUTED = THEMES["business_blue"].muted
C_LIGHT_MUTED = RGBColor(0x94, 0xA3, 0xB8)
C_WHITE = RGBColor(0xFF, 0xFF, 0xFF)

FONT_ZH = "微软雅黑"
FONT_MONO = "Menlo"


def set_run_font(run, size, bold=False, color=C_TEXT, font_name=FONT_ZH):
    """同步设置 latin / ea / cs 三端字体，确保中文与等宽代码跨平台不回退。"""
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.color.rgb = color
    run.font.name = font_name
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:latin", "a:ea", "a:cs"):
        el = rPr.find(qn(tag))
        if el is None:
            el = parse_xml(
                f'<{tag} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" typeface="{font_name}"/>'
            )
            rPr.append(el)
        else:
            el.set("typeface", font_name)


def disable_shadow(shp):
    """移除形状默认阴影，保持扁平现代质感。"""
    shp.shadow.inherit = False
    spPr = shp._element.spPr
    effectLst = spPr.find(qn("a:effectLst"))
    if effectLst is None:
        effectLst = parse_xml('<a:effectLst xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"/>')
        spPr.append(effectLst)


def set_dashed(shp, dash_type="dash"):
    """为线条设置虚线样式。"""
    ln = shp._element.spPr.find(qn("a:ln"))
    if ln is not None:
        prstDash = parse_xml(
            f'<a:prstDash xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" val="{dash_type}"/>'
        )
        ln.append(prstDash)


def add_text_box(slide, x, y, w, h, text, size=12, bold=False, color=C_TEXT,
                 align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.TOP, line_spacing=1.22, font_name=FONT_ZH):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = Inches(0.03)
    tf.margin_right = Inches(0.03)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = line_spacing
        run = p.add_run()
        run.text = line
        set_run_font(run, size=size, bold=bold, color=color, font_name=font_name)
    return tb


def add_rect(slide, x, y, w, h, fill=None, line=None, line_w=0.8, rounded=False, radius=0.04):
    stype = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(stype, Inches(x), Inches(y), Inches(w), Inches(h))
    disable_shadow(shp)
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = radius
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if line is not None:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    return shp


def add_circle(slide, x, y, d, fill=None, line=None, line_w=1.0):
    shp = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x), Inches(y), Inches(d), Inches(d))
    disable_shadow(shp)
    if fill is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    else:
        shp.fill.background()
    if line is not None:
        shp.line.color.rgb = line
        shp.line.width = Pt(line_w)
    else:
        shp.line.fill.background()
    return shp


def add_line(slide, x1, y1, x2, y2, color=C_BORDER, width=1.0, dashed=False):
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    disable_shadow(conn)
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if dashed:
        set_dashed(conn, "dash")
    return conn


def add_slim_arrow(slide, direction, x, y, length, color=C_BLUE, width=1.4):
    tri_s = 0.09
    if direction == "right":
        add_line(slide, x, y, x + length - tri_s, y, color=color, width=width)
        tri = slide.shapes.add_shape(
            MSO_SHAPE.ISOSCELES_TRIANGLE,
            Inches(x + length - tri_s), Inches(y - tri_s / 2), Inches(tri_s), Inches(tri_s),
        )
        tri.rotation = 90
    elif direction == "down":
        add_line(slide, x, y, x, y + length - tri_s, color=color, width=width)
        tri = slide.shapes.add_shape(
            MSO_SHAPE.ISOSCELES_TRIANGLE,
            Inches(x - tri_s / 2), Inches(y + length - tri_s), Inches(tri_s), Inches(tri_s),
        )
        tri.rotation = 180
    elif direction == "left":
        add_line(slide, x + tri_s, y, x + length, y, color=color, width=width)
        tri = slide.shapes.add_shape(
            MSO_SHAPE.ISOSCELES_TRIANGLE,
            Inches(x), Inches(y - tri_s / 2), Inches(tri_s), Inches(tri_s),
        )
        tri.rotation = 270
    else:
        raise ValueError(f"Unsupported direction: {direction}")
    disable_shadow(tri)
    tri.fill.solid()
    tri.fill.fore_color.rgb = color
    tri.line.fill.background()
    return tri


def add_header_footer(slide, section_tag, action_title, subtitle, page_num, total_pages,
                      footer_title, primary_color=C_BLUE, title_color=C_NAVY, theme: Theme | None = None):
    t = theme or get_theme()
    p_col = theme.primary if theme else primary_color
    t_col = theme.navy if theme else title_color
    add_rect(slide, 0, 0, 13.333, 7.5, fill=t.canvas)
    add_rect(slide, 0, 0, 13.333, 0.06, fill=p_col)
    add_rect(slide, 0.65, 0.28, 0.06, 0.22, fill=p_col)
    add_text_box(slide, 0.78, 0.25, 6.5, 0.28, section_tag, size=9.5, bold=True, color=p_col)
    add_text_box(slide, 0.65, 0.54, 12.033, 0.44, action_title, size=20, bold=True, color=t_col)
    if subtitle:
        add_text_box(slide, 0.65, 0.96, 12.033, 0.26, subtitle, size=10, color=t.muted)
    add_rect(slide, 0.65, 1.28, 12.033, 0.012, fill=t.border)
    add_rect(slide, 0.65, 7.08, 12.033, 0.01, fill=t.border)
    add_text_box(slide, 0.65, 7.13, 6.0, 0.26, footer_title, size=8.8, color=C_LIGHT_MUTED)
    add_text_box(slide, 11.4, 7.13, 1.283, 0.26, f"{page_num:02d}  /  {total_pages:02d}",
                 size=8.8, bold=True, color=t.muted, align=PP_ALIGN.RIGHT, font_name=FONT_MONO)


def style_cell(cell, text, size=10, bold=False, color=C_TEXT, fill=None,
               align=PP_ALIGN.LEFT, font_name=FONT_ZH, pad_v=0.04):
    if fill is not None:
        cell.fill.solid()
        cell.fill.fore_color.rgb = fill
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    cell.margin_left = Inches(0.09)
    cell.margin_right = Inches(0.07)
    cell.margin_top = Inches(pad_v)
    cell.margin_bottom = Inches(pad_v)
    tf = cell.text_frame
    tf.word_wrap = True
    lines = text.split("\n")
    for idx, line in enumerate(lines):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = 1.15
        run = p.add_run()
        run.text = line
        set_run_font(run, size=size, bold=bold, color=color, font_name=font_name)


def clean_table_borders(tbl, border_hex="DCE5F0"):
    for row in tbl.rows:
        for cell in row.cells:
            tcPr = cell._tc.get_or_add_tcPr()
            for side in ("lnL", "lnR", "lnT", "lnB"):
                old = tcPr.find(qn(f"a:{side}"))
                if old is not None:
                    tcPr.remove(old)
            for side in ("lnL", "lnR"):
                tcPr.append(
                    parse_xml(f'<a:{side} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"><a:noFill/></a:{side}>')
                )
            for side in ("lnT", "lnB"):
                tcPr.append(
                    parse_xml(
                        f'<a:{side} xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" w="6350">'
                        f'<a:solidFill><a:srgbClr val="{border_hex}"/></a:solidFill></a:{side}>'
                    )
                )


def draw_vector_icon(slide, kind, x, y, accent):
    add_rect(slide, x, y, 0.44, 0.44, fill=C_ICE, line=C_BORDER, line_w=0.6, rounded=True, radius=0.22)
    if kind == "mismatch":
        add_rect(slide, x + 0.10, y + 0.11, 0.16, 0.14, fill=None, line=accent, line_w=1.3)
        add_rect(slide, x + 0.18, y + 0.19, 0.16, 0.14, fill=accent, line=C_WHITE, line_w=0.8)
    elif kind == "fork":
        add_circle(slide, x + 0.08, y + 0.17, 0.10, fill=accent)
        add_line(slide, x + 0.18, y + 0.22, x + 0.28, y + 0.14, color=accent, width=1.2)
        add_line(slide, x + 0.18, y + 0.22, x + 0.28, y + 0.30, color=accent, width=1.2)
        add_circle(slide, x + 0.27, y + 0.10, 0.09, fill=None, line=accent, line_w=1.2)
        add_circle(slide, x + 0.27, y + 0.26, 0.09, fill=None, line=accent, line_w=1.2)
    elif kind == "broken":
        add_rect(slide, x + 0.08, y + 0.16, 0.13, 0.12, fill=None, line=accent, line_w=1.3, rounded=True, radius=0.4)
        add_rect(slide, x + 0.23, y + 0.16, 0.13, 0.12, fill=None, line=accent, line_w=1.3, rounded=True, radius=0.4)
        add_line(slide, x + 0.20, y + 0.11, x + 0.24, y + 0.33, color=C_RED, width=1.2)
    elif kind == "chart":
        add_rect(slide, x + 0.10, y + 0.23, 0.06, 0.11, fill=accent)
        add_rect(slide, x + 0.19, y + 0.13, 0.06, 0.21, fill=accent)
        add_rect(slide, x + 0.28, y + 0.18, 0.06, 0.16, fill=C_SKY)


def add_native_chart(slide, chart_kind, x, y, w, h, categories, series_dict,
                     theme: Theme | None = None, title: str | None = None, show_data_labels: bool = True):
    """添加调好商务样式的原生可编辑图表（column / bar / line / pie）。"""
    t = theme or get_theme()
    kind_map = {
        "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
        "bar": XL_CHART_TYPE.BAR_CLUSTERED,
        "line": XL_CHART_TYPE.LINE_MARKERS,
        "pie": XL_CHART_TYPE.PIE,
    }
    xl_type = kind_map.get(chart_kind, XL_CHART_TYPE.COLUMN_CLUSTERED)
    chart_data = CategoryChartData()
    chart_data.categories = categories
    for s_name, s_vals in series_dict.items():
        chart_data.add_series(s_name, s_vals)

    chart_frame = slide.shapes.add_chart(xl_type, Inches(x), Inches(y), Inches(w), Inches(h), chart_data)
    chart = chart_frame.chart
    chart.has_title = bool(title)
    if title:
        chart.chart_title.text_frame.text = title
        for p in chart.chart_title.text_frame.paragraphs:
            for r in p.runs:
                set_run_font(r, 11, bold=True, color=t.navy)

    palette = [t.primary, t.teal, t.accent, t.amber, t.navy]
    plot = chart.plots[0]
    plot.has_data_labels = show_data_labels
    if show_data_labels:
        dl = plot.data_labels
        dl.font.size = Pt(8.5)
        dl.font.color.rgb = t.text
        dl.font.name = FONT_ZH
        if chart_kind == "column":
            dl.position = XL_LABEL_POSITION.OUTSIDE_END

    for idx, series in enumerate(plot.series):
        col = palette[idx % len(palette)]
        if chart_kind == "line":
            series.format.line.color.rgb = col
            series.format.line.width = Pt(2.0)
        else:
            series.format.fill.solid()
            series.format.fill.fore_color.rgb = col

    chart.has_legend = len(series_dict) > 1 or chart_kind == "pie"
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False
        chart.legend.font.size = Pt(9)
        chart.legend.font.name = FONT_ZH

    if chart_kind != "pie":
        cat_ax = chart.category_axis
        cat_ax.tick_labels.font.size = Pt(9)
        cat_ax.tick_labels.font.name = FONT_ZH
        cat_ax.tick_labels.font.color.rgb = t.muted
        val_ax = chart.value_axis
        val_ax.has_major_gridlines = True
        val_ax.major_gridlines.format.line.color.rgb = t.border
        val_ax.major_gridlines.format.line.width = Pt(0.5)
        val_ax.tick_labels.font.size = Pt(8.5)
        val_ax.tick_labels.font.color.rgb = t.muted
    return chart_frame


def inspect_template(pptx_path: str) -> dict:
    """探测既有 .pptx/.potx 母版与版式占位符，用于“保留客户母版只填内容”模式。"""
    prs = Presentation(pptx_path)
    layouts = []
    for idx, layout in enumerate(prs.slide_layouts):
        phs = [
            {"idx": ph.placeholder_format.idx, "name": ph.name, "type": str(ph.placeholder_format.type)}
            for ph in layout.placeholders
        ]
        layouts.append({"layout_idx": idx, "name": layout.name, "placeholders": phs})
    return {
        "slide_width_in": round(prs.slide_width.inches, 3),
        "slide_height_in": round(prs.slide_height.inches, 3),
        "layouts": layouts,
    }


def fill_template_slide(prs: Presentation, layout_idx: int, placeholders: dict[int, str]):
    """基于既有母版版式新建一页，并往指定占位符 idx 填入文本（保留母版全部样式）。"""
    slide = prs.slides.add_slide(prs.slide_layouts[layout_idx])
    for ph in slide.placeholders:
        p_idx = ph.placeholder_format.idx
        if p_idx in placeholders and ph.has_text_frame:
            tf = ph.text_frame
            lines = str(placeholders[p_idx]).split("\n")
            for i, line in enumerate(lines):
                p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
                if p.runs:
                    p.runs[0].text = line
                    for extra in p.runs[1:]:
                        extra.text = ""
                else:
                    p.text = line
    return slide


def replace_text_preserve_style(slide, replacements: dict[str, str]) -> int:
    """在既有 PPTX 页上原地替换文本，在 run 级别操作以保留原字体/字号/颜色。"""
    count = 0

    def _replace_tf(tf):
        nonlocal count
        for p in tf.paragraphs:
            for r in p.runs:
                for old, new in replacements.items():
                    if old in r.text:
                        r.text = r.text.replace(old, new)
                        count += 1

    for shp in slide.shapes:
        if shp.has_text_frame:
            _replace_tf(shp.text_frame)
        if shp.has_table:
            for row in shp.table.rows:
                for cell in row.cells:
                    _replace_tf(cell.text_frame)
    return count


def delete_slide(prs: Presentation, slide_index: int) -> None:
    """安全删除指定索引（0-based）的幻灯片并清理关系 XML。"""
    sldIdLst = prs.slides._sldIdLst
    sldId = list(sldIdLst)[slide_index]
    rId = sldId.rId
    prs.part.drop_rel(rId)
    sldIdLst.remove(sldId)


def move_slide(prs: Presentation, from_index: int, to_index: int) -> None:
    """调整幻灯片顺序（0-based）。"""
    sldIdLst = prs.slides._sldIdLst
    slides = list(sldIdLst)
    el = slides[from_index]
    sldIdLst.remove(el)
    sldIdLst.insert(to_index, el)


def render_preview_pngs(builders, out_dir, slide_w=13.333, slide_h=7.5, size=1600):
    """逐页拆出并渲染为 PNG 预览：macOS 优先使用 qlmanage，其他平台回退至 LibreOffice + PyMuPDF。"""
    import shutil
    os.makedirs(out_dir, exist_ok=True)
    tmp_dir = os.path.join(out_dir, "_tmp_single")
    os.makedirs(tmp_dir, exist_ok=True)
    has_ql = shutil.which("qlmanage") is not None
    has_soffice = shutil.which("soffice") is not None
    rendered = []

    for i, builder in enumerate(builders, 1):
        prs = Presentation()
        prs.slide_width = Inches(slide_w)
        prs.slide_height = Inches(slide_h)
        builder(prs)
        tmp_pptx = os.path.join(tmp_dir, f"slide_{i:02d}.pptx")
        prs.save(tmp_pptx)
        dst_png = os.path.join(out_dir, f"slide_{i:02d}.png")

        if has_ql:
            subprocess.run(
                ["qlmanage", "-t", "-s", str(size), "-o", out_dir, tmp_pptx],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            os.replace(os.path.join(out_dir, f"slide_{i:02d}.pptx.png"), dst_png)
        elif has_soffice:
            subprocess.run(
                ["soffice", "--headless", "--convert-to", "pdf", "--outdir", tmp_dir, tmp_pptx],
                check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            import fitz  # PyMuPDF
            doc = fitz.open(os.path.join(tmp_dir, f"slide_{i:02d}.pdf"))
            doc[0].get_pixmap(dpi=150).save(dst_png)
        else:
            raise RuntimeError("未检测到 qlmanage (macOS) 或 soffice (LibreOffice)，无法渲染预览图")

        rendered.append(dst_png)
    return rendered
