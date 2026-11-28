# -*- coding: utf-8 -*-
"""生成社交分享图 og-image.png（1200x630）。

运行：python tools/make_og.py
依赖 Pillow + Windows 中文字体（微软雅黑）。
"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "og-image.png")

W, H = 1200, 630
BG = (10, 18, 20)
PANEL = (17, 33, 31)
LINE = (30, 63, 58)
ACCENT = (74, 235, 181)
TEXT = (232, 246, 243)
MUTED = (117, 150, 143)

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

    # 顶部径向光（用一张小图放大 + 模糊模拟）
    glow = Image.new("RGB", (W, H), BG)
    gd = ImageDraw.Draw(glow)
    for r in range(560, 0, -12):
        a = int(52 * (1 - r / 560) ** 2)
        gd.ellipse([-200 - r // 2, -260 - r // 2, 460 + r, 380 + r], fill=(10 + a, 18 + a, 20 + a))
    glow = glow.filter(ImageFilter.GaussianBlur(40))
    img = Image.blend(img, glow, 0.75)
    d = ImageDraw.Draw(img)

    # 左侧文字
    x = 72
    d.ellipse([x, 86, x + 11, 97], fill=ACCENT)
    d.text((x + 22, 80), "卫戍协议 · 规程   /   明日方舟自走棋", font=font(FONT_REG, 22), fill=ACCENT)

    d.text((x - 2, 132), "盟约流派指南", font=font(FONT_BOLD, 76), fill=TEXT)

    d.text((x, 246), "别背阵容，先搞懂", font=font(FONT_REG, 30), fill=MUTED)
    d.text((x, 288), "第几回合该叠到什么程度", font=font(FONT_BOLD, 34), fill=TEXT)

    # 关键词条
    tags = ["10 张阵营流派卡", "回合节奏表", "摆放要点", "143 干员检索"]
    tx, ty = x, 366
    for t in tags:
        f = font(FONT_REG, 20)
        tw = d.textlength(t, font=f)
        d.rounded_rectangle([tx, ty, tx + tw + 28, ty + 38], radius=19, outline=LINE, width=1)
        d.text((tx + 14, ty + 8), t, font=f, fill=(179, 210, 204))
        tx += tw + 40

    # 数据条
    stats = [("143", "干员"), ("26", "盟约"), ("70", "装备"), ("61", "策略")]
    sx, sy = x, 470
    for num, label in stats:
        d.text((sx, sy), num, font=font(FONT_BOLD, 46), fill=ACCENT)
        nw = d.textlength(num, font=font(FONT_BOLD, 46))
        d.text((sx + nw + 8, sy + 22), label, font=font(FONT_REG, 20), fill=MUTED)
        sx += max(nw + 8 + d.textlength(label, font=font(FONT_REG, 20)), 90) + 44

    # 右侧：阵营卡缩略
    names = ["炎", "萨尔贡", "维多利亚", "谢拉格", "阿戈尔", "叙拉古"]
    cw, ch, gap = 176, 104, 14
    gx, gy = 690, 150
    for i, name in enumerate(names):
        cx = gx + (i % 2) * (cw + gap)
        cy = gy + (i // 2) * (ch + gap)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=14, fill=PANEL, outline=LINE, width=1)
        d.text((cx + 16, cy + 16), name, font=font(FONT_BOLD, 26), fill=TEXT)
        d.text((cx + 16, cy + 56), "激活 3 名 · 成员 10", font=font(FONT_REG, 16), fill=MUTED)
        d.rectangle([cx, cy + ch - 3, cx + 46, cy + ch], fill=ACCENT)

    # 底部来源
    d.text((W - 72 - d.textlength("数据：PRTS.wiki · 非官方工具", font=font(FONT_REG, 18)), H - 52),
           "数据：PRTS.wiki · 非官方工具", font=font(FONT_REG, 18), fill=(90, 115, 110))

    # 边框
    d.rounded_rectangle([0, 0, W - 1, H - 1], radius=0, outline=(20, 40, 37), width=2)

    img.save(OUT, "PNG")
    print("saved", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
