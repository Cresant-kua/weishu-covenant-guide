# -*- coding: utf-8 -*-
"""生成指向线上站点的二维码（放进简历/作品集 PDF 时很有用）。

依赖：pip install segno
运行：python tools/make_qr.py [网址]
产物：qrcode.png（600×600，深色底，与站点同色系）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
OUT = os.path.join(ROOT, "qrcode.png")
OUT_PRINT = os.path.join(ROOT, "qrcode-print.png")
DEFAULT_URL = "https://cresant-kua.github.io/weishu-covenant-guide/"


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    try:
        import segno
    except ImportError:
        raise SystemExit("缺少 segno：pip install segno")

    # 屏幕用：站点同色系
    qr = segno.make(url, error="h")
    qr.save(OUT, scale=14, border=3, dark="#0a1214", light="#4aebb5", kind="png")
    # 打印/简历用：纯黑白，任何扫描器都稳
    qr.save(OUT_PRINT, scale=14, border=3, dark="black", light="white", kind="png")

    # 用 OpenCV 回读校验（装了才校验，不强制依赖）
    note = "（未校验）"
    try:
        import cv2

        det = cv2.QRCodeDetector()
        for path in (OUT, OUT_PRINT):
            img = cv2.imread(path)
            data, _, _ = det.detectAndDecode(img)
            note = "校验：%s -> %s" % (os.path.basename(path), "OK" if data == url else "解码结果为 %r" % data)
            print(note)
    except ImportError:
        pass

    print("saved", OUT, os.path.getsize(OUT), "bytes")
    print("saved", OUT_PRINT, os.path.getsize(OUT_PRINT), "bytes")
    print("url:", url)


if __name__ == "__main__":
    main()
