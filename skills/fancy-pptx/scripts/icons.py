"""高清抗锯齿线性图标生成器（纯 Python + Pillow 4x 超采样，零外部素材依赖）。

支持按任意 Theme 颜色实时着色生成透明 PNG，并一键插入 python-pptx 幻灯片。
"""

import os
import tempfile
from PIL import Image, ImageDraw
from pptx.util import Inches


def _rgb_tuple(color) -> tuple[int, int, int, int]:
    if isinstance(color, str):
        c = color.lstrip("#")
        return (int(c[0:2], 16), int(c[2:4], 16), int(c[4:6], 16), 255)
    return (color[0], color[1], color[2], 255)


def render_icon_png(name: str, color, size_px: int = 96, out_path: str | None = None) -> str:
    """用 4x 超采样绘制 24x24 网格线性图标并输出抗锯齿透明 PNG。"""
    scale = 4
    S = size_px * scale
    img = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    rgba = _rgb_tuple(color)
    w = max(2, int(S * 0.08))

    def P(u: float, v: float) -> tuple[int, int]:
        return (int(u / 24.0 * S), int(v / 24.0 * S))

    def line(u1, v1, u2, v2):
        d.line([P(u1, v1), P(u2, v2)], fill=rgba, width=w, joint="curve")

    def rect(u1, v1, u2, v2, r=0):
        x1, y1 = P(u1, v1)
        x2, y2 = P(u2, v2)
        if r > 0:
            d.rounded_rectangle([x1, y1, x2, y2], radius=int(r / 24.0 * S), outline=rgba, width=w)
        else:
            d.rectangle([x1, y1, x2, y2], outline=rgba, width=w)

    def circle(cu, cv, rad):
        x1, y1 = P(cu - rad, cv - rad)
        x2, y2 = P(cu + rad, cv + rad)
        d.ellipse([x1, y1, x2, y2], outline=rgba, width=w)

    def dot(cu, cv, rad=1.1):
        x1, y1 = P(cu - rad, cv - rad)
        x2, y2 = P(cu + rad, cv + rad)
        d.ellipse([x1, y1, x2, y2], fill=rgba)

    def poly(pts):
        d.line([P(u, v) for u, v in pts], fill=rgba, width=w, joint="curve")

    if name == "database":
        d.ellipse([*P(4, 3), *P(20, 8)], outline=rgba, width=w)
        d.arc([*P(4, 10), *P(20, 15)], 0, 180, fill=rgba, width=w)
        d.arc([*P(4, 16), *P(20, 21)], 0, 180, fill=rgba, width=w)
        line(4, 5.5, 4, 18.5)
        line(20, 5.5, 20, 18.5)
    elif name == "company":
        rect(4, 4, 14, 20, r=1)
        rect(14, 9, 20, 20, r=1)
        dot(7.5, 8); dot(10.5, 8)
        dot(7.5, 12); dot(10.5, 12)
        dot(17, 13); dot(17, 16.5)
    elif name == "user":
        circle(12, 7.5, 3.5)
        d.arc([*P(5, 13), *P(19, 24)], 180, 360, fill=rgba, width=w)
    elif name == "users":
        circle(9, 8, 3)
        d.arc([*P(3, 13.5), *P(15, 23)], 180, 360, fill=rgba, width=w)
        circle(16.5, 8.5, 2.3)
        d.arc([*P(13, 14), *P(21, 22)], 210, 350, fill=rgba, width=w)
    elif name == "link":
        rect(3, 9, 11, 15, r=3)
        rect(13, 9, 21, 15, r=3)
        line(9.5, 12, 14.5, 12)
    elif name == "unlink":
        rect(3, 9, 10.5, 15, r=3)
        rect(13.5, 9, 21, 15, r=3)
        line(10, 5, 14, 19)
    elif name == "shield":
        poly([(12, 3), (19, 6), (19, 12), (12, 21), (5, 12), (5, 6), (12, 3)])
        poly([(9, 12), (11, 14.5), (15.5, 9.5)])
    elif name == "check":
        circle(12, 12, 9)
        poly([(8, 12.2), (10.8, 15), (16.5, 9)])
    elif name == "alert":
        poly([(12, 3.5), (21, 19.5), (3, 19.5), (12, 3.5)])
        line(12, 9.5, 12, 14)
        dot(12, 16.8, 1.0)
    elif name == "chart":
        line(3, 20, 21, 20)
        rect(5.5, 12, 8.5, 20)
        rect(10.5, 7, 13.5, 20)
        rect(15.5, 10, 18.5, 20)
    elif name == "trend":
        line(3, 20, 21, 20)
        poly([(4, 15), (9, 11), (13.5, 13.5), (20, 6)])
        poly([(16, 6), (20, 6), (20, 10)])
    elif name == "layers":
        poly([(12, 4), (20, 8.5), (12, 13), (4, 8.5), (12, 4)])
        poly([(4, 12.5), (12, 17), (20, 12.5)])
        poly([(4, 16.5), (12, 21), (20, 16.5)])
    elif name == "flow":
        circle(6, 6, 2.5)
        circle(18, 6, 2.5)
        circle(12, 18, 2.5)
        line(6, 8.5, 10.5, 16)
        line(18, 8.5, 13.5, 16)
    elif name == "clock":
        circle(12, 12, 9)
        poly([(12, 7), (12, 12), (15.5, 14)])
    elif name == "calendar":
        rect(4, 5, 20, 20, r=2)
        line(4, 9.5, 20, 9.5)
        line(8, 3, 8, 6.5)
        line(16, 3, 16, 6.5)
    elif name == "filter":
        poly([(3.5, 5), (20.5, 5), (14, 12.5), (14, 19), (10, 17), (10, 12.5), (3.5, 5)])
    elif name == "merge":
        circle(6, 6, 2); circle(6, 18, 2); circle(18, 12, 2.2)
        line(8, 6.5, 16, 11.5)
        line(8, 17.5, 16, 12.5)
    elif name == "target":
        circle(12, 12, 9)
        circle(12, 12, 5.2)
        dot(12, 12, 1.8)
    elif name == "search":
        circle(10.5, 10.5, 6.5)
        line(15.2, 15.2, 20.5, 20.5)
    elif name == "settings":
        circle(12, 12, 3.5)
        circle(12, 12, 8)
    elif name == "file":
        poly([(6, 3), (15, 3), (19, 7), (19, 21), (6, 21), (6, 3)])
        line(9, 11, 16, 11)
        line(9, 15, 16, 15)
    elif name == "globe":
        circle(12, 12, 9)
        line(3, 12, 21, 12)
        d.arc([*P(8, 3), *P(16, 21)], 270, 90, fill=rgba, width=w)
        d.arc([*P(8, 3), *P(16, 21)], 90, 270, fill=rgba, width=w)
    else:
        # 默认菱形节点图标
        poly([(12, 4), (20, 12), (12, 20), (4, 12), (12, 4)])
        dot(12, 12, 1.8)

    out_img = img.resize((size_px, size_px), Image.Resampling.LANCZOS)
    if out_path is None:
        fd, out_path = tempfile.mkstemp(prefix=f"icon_{name}_", suffix=".png")
        os.close(fd)
    out_img.save(out_path, "PNG")
    return out_path


def add_icon(slide, name: str, x: float, y: float, size_in: float = 0.34, color="#004493"):
    """生成指定颜色的高清透明图标并直接插入幻灯片。"""
    png_path = render_icon_png(name, color=color, size_px=96)
    try:
        return slide.shapes.add_picture(png_path, Inches(x), Inches(y), Inches(size_in), Inches(size_in))
    finally:
        if os.path.exists(png_path):
            os.remove(png_path)
