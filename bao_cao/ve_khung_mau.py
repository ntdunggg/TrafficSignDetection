"""Vẽ hình hai khung hình camera hành trình có khoanh biển theo nhãn, cho mục 3.1 của báo cáo.

Hai khung ở tập test, chọn bằng mắt: nhiều biển, không thấy rõ mặt người hay biển số xe.
Số cạnh mỗi box là id lớp ở bảng danh sách biển (mục 3.2).

Dùng (từ gốc repo): python bao_cao/ve_khung_mau.py   → bao_cao/hinh_v2/h17_khung_mau.png
"""
import os

from PIL import Image, ImageDraw, ImageFont

GOC = os.path.dirname(os.path.abspath(__file__))
YOLO = os.path.join(os.path.dirname(GOC), "data", "vn_signs_yolo")
KHUNG = ("0591", "1184")
CAM, KHE = (235, 104, 52), 16
FONT = ImageFont.truetype(os.path.join(__import__("matplotlib").get_data_path(), "fonts", "ttf", "DejaVuSans-Bold.ttf"), 17)


def khung(stem):
    anh = Image.open(os.path.join(YOLO, "images", "test", stem + ".jpg")).convert("RGB")
    W, H = anh.size
    d = ImageDraw.Draw(anh)
    for dong in open(os.path.join(YOLO, "labels", "test", stem + ".txt")):
        if not dong.strip():
            continue
        c, xc, yc, w, h = dong.split()
        xc, yc, w, h = float(xc) * W, float(yc) * H, float(w) * W, float(h) * H
        x0, y0, x1, y1 = xc - w / 2, yc - h / 2, xc + w / 2, yc + h / 2
        d.rectangle([x0, y0, x1, y1], outline=CAM, width=3)
        tw, th = d.textbbox((0, 0), c, font=FONT)[2:]
        ty = y1 if y1 + th + 4 < H else y0 - th - 4
        d.rectangle([x0, ty, x0 + tw + 8, ty + th + 4], fill=CAM)
        d.text((x0 + 4, ty + 1), c, fill="white", font=FONT)
    return anh


if __name__ == "__main__":
    o = [khung(s) for s in KHUNG]
    w, h = o[0].size
    ra = Image.new("RGB", (2 * w + KHE, h), "white")
    for i, a in enumerate(o):
        ra.paste(a, (i * (w + KHE), 0))
    duong = os.path.join(GOC, "hinh_v2", "h17_khung_mau.png")
    ra.save(duong)
    print("Đã ghi", duong)
