# -*- coding: utf-8 -*-
"""生成指向线上站点的二维码（放进简历/作品集 PDF 时很有用）。

依赖：pip install segno
运行：
  python tools/make_qr.py                        # 生成默认线上地址的二维码
  python tools/make_qr.py <网址> <文件名前缀>     # 自定义地址与输出名
产物：<前缀>.png（屏幕用，站点配色） / <前缀>-print.png（纯黑白，打印用）
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, ".."))
DEFAULT_URL = "https://cresant-kua.github.io/weishu-covenant-guide/"


def main():
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    prefix = sys.argv[2] if len(sys.argv) > 2 else "qrcode"
    out = os.path.join(ROOT, prefix + ".png")
    out_print = os.path.join(ROOT, prefix + "-print.png")

    try:
        import segno
    except ImportError:
        raise SystemExit("缺少 segno：pip install segno")

    qr = segno.make(url, error="h")
    qr.save(out, scale=14, border=3, dark="#1d2b28", light="#f4f1e8", kind="png")
    qr.save(out_print, scale=14, border=3, dark="black", light="white", kind="png")

    try:
        import cv2

        det = cv2.QRCodeDetector()
        for path in (out, out_print):
            data, _, _ = det.detectAndDecode(cv2.imread(path))
            print("校验：%s -> %s" % (os.path.basename(path), "OK" if data == url else "解码结果为 %r" % data))
    except ImportError:
        pass

    print("saved", out, os.path.getsize(out), "bytes")
    print("saved", out_print, os.path.getsize(out_print), "bytes")
    print("url:", url)


if __name__ == "__main__":
    main()

