# -*- coding: utf-8 -*-
"""生成社交分享图 og-image.png（1200x630），配色跟随站点默认主题「暖白 · 沙盘」。

运行：python tools/make_og.py
依赖 Pillow + Windows 中文字体（微软雅黑）。
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "og-image.png")

W, H = 1200, 630

# —— 暖白 · 沙盘（与 src/style.css 的 html[data-theme="sand"] 对齐）
BG = (244, 241, 232)       # #f4f1e8
BG_DEEP = (236, 231, 219)  # 轻微加深，做层次
PANEL = (255, 255, 255)    # #ffffff
LINE = (221, 213, 194)     # #ddd5c2
ACCENT = (15, 118, 110)    # #0f766e
ACCENT_SOFT = (214, 232, 227)
TEXT = (29, 43, 40)        # #1d2b28
TEXT_2 = (75, 92, 85)      # #4b5c55
MUTED = (125, 141, 134)    # #7d8d86

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def main():
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    # 浅色主题下不做大面积光晕（会把米白染成绿灰），只用一层很淡的纸感阴影
    shade = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(shade)
    sd.ellipse([W - 420, -280, W + 300, 360], fill=BG_DEEP + (110,))
    sd.ellipse([-320, H - 260, 420, H + 220], fill=(236, 230, 216) + (90,))
    shade = shade.filter(ImageFilter.GaussianBlur(90))
    img = Image.alpha_composite(img.convert("RGBA"), shade).convert("RGB")
    d = ImageDraw.Draw(img)

    x = 72
    # 顶部小标
    d.ellipse([x, 86, x + 11, 97], fill=ACCENT)
    d.text((x + 22, 80), "卫戍协议 · 规程   /   明日方舟自走棋", font=font(FONT_REG, 22), fill=ACCENT)

    # 主标题
    d.text((x - 2, 130), "盟约流派指南", font=font(FONT_BOLD, 76), fill=TEXT)

    # 副标题两行
    d.text((x, 246), "别背阵容，先搞懂", font=font(FONT_REG, 30), fill=TEXT_2)
    d.text((x, 288), "第几回合该叠到什么程度", font=font(FONT_BOLD, 34), fill=TEXT)

    # 关键词条
    tags = ["10 张阵营流派卡", "回合节奏表", "摆放要点", "143 干员检索"]
    tx, ty = x, 366
    for t in tags:
        f = font(FONT_REG, 20)
        tw = d.textlength(t, font=f)
        d.rounded_rectangle([tx, ty, tx + tw + 28, ty + 38], radius=19, fill=None, outline=LINE, width=1)
        d.text((tx + 14, ty + 8), t, font=f, fill=TEXT_2)
        tx += tw + 40

    # 数据条
    stats = [("143", "干员"), ("26", "盟约"), ("70", "装备"), ("61", "策略")]
    sx, sy = x, 470
    for num, label in stats:
        d.text((sx, sy), num, font=font(FONT_BOLD, 46), fill=ACCENT)
        nw = d.textlength(num, font=font(FONT_BOLD, 46))
        d.text((sx + nw + 8, sy + 22), label, font=font(FONT_REG, 20), fill=MUTED)
        sx += max(nw + 8 + d.textlength(label, font=font(FONT_REG, 20)), 90) + 44

    # 右侧阵营卡缩略
    names = ["炎", "萨尔贡", "维多利亚", "谢拉格", "阿戈尔", "叙拉古"]
    cw, ch, gap = 176, 104, 14
    gx, gy = 690, 150
    for i, name in enumerate(names):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + gap)
        # 阴影一档
        d.rounded_rectangle([cx + 2, cy + 3, cx + cw + 2, cy + ch + 3], radius=14, fill=(226, 220, 206))
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=14, fill=PANEL, outline=LINE, width=1)
        d.text((cx + 16, cy + 16), name, font=font(FONT_BOLD, 26), fill=TEXT)
        d.text((cx + 16, cy + 56), "激活 3 名 · 成员 10", font=font(FONT_REG, 16), fill=MUTED)
        d.rectangle([cx, cy + ch - 3, cx + 46, cy + ch], fill=ACCENT)

    # 底部来源
    src_text = "数据：PRTS.wiki · 非官方工具"
    d.text((W - 72 - d.textlength(src_text, font=font(FONT_REG, 18)), H - 50),
           src_text, font=font(FONT_REG, 18), fill=(156, 166, 158))

    # 边框
    d.rectangle([0, 0, W - 1, H - 1], outline=(230, 223, 209), width=2)

    img.save(OUT, "PNG")
    print("saved", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()


