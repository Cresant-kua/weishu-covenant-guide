# -*- coding: utf-8 -*-
"""打包一份"只含站点文件"的 zip，用于 Netlify Drop / 任意静态托管的拖拽上传。

运行：python tools/pack_site.py
产物：weishu-guide-site.zip（在项目根目录）
"""
import os
import zipfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "weishu-guide-site.zip")

INCLUDE_FILES = ["index.html", "favicon.svg", "og-image.png", ".nojekyll", "README.md"]
INCLUDE_DIRS = ["src"]


def main():
    n = 0
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        for f in INCLUDE_FILES:
            p = os.path.join(ROOT, f)
            if os.path.exists(p):
                z.write(p, f)
                n += 1
        for d in INCLUDE_DIRS:
            base = os.path.join(ROOT, d)
            for dirpath, _, files in os.walk(base):
                for name in files:
                    full = os.path.join(dirpath, name)
                    rel = os.path.relpath(full, ROOT).replace("\\", "/")
                    z.write(full, rel)
                    n += 1
    print("zipped %d files -> %s (%d bytes)" % (n, OUT, os.path.getsize(OUT)))


if __name__ == "__main__":
    main()
