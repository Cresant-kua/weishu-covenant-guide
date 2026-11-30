# -*- coding: utf-8 -*-
"""一键重生成全部页面截图（需要本机 Edge / Chrome 支持 --headless）。

运行：python tools/make_screenshots.py [主题key]
默认主题 sea；会同时生成 6 套配色的对比截图。

产物：
  screenshots/01…08*.png          主流程截图（当前主题）
  screenshots/themes/<theme>-*.png 6 套配色 × 首页/阵营卡
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
SHOTS = os.path.join(ROOT, "screenshots")
THEME_SHOTS = os.path.join(SHOTS, "themes")
THEMES = ["sea", "navy", "graphite", "sand", "moss", "sky"]

EDGE_CANDIDATES = [
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Microsoft\Edge\Application\msedge.exe",
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Google\Chrome\Application\chrome.exe",
]


def find_browser():
    for p in EDGE_CANDIDATES:
        if os.path.exists(p):
            return p
    raise SystemExit("没找到 Edge/Chrome，无法截图")


HARNESS = """<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
html,body{{margin:0;padding:0;background:#1c1c1c}}
iframe{{display:block;border:0}}
</style></head><body>
<iframe id="f"></iframe>
<script>
var q = new URLSearchParams(location.search);
var f = document.getElementById("f");
f.style.width = (q.get("w") || 375) + "px";
f.style.height = (q.get("h") || 900) + "px";
f.src = q.get("src") + "?theme=" + (q.get("theme") || "sea") + (q.get("hash") ? "#" + q.get("hash") : "");
</script></body></html>
"""


def url_of(path):
    return "file:///" + path.replace("\\", "/")


def shot(browser, tmp, out, height, target, theme="sea", hash_=""):
    h = HARNESS.format()
    harness = os.path.join(tmp, "harness.html")
    with open(harness, "w", encoding="utf-8") as f:
        f.write(h)
    q = "?w=375&h=%d&src=%s&theme=%s" % (height, url_of(target), theme)
    if hash_:
        q += "&hash=" + hash_
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-first-run",
        "--hide-scrollbars",
        "--user-data-dir=" + os.path.join(tmp, "prof"),
        "--window-size=380,%d" % height,
        "--virtual-time-budget=7000",
        "--screenshot=" + out,
        url_of(harness) + q,
    ]
    subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
    if not os.path.exists(out):
        raise SystemExit("截图失败: " + out)
    print("  ✓", os.path.relpath(out, ROOT))


def main():
    theme = sys.argv[1] if len(sys.argv) > 1 else "sea"
    browser = find_browser()
    os.makedirs(SHOTS, exist_ok=True)
    os.makedirs(THEME_SHOTS, exist_ok=True)
    index = os.path.join(ROOT, "index.html")

    with tempfile.TemporaryDirectory() as tmp:
        print("主流程截图（theme=%s）" % theme)
        shots = [
            ("01-阵营流派卡.png", 1100, ""),
            ("02-阵营卡-炎.png", 1500, "%2Fcard%2Fcore_yan"),
            ("03-阵营卡-乌萨斯.png", 1500, "%2Fcard%2Fcore_ursus"),
            ("04-特质小盟约.png", 1300, "%2Fextra"),
            ("05-干员检索.png", 1300, "%2Foperators"),
            ("06-装备库.png", 1300, "%2Flibrary"),
            ("07-干员详情.png", 900, "%2Fop%2F%E7%A9%BA%E5%BC%A6"),
        ]
        for name, h, hash_ in shots:
            shot(browser, tmp, os.path.join(SHOTS, name), h, index, theme, hash_)

        # 关于页：临时把遮罩打开后截图
        about_src = os.path.join(ROOT, "_tmp_about.html")
        try:
            with open(index, encoding="utf-8") as f:
                html = f.read()
            html = html.replace('id="aboutMask" hidden', 'id="aboutMask"')
            with open(about_src, "w", encoding="utf-8") as f:
                f.write(html)
            shot(browser, tmp, os.path.join(SHOTS, "08-关于与迭代史.png"), 1200, about_src, theme)
        finally:
            if os.path.exists(about_src):
                os.remove(about_src)

        print("六套配色对比截图")
        for t in THEMES:
            shot(browser, tmp, os.path.join(THEME_SHOTS, "%s-home.png" % t), 1150, index, t)
            shot(browser, tmp, os.path.join(THEME_SHOTS, "%s-card.png" % t), 1500, index, t, "%2Fcard%2Fcore_yan")

    # 对比大图
    subprocess.run([sys.executable, os.path.join(HERE, "make_theme_sheet.py")], check=False)
    print("完成")


if __name__ == "__main__":
    main()
