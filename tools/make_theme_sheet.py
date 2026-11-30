# -*- coding: utf-8 -*-
"""把 6 套配色的截图拼成一张对比图，方便一眼挑选。

前置：先按 themes 生成 screenshots/themes/{theme}-{home|card}.png
运行：python tools/make_theme_sheet.py
产物：screenshots/themes/_对比图.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SRC = os.path.join(ROOT, "screenshots", "themes")
OUT = os.path.join(SRC, "_对比图.png")

FONT_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_REG = r"C:\Windows\Fonts\msyh.ttc"

THEMES = [
    ("sea", "深青 · S.W.E.E.P.", "默认，游戏内界面感", "#0a1214", "#4aebb5"),
    ("navy", "深蓝 · 战术终端", "冷色，对比最高", "#060b13", "#5ac8fa"),
    ("graphite", "石墨 · 琥珀", "中性暗底，重点色最跳", "#111113", "#ffb347"),
    ("sand", "暖白 · 沙盘", "浅色，久看最不累", "#f4f1e8", "#0f766e"),
    ("moss", "墨绿 · 羊皮纸", "浅色，军务文书感", "#eceee1", "#4d6b2f"),
    ("sky", "冷白 · 简报", "浅色，最干净利落", "#eef2f7", "#0369a1"),
]

CELL_W = 300          # 每列缩略图宽度
CROP_H = 820          # 截取源图高度（只看首屏）
GAP = 18
PAD = 40
LABEL_H = 92
TITLE_H = 108
ROW_GAP = 30


def font(path, size):
    try:
        return ImageFont.truetype(path, size)
    except OSError:
        return ImageFont.load_default()


def cell(theme, kind, target_w):
    p = os.path.join(SRC, "%s-%s.png" % (theme, kind))
    im = Image.open(p).convert("RGB")
    im = im.crop((0, 0, im.width, min(CROP_H, im.height)))
    h = int(im.height * target_w / im.width)
    return im.resize((target_w, h), Image.LANCZOS)


def main():
    thumbs = {}
    for key, _, _, _, _ in THEMES:
        thumbs[(key, "home")] = cell(key, "home", CELL_W)
        thumbs[(key, "card")] = cell(key, "card", CELL_W)

    row_h = max(t.height for t in thumbs.values())
    cols = len(THEMES)
    W = PAD * 2 + cols * CELL_W + (cols - 1) * GAP
    H = PAD + TITLE_H + LABEL_H + row_h * 2 + ROW_GAP + PAD

    img = Image.new("RGB", (W, H), (14, 14, 16))
    d = ImageDraw.Draw(img)

    d.text((PAD, PAD - 6), "配色方案 6 选 1", font=font(FONT_BOLD, 34), fill=(240, 240, 238))
    d.text((PAD, PAD + 42), "同一页面、同一套排版，只换颜色变量 · 每列上为首页、下为阵营卡（炎）",
           font=font(FONT_REG, 17), fill=(140, 140, 138))

    for i, (key, name, desc, bg, accent) in enumerate(THEMES):
        x = PAD + i * (CELL_W + GAP)
        y = PAD + TITLE_H

        d.rectangle([x, y, x + CELL_W, y + LABEL_H - 14], fill=(26, 26, 29))
        d.rectangle([x, y, x + 6, y + LABEL_H - 14], fill=accent)
        d.text((x + 16, y + 10), name, font=font(FONT_BOLD, 19), fill=(238, 238, 235))
        d.text((x + 16, y + 40), desc, font=font(FONT_REG, 13), fill=(150, 150, 148))

        # 色板：背景 / 重点色
        sw = 16
        d.rounded_rectangle([x + CELL_W - 62, y + 12, x + CELL_W - 62 + 22, y + 12 + 22], radius=5, fill=bg, outline=(90, 90, 90))
        d.rounded_rectangle([x + CELL_W - 34, y + 12, x + CELL_W - 34 + 22, y + 12 + 22], radius=5, fill=accent)

        yy = y + LABEL_H
        img.paste(thumbs[(key, "home")], (x, yy))
        img.paste(thumbs[(key, "card")], (x, yy + row_h + ROW_GAP))

    d.text((PAD, H - 26), "截图 375×812 视图 · 主题可用 ?theme=sea|navy|graphite|sand|moss|sky 切换",
           font=font(FONT_REG, 14), fill=(110, 110, 108))

    img.save(OUT, "PNG")
    print("saved", OUT, img.size, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
