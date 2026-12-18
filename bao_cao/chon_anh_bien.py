"""Chọn cho mỗi lớp một ảnh biển nhìn rõ để minh hoạ cột "Ảnh" trong danh sách biển của báo cáo.

Cách chọn: lấy 10 box có cạnh ngắn lớn nhất của lớp (ở cả train, val, test), rồi chọn box nét nhất
(phương sai của Laplacian trên ảnh xám đã đưa về 96×96). Ảnh được cắt từ khung hình gốc, vuông, cạnh bằng
1,15 lần cạnh dài box, rồi đưa về 160×160. Chỉ dùng để minh hoạ; không ảnh hưởng tới train hay đánh giá.

Có thể chỉ định tay một box cho lớp nào chọn tự động chưa đẹp: CHON_TAY = {class_id: "split/stem_line"}.

Dùng (từ gốc repo): python bao_cao/chon_anh_bien.py   → bao_cao/hinh_v2/bien/<id>.png, trang xem nhanh ở data/vn_signs_crops/_xem/bien_mau.png
"""
import csv
import os

import cv2
import numpy as np

GOC = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(GOC)
YOLO = os.path.join(REPO, "data", "vn_signs_yolo")
MANIFEST = os.path.join(REPO, "data", "vn_signs_crops", "manifest.csv")
RA = os.path.join(GOC, "hinh_v2", "bien")
CO = 160
# chọn tay sau khi xem 12 box lớn nhất của lớp: bản tự chọn bị nhạt màu (0), là biển "ZONE" (10),
# bị cắt lệch (43) hoặc mờ hơn bản bên cạnh (24, 28, 47, 51)
CHON_TAY = {0: "train/0909_0", 10: "train/2541_0", 24: "train/0808_6", 28: "train/2910_5",
            43: "test/0591_0", 47: "train/3186_0", 51: "train/0534_3"}


def cat(split, stem, line):
    anh = cv2.imread(os.path.join(YOLO, "images", split, stem + ".jpg"))
    H, W = anh.shape[:2]
    dong = open(os.path.join(YOLO, "labels", split, stem + ".txt")).read().split("\n")[int(line)].split()
    _, xc, yc, w, h = map(float, dong)
    xc, yc, w, h = xc * W, yc * H, w * W, h * H
    c = 1.15 * max(w, h) / 2
    x0, y0, x1, y1 = int(round(xc - c)), int(round(yc - c)), int(round(xc + c)), int(round(yc + c))
    # đệm bằng màu viền khi box sát mép ảnh
    pad = max(0, -x0, -y0, x1 - W, y1 - H)
    if pad:
        anh = cv2.copyMakeBorder(anh, pad, pad, pad, pad, cv2.BORDER_REPLICATE)
        x0, y0, x1, y1 = x0 + pad, y0 + pad, x1 + pad, y1 + pad
    return anh[y0:y1, x0:x1]


def do_net(o):
    xam = cv2.cvtColor(cv2.resize(o, (96, 96), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
    return cv2.Laplacian(xam, cv2.CV_64F).var()


def main():
    os.makedirs(RA, exist_ok=True)
    theo_lop = {}
    for r in csv.DictReader(open(MANIFEST)):
        theo_lop.setdefault(int(r["class_id"]), []).append(r)
    o_xem = []
    for k in range(52):
        ds = sorted(theo_lop[k], key=lambda r: -min(int(r["box_w_px"]), int(r["box_h_px"])))[:10]
        if k in CHON_TAY:
            ds = [r for r in theo_lop[k] if f'{r["split"]}/{r["stem"]}_{r["line"]}' == CHON_TAY[k]]
        tot = max(ds, key=lambda r: do_net(cat(r["split"], r["stem"], r["line"])))
        o = cv2.resize(cat(tot["split"], tot["stem"], tot["line"]), (CO, CO), interpolation=cv2.INTER_AREA)
        cv2.imwrite(os.path.join(RA, f"{k:02d}.png"), o)
        print(k, f'{tot["split"]}/{tot["stem"]}_{tot["line"]}', tot["box_w_px"], tot["box_h_px"])
        o = cv2.copyMakeBorder(o, 22, 4, 4, 4, cv2.BORDER_CONSTANT, value=(255, 255, 255))
        cv2.putText(o, str(k), (6, 17), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 0), 2)
        o_xem.append(o)
    # trang xem nhanh 13 × 4 để kiểm bằng mắt (không dùng trong báo cáo)
    hang = [np.hstack(o_xem[i:i + 13]) for i in range(0, 52, 13)]
    cv2.imwrite(os.path.join(REPO, "data", "vn_signs_crops", "_xem", "bien_mau.png"), np.vstack(hang))


if __name__ == "__main__":
    main()
