"""Giao diện demo: phát hiện và phân loại biển báo giao thông Việt Nam (Streamlit).

Hệ hai giai đoạn, ghép từ hai hướng của đề tài:
  1. YOLOv8s (tự train từ đầu, mã B0 trong code, data/b0/best.pt) tìm vị trí biển trên khung hình.
  2. Mỗi box được cắt bằng đúng hàm crop_box() lúc tạo dữ liệu (vuông, 1,2 × cạnh dài box), đưa về 64×64,
     chuẩn hoá bằng mean/std của train, rồi ResNet 9 conv (A4-res-sâu) phân loại 52 lớp.
Không có data/b0/best.pt thì chỉ chạy được giai đoạn 2: ảnh tải lên được coi là ảnh cắt của một biển.

Demo chỉ để minh hoạ. Hệ hai giai đoạn này CHƯA được chấm trên test (báo cáo mục 6.6, 8.2), nên không có
con số nào ở đây là kết quả của đề tài. Mọi con số của đề tài ở tab "Kết quả", đọc từ ket_qua/ket_qua.csv.

Chạy (từ gốc repo):  streamlit run demo/app.py
"""
import csv
import os
import statistics as st
import sys
import tempfile
import time

import numpy as np
import streamlit as st_ui
import torch
from PIL import Image, ImageDraw, ImageFont

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GOC)
os.chdir(GOC)

from src.data.make_crops import crop_box  # noqa: E402
from src.models import get_model  # noqa: E402
from src.utils import pick_device  # noqa: E402

B0_MAC_DINH = "data/b0/best.pt"
RUNS = "data/runs_a"
MANG = {
    "ResNet 9 conv, seed 0 (mạng chốt)": ["a4rs_adam_lr0.001_auga3_s0"],
    "Ensemble: trung bình 3 seed của ResNet 9 conv": [f"a4rs_adam_lr0.001_auga3_s{s}" for s in range(3)],
}
TEN_LOP = [line.strip() for line in open("du_lieu/classes.txt", encoding="utf-8")]
MA_LOP = [t.split(" ")[0] for t in TEN_LOP]
MAU_BOX = (235, 104, 52)


def font(co):
    for p in ("/System/Library/Fonts/Supplemental/Arial Unicode.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf",
              "/Library/Fonts/Arial Unicode.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"):
        if os.path.exists(p):
            return ImageFont.truetype(p, co)
    return ImageFont.load_default()


@st_ui.cache_resource
def thiet_bi():
    return pick_device("auto")


@st_ui.cache_resource
def nap_phan_loai(ten):
    models, chuan = [], []
    for r in MANG[ten]:
        ck = torch.load(os.path.join(RUNS, r, "best.pt"), map_location="cpu", weights_only=True)
        m = get_model(ck["config"]["model"], size=ck["config"]["size"])
        m.load_state_dict(ck["model"])
        models.append(m.to(thiet_bi()).eval())
        chuan.append((torch.tensor(ck["mean"]).view(1, 3, 1, 1), torch.tensor(ck["std"]).view(1, 3, 1, 1)))
    return models, chuan, ck["config"]["size"]


@st_ui.cache_resource
def nap_b0(duong_dan):
    from ultralytics import YOLO
    return YOLO(duong_dan)


@torch.no_grad()
def phan_loai(crops, ten_mang):
    """crops: list PIL.Image → xác suất N×52, trung bình softmax các mạng (A7-seed) hoặc một mạng."""
    if not crops:
        return np.zeros((0, len(TEN_LOP)))
    models, chuan, size = nap_phan_loai(ten_mang)
    x = np.stack([np.asarray(c.convert("RGB").resize((size, size), Image.BILINEAR)) for c in crops])
    x = torch.from_numpy(x).permute(0, 3, 1, 2).float() / 255
    p = sum(torch.softmax(m(((x - mu) / sd).to(thiet_bi())), 1).cpu() for m, (mu, sd) in zip(models, chuan))
    return (p / len(models)).numpy()


def phat_hien(img, b0, imgsz, conf):
    """img: PIL RGB. Trả về list (xywhn, xyxy, độ tin cậy của B0, lớp B0 đoán)."""
    dev = "mps" if torch.backends.mps.is_available() else ("cuda" if torch.cuda.is_available() else "cpu")
    r = b0.predict(img, imgsz=imgsz, conf=conf, device=dev, verbose=False)[0]
    b = r.boxes
    return list(zip(b.xywhn.tolist(), b.xyxy.tolist(), b.conf.tolist(), b.cls.int().tolist()))


def box_that(stem, img):
    """Box thật (nhãn đã sửa) của một ảnh test, cùng định dạng với phat_hien(); 'độ tin cậy' đặt là 1."""
    W, H = img.size
    out = []
    for line in open(f"data/vn_signs_yolo/labels/test/{stem}.txt"):
        if line.strip():
            c, xc, yc, w, h = line.split()
            xc, yc, w, h = map(float, (xc, yc, w, h))
            out.append(([xc, yc, w, h], [(xc - w / 2) * W, (yc - h / 2) * H, (xc + w / 2) * W, (yc + h / 2) * H],
                        1.0, int(c)))
    return out


def xu_ly_khung(img, boxes, ten_mang, cot_box="B0"):
    """Giai đoạn 2 trên các box đã có (của B0, hoặc box thật), vẽ box. Trả về (ảnh đã vẽ, các dòng kết quả)."""
    probs = phan_loai([crop_box(img, tuple(bx[0])) for bx in boxes], ten_mang)
    ve = img.copy()
    d = ImageDraw.Draw(ve)
    f = font(max(14, img.size[0] // 70))
    dong = []
    for (xywhn, (x0, y0, x1, y1), c_b0, l_b0), p in zip(boxes, probs):
        top = int(p.argmax())
        mau = MAU_BOX if cot_box == "B0" or top == l_b0 else (220, 40, 40)
        d.rectangle([x0, y0, x1, y1], outline=mau, width=max(2, img.size[0] // 400))
        nhan = f"{MA_LOP[top]} {p[top]:.2f}"
        tw, th = d.textbbox((0, 0), nhan, font=f)[2:]
        ty = y0 - th - 4 if y0 - th - 4 >= 0 else y1  # box sát mép trên: ghi nhãn ở dưới box
        d.rectangle([x0, ty, x0 + tw + 6, ty + th + 4], fill=mau)
        d.text((x0 + 3, ty + 1), nhan, fill="white", font=f)
        hang = {"ResNet: lớp": TEN_LOP[top], "ResNet: xác suất": round(float(p[top]), 3)}
        if cot_box == "B0":
            hang.update({"YOLO: lớp": TEN_LOP[l_b0], "YOLO: độ tin cậy": round(c_b0, 3)})
        else:
            hang.update({"Nhãn thật": TEN_LOP[l_b0], "Đúng": "✓" if top == l_b0 else "✗"})
        hang["Cạnh box (px)"] = round(max(x1 - x0, y1 - y0))
        dong.append(hang)
    return ve, dong


def bang_top5(p):
    idx = np.argsort(-p)[:5]
    return [{"Hạng": i + 1, "Lớp": TEN_LOP[c], "Xác suất": round(float(p[c]), 4)} for i, c in enumerate(idx)]


def nhan_that(stem):
    """Nhãn thật của một ảnh test (để so khi dùng ảnh mẫu)."""
    path = f"data/vn_signs_yolo/labels/test/{stem}.txt"
    return [TEN_LOP[int(line.split()[0])] for line in open(path) if line.strip()] if os.path.exists(path) else []


# ------------------------------------------------------------------ giao diện
st_ui.set_page_config(page_title="Nhận diện biển báo VN", layout="wide")
st_ui.title("Nhận diện biển báo giao thông Việt Nam")
st_ui.caption("Bài tập lớn Học sâu (IT4653), HUST. Mọi mạng tự xây hoặc tự train từ đầu, không dùng trọng số đã học trước.")

with st_ui.sidebar:
    st_ui.header("Cấu hình")
    ten_mang = st_ui.selectbox("Mạng phân loại (giai đoạn 2)", list(MANG))
    duong_b0 = st_ui.text_input("Trọng số YOLOv8s (giai đoạn 1)", B0_MAC_DINH)
    co_b0 = os.path.exists(duong_b0)
    imgsz = st_ui.select_slider("Cỡ ảnh đưa vào YOLOv8s", [640, 960], value=960,
                                help="YOLOv8s train ở 960. 640 nhanh hơn nhưng dễ sót biển nhỏ.")
    conf = st_ui.slider("Ngưỡng độ tin cậy của YOLOv8s", 0.05, 0.9, 0.25, 0.05)
    if co_b0:
        st_ui.success("Đã có YOLOv8s: chạy đủ hai giai đoạn.")
    else:
        st_ui.warning(f"Chưa có `{duong_b0}`: chỉ chạy được giai đoạn 2, trên box thật của ảnh test hoặc trên ảnh cắt tải lên.")
    st_ui.info("Demo chỉ minh hoạ. Trên test, YOLOv8s có recall 0,40 (sót khoảng 60% biển), và mạng phân loại vẫn gán "
               "vùng không phải biển vào một loại biển (báo cáo mục 6.2, 6.5).")

tab_anh, tab_video, tab_cam, tab_kq = st_ui.tabs(["Ảnh", "Video", "Camera realtime", "Kết quả"])

with tab_anh:
    nguon = st_ui.radio("Nguồn ảnh", ["Tải ảnh lên", "Ảnh mẫu từ tập test"], horizontal=True)
    img, stem = None, None
    if nguon == "Tải ảnh lên":
        f = st_ui.file_uploader("Ảnh camera hành trình (hoặc ảnh cắt một biển)", type=["jpg", "jpeg", "png"])
        if f:
            img = Image.open(f).convert("RGB")
    else:
        thu_muc = "data/vn_signs_yolo/images/test"
        anh = sorted(os.listdir(thu_muc)) if os.path.isdir(thu_muc) else []
        if anh:
            chon = st_ui.selectbox(f"Chọn ảnh ({len(anh)} ảnh test)", anh)
            img, stem = Image.open(os.path.join(thu_muc, chon)).convert("RGB"), chon.rsplit(".", 1)[0]
        else:
            st_ui.warning("Không thấy data/vn_signs_yolo/images/test trên máy này.")
    if img is not None:
        cach = ["YOLO tìm biển, ResNet phân loại (đủ hai giai đoạn)"] if co_b0 else []
        if stem:
            cach.append("Box thật, ResNet phân loại (đúng cách mạng phân loại được chấm)")
        cach.append("Coi cả ảnh là ảnh cắt một biển")
        chon_cach = st_ui.radio("Cách chạy", cach, index=0 if (stem or co_b0) and max(img.size) >= 200 else len(cach) - 1)
        t0 = time.perf_counter()
        if chon_cach.startswith("Coi cả ảnh"):
            p = phan_loai([img], ten_mang)[0]
            c1, c2 = st_ui.columns([1, 2])
            c1.image(img, caption="Ảnh đưa vào (đổi về 64×64)", width=220)
            c2.dataframe(bang_top5(p), hide_index=True, width="stretch")
        else:
            if chon_cach.startswith("YOLO"):
                ve, dong = xu_ly_khung(img, phat_hien(img, nap_b0(duong_b0), imgsz, conf), ten_mang)
            else:
                ve, dong = xu_ly_khung(img, box_that(stem, img), ten_mang, cot_box="that")
            st_ui.image(ve, caption=f"{len(dong)} biển, {1000 * (time.perf_counter() - t0):.0f} ms", width="stretch")
            if dong:
                st_ui.dataframe(dong, hide_index=True, width="stretch")
        if stem:
            st_ui.caption("Nhãn thật của ảnh này: " + ("; ".join(nhan_that(stem)) or "không có"))

with tab_video:
    if not co_b0:
        st_ui.warning("Cần trọng số YOLOv8s để phát hiện biển trên video.")
    else:
        f = st_ui.file_uploader("Video camera hành trình", type=["mp4", "mov", "avi"])
        buoc = st_ui.slider("Xử lý 1 trên mỗi N khung", 1, 10, 3)
        if f and st_ui.button("Chạy video"):
            import cv2
            with tempfile.NamedTemporaryFile(suffix=os.path.splitext(f.name)[1], delete=False) as tmp:
                tmp.write(f.read())
            cap, o, dem = cv2.VideoCapture(tmp.name), st_ui.empty(), 0
            while cap.isOpened():
                ok, fr = cap.read()
                if not ok:
                    break
                dem += 1
                if dem % buoc:
                    continue
                t0 = time.perf_counter()
                khung = Image.fromarray(fr[:, :, ::-1])
                ve, dong = xu_ly_khung(khung, phat_hien(khung, nap_b0(duong_b0), imgsz, conf), ten_mang)
                o.image(ve, caption=f"khung {dem}: {len(dong)} biển, {1 / (time.perf_counter() - t0):.1f} khung/giây",
                        width="stretch")
            cap.release()
            os.unlink(tmp.name)

with tab_cam:
    if not co_b0:
        st_ui.warning("Cần trọng số YOLOv8s để phát hiện biển trên camera.")
    else:
        st_ui.write("Lần đầu, macOS hỏi quyền dùng camera cho Terminal hoặc ứng dụng đang chạy Streamlit.")
        so_cam = st_ui.number_input("Số thứ tự camera", 0, 5, 0)
        if st_ui.toggle("Bật camera"):
            import cv2
            cap, o = cv2.VideoCapture(int(so_cam)), st_ui.empty()
            if not cap.isOpened():
                st_ui.error("Không mở được camera.")
            # Gạt tắt thì Streamlit ngắt ngang vòng lặp, nên phải nhả camera trong finally.
            try:
                while cap.isOpened():
                    ok, fr = cap.read()
                    if not ok:
                        break
                    t0 = time.perf_counter()
                    khung = Image.fromarray(fr[:, :, ::-1])
                    ve, dong = xu_ly_khung(khung, phat_hien(khung, nap_b0(duong_b0), imgsz, conf), ten_mang)
                    o.image(ve, caption=f"{len(dong)} biển, {1 / (time.perf_counter() - t0):.1f} khung/giây",
                            width="stretch")
            finally:
                cap.release()

with tab_kq:
    st_ui.subheader("Kết quả của đề tài (đọc từ ket_qua/ket_qua.csv)")
    rows = list(csv.DictReader(open("ket_qua/ket_qua.csv", encoding="utf-8")))

    def tk(key, cot):
        v = [float(r[cot]) for r in rows if r["thi_nghiem"] == key and r[cot]]
        if not v:
            return ""
        return f"{st.mean(v):.3f} ± {st.stdev(v):.3f}" if len(v) > 1 else f"{v[0]:.3f}"

    bac = [("A0", "LeNet"), ("A1", "VGG nhỏ"), ("A2", "VGG + BN"), ("A3-a", "VGG-BN + tăng cường"),
           ("A4-res-sau", "ResNet 9 conv (mạng chốt)"), ("A7-seed", "Ensemble 3 seed"), ("A7-kientruc", "Ensemble 3 kiến trúc")]
    st_ui.dataframe([{"Mạng": n, "Tham số": f"{int(next(r['so_tham_so'] for r in rows if r['thi_nghiem'] == k)):,}".replace(",", "."),
                      "Val macro-F1 (35 lớp)": tk(k, "val_chinh"), "Test macro-F1 (41 lớp)": tk(k, "test_chinh")}
                     for k, n in bac], hide_index=True, width="stretch")
    b0 = [float(r["test_chinh"]) for r in rows if r["ban"] in ("b0_s0", "b0_s1", "b0_s2")]  # bỏ dòng chạy lại seed 0
    st_ui.caption(f"Trung bình ± độ lệch chuẩn 3 seed. YOLOv8s train từ đầu: test mAP50-95 "
                  f"{st.mean(b0):.3f} ± {st.stdev(b0):.3f} trên 41 lớp (báo cáo mục 6.2).")
    hinh = [("h6_tn5.png", "Chia ngẫu nhiên từng ảnh thổi phồng test macro-F1 từ 0,467 lên 0,963 (cùng mạng VGG + BN)"),
            ("h5_val_test.png", "Macro-F1 của các mạng trên val và test"),
            ("h11_tham_so_f1.png", "Nhiều tham số hơn không đồng nghĩa với tốt hơn"),
            ("h9_a4_rat_sau.png", "Mạng trơn 33 conv bị suy biến; kết nối tắt bỏ được suy biến"),
            ("h12_recall_tung_lop.png", "Lớp chỉ có 1 cảnh ở test: recall TB 0,42; từ 2 cảnh: 0,82"),
            ("h13_b0_vs_a4.png", "YOLOv8s và ResNet 9 conv khó ở cùng lớp (r = 0,80)"),
            ("h7_cm_test.png", "Confusion matrix trên test"),
            ("h15_ood_msp.png", "Vùng nền vẫn bị gán một loại biển với xác suất cao"),
            ("h14_lam_them.png", "Phần làm thêm: khởi tạo, hàm kích hoạt, mạng rất sâu, cách chia"),
            ("h8_b0.png", "YOLOv8s: đường học 3 seed")]
    for i in range(0, len(hinh), 2):
        cot = st_ui.columns(2)
        for c, (fn, cap) in zip(cot, hinh[i:i + 2]):
            if os.path.exists(f"bao_cao/hinh_v2/{fn}"):
                c.image(f"bao_cao/hinh_v2/{fn}", caption=cap, width="stretch")
