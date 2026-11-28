# -*- coding: utf-8 -*-
"""下载《卫戍协议·规程》PRTS 页面的原始 wikitext，保存到 data/raw_wikitext.txt。

数据来源：PRTS.wiki（玩家共同构筑的明日方舟中文 wiki）
页面：卫戍协议·规程/PRTS盟约记录
用法：python tools/fetch_raw.py
"""
import os
import urllib.parse
import urllib.request
import gzip

TITLE = "卫戍协议·规程/PRTS盟约记录"
BASE = "https://prts.wiki/index.php?title={}&action=raw"

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "data", "raw_wikitext.txt")


def main():
    url = BASE.format(urllib.parse.quote(TITLE))
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36"
            ),
            "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
            "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8",
            "Referer": "https://prts.wiki/",
        },
    )
    with urllib.request.urlopen(req, timeout=60) as r:
        data = r.read()
        enc = r.headers.get("Content-Encoding")
    if enc == "gzip":
        data = gzip.decompress(data)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "wb") as f:
        f.write(data)
    print("saved", os.path.normpath(OUT), len(data), "bytes")


if __name__ == "__main__":
    main()
