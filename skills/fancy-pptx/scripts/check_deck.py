"""PPTX 静态机械质检工具。

在 qlmanage 视觉渲染前运行，自动拦截字体缺失、越界、占位符残留与文本纵向溢出风险。
用法:
    uv run --with python-pptx python check_deck.py <path-to-pptx>
"""

import math
import re
import sys
from pptx import Presentation
from pptx.oxml.ns import qn

PLACEHOLDER_PATTERNS = [
    re.compile(r"\bTODO\b", re.I),
    re.compile(r"\bTBD\b", re.I),
    re.compile(r"\bXXX\b"),
    re.compile(r"Lorem ipsum", re.I),
    re.compile(r"单击此处编辑"),
    re.compile(r"Click to add", re.I),
]


def check_deck(pptx_path: str) -> tuple[list[str], list[str]]:
    prs = Presentation(pptx_path)
    sw = prs.slide_width.inches
    sh = prs.slide_height.inches
    errors: list[str] = []
    warnings: list[str] = []

    for s_idx, slide in enumerate(prs.slides, 1):
        text_boxes: list[tuple[str, float, float, float, float]] = []
        for sh_idx, shape in enumerate(slide.shapes, 1):
            x = shape.left.inches
            y = shape.top.inches
            w = shape.width.inches
            h = shape.height.inches
            if x < -0.02 or y < -0.02 or (x + w) > sw + 0.05 or (y + h) > sh + 0.05:
                warnings.append(
                    f"Slide {s_idx} Shape#{sh_idx} ({shape.name}): 位置越界 "
                    f"[{x:.2f}, {y:.2f}, {x+w:.2f}, {y+h:.2f}] > ({sw:.2f}x{sh:.2f})"
                )

            if shape.has_text_frame:
                _check_text_frame(shape.text_frame, s_idx, shape.name, errors, warnings, w_in=w, h_in=h)
                if shape.text_frame.text.strip():
                    text_boxes.append((shape.name, x, y, x + w, y + h))
            if shape.has_table:
                for r_i, row in enumerate(shape.table.rows):
                    for c_i, cell in enumerate(row.cells):
                        _check_text_frame(
                            cell.text_frame, s_idx, f"{shape.name}[{r_i},{c_i}]", errors, warnings
                        )
        _check_text_overlaps(text_boxes, s_idx, warnings)

    return errors, warnings


def _check_text_overlaps(boxes: list[tuple[str, float, float, float, float]], s_idx: int, warnings: list[str]) -> None:
    """检查同页有字文本框之间是否存在意外碰撞重叠（面积 > 0.04 sq in）。"""
    for i in range(len(boxes)):
        n1, x1a, y1a, x1b, y1b = boxes[i]
        for j in range(i + 1, len(boxes)):
            n2, x2a, y2a, x2b, y2b = boxes[j]
            ox = min(x1b, x2b) - max(x1a, x2a)
            oy = min(y1b, y2b) - max(y1a, y2a)
            if ox > 0.08 and oy > 0.08:
                area = ox * oy
                # 忽略大容器包小文本的情况（重叠接近其中较小框的 80% 视为父子嵌套）
                a1 = max(0.01, (x1b - x1a) * (y1b - y1a))
                a2 = max(0.01, (x2b - x2a) * (y2b - y2a))
                if area > 0.04 and area < 0.75 * min(a1, a2):
                    warnings.append(f"Slide {s_idx}: 文本框重叠风险 ({n1} vs {n2}, 重叠 {area:.2f} in²)")


def _estimate_overflow(tf, w_in: float, h_in: float) -> tuple[bool, float, float]:
    """估算文本框内容所需高度是否超出容器高度。"""
    avail_w_pt = max(12.0, (w_in - 0.08) * 72.0)
    avail_h_pt = max(10.0, (h_in - 0.04) * 72.0)
    total_h_pt = 0.0
    for p in tf.paragraphs:
        txt = p.text
        if not txt:
            total_h_pt += 12.0
            continue
        max_font_pt = p.font.size.pt if p.font.size is not None else 9.0
        for r in p.runs:
            if r.font.size is not None:
                max_font_pt = max(max_font_pt, r.font.size.pt)
        line_sp = p.line_spacing if isinstance(p.line_spacing, (int, float)) else 1.15
        line_width_pt = 0.0
        for ch in txt:
            line_width_pt += max_font_pt * (1.0 if ord(ch) > 127 else 0.54)
        n_lines = max(1, math.ceil(line_width_pt / avail_w_pt))
        total_h_pt += n_lines * max_font_pt * (line_sp if n_lines > 1 else 1.05)
    return total_h_pt > avail_h_pt * 1.18, total_h_pt, avail_h_pt


def _check_text_frame(
    tf, s_idx: int, label: str, errors: list[str], warnings: list[str],
    w_in: float | None = None, h_in: float | None = None,
) -> None:
    full_text = "\n".join(p.text for p in tf.paragraphs).strip()
    if not full_text:
        return
    for pat in PLACEHOLDER_PATTERNS:
        if pat.search(full_text):
            errors.append(f"Slide {s_idx} {label}: 发现占位符残留 -> {full_text[:40]!r}")

    if w_in is not None and h_in is not None and w_in > 0.3 and h_in > 0.2:
        overflow, est_h, avail_h = _estimate_overflow(tf, w_in, h_in)
        if overflow:
            warnings.append(
                f"Slide {s_idx} {label}: 文本可能纵向溢出 "
                f"(估算 {est_h:.0f}pt > 容器 {avail_h:.0f}pt) -> {full_text[:24]!r}"
            )

    for p in tf.paragraphs:
        for run in p.runs:
            txt = run.text
            if not txt.strip():
                continue
            has_zh = any("\u4e00" <= ch <= "\u9fff" for ch in txt)
            if has_zh:
                rPr = run._r.find(qn("a:rPr"))
                ea = rPr.find(qn("a:ea")) if rPr is not None else None
                if ea is None or not ea.get("typeface"):
                    errors.append(f"Slide {s_idx} {label}: 中文 run 缺少 a:ea 字体声明 -> {txt[:20]!r}")


def main() -> int:
    if len(sys.argv) != 2:
        print("用法: python check_deck.py <pptx_path>")
        return 2
    pptx_path = sys.argv[1]
    errors, warnings = check_deck(pptx_path)
    print(f"=== PPTX 质检报告: {pptx_path} ===")
    print(f"错误 (Errors): {len(errors)}  |  警告 (Warnings): {len(warnings)}")
    for e in errors:
        print("  [ERROR]", e)
    for w in warnings:
        print("  [WARN] ", w)
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
