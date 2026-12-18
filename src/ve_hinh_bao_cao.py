"""Vẽ các hình cho báo cáo (bao_cao/bao_cao.md) từ log đã có. Không train, không chấm lại gì.

Đọc:
  - data/runs_a/<lần chạy>/log.csv          (đường học của mạng phân loại, 3 seed)
  - ket_qua/ket_qua.csv                     (val_chinh, test_chinh từng lần chạy)
  - ket_qua/b0_results.csv, b0_results_s{1,2}.csv  (đường học của B0)
  - ket_qua/b0_ket_qua*.json                (AP từng lớp của B0 trên test)
  - data/runs_a/<lần chạy>/danh_gia_test/tung_lop.csv, data/vn_signs_crops/manifest.csv (recall, số cảnh từng lớp)
  - ket_qua/ood_nen_msp.csv                 (MSP vùng nền và biển thật, ghi bằng src.ood_nen --luu)
Ghi PNG vào bao_cao/hinh/. Hình chỉ là biểu đồ số liệu, không chứa ảnh của dataset.

Đường cong: đường liền là trung bình 3 seed, dải mờ là khoảng từ seed thấp nhất đến seed cao nhất.
Màu lấy theo thứ tự cố định của bảng màu đã kiểm cho người mù màu (skill dataviz, palette mặc định, 4 màu đầu).

Dùng (từ gốc repo): python -m src.ve_hinh_bao_cao            (hình của bao_cao.md, thư mục hinh/)
                    python -m src.ve_hinh_bao_cao --ten-moi  (hình của bao_cao_v2.md, thư mục hinh_v2/)
"""
import csv
import json
import os
import statistics as st

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RUNS = "data/runs_a"
OUT = "bao_cao/hinh"
TEN_MOI = False  # --ten-moi: gọi mạng bằng tên mô tả thay cho A0–A7, ghi vào bao_cao/hinh_v2 (báo cáo v2)
DOI_TEN = {
    # chú thích, nhãn trục, tiêu đề: khớp nguyên chuỗi
    "A0 LeNet": "LeNet", "A1 VGG": "VGG nhỏ", "A2 VGG + BN": "VGG + BN", "A2 +BN": "VGG + BN",
    "A3-a\n+tăng cường": "VGG-BN\n+ tăng cường", "A4-res-sâu\n(= A5)": "ResNet\n9 conv", "A7-seed": "Ensemble\n3 seed",
    "A7\nkiến trúc": "Ensemble\n3 kiến trúc", "A3-a": "VGG-BN + tăng cường", "A4-res-sâu": "ResNet 9 conv",
    "A7 kiến trúc": "Ensemble 3 kiến trúc",
    "A3-0 (= A2)": "VGG + BN", "A3-d dropout": "+ dropout", "A3-a tăng cường": "+ tăng cường", "A3-da cả hai": "+ cả hai",
    "plain-nông (5 conv)": "trơn 5 conv", "plain-sâu (9 conv)": "trơn 9 conv", "res-sâu (9 conv + tắt)": "ResNet 9 conv",
    "plain 9 conv": "trơn 9 conv", "plain 33 conv": "trơn 33 conv", "res 9 conv": "ResNet 9 conv",
    "res 33 conv": "ResNet 33 conv", "res\n33 conv": "ResNet\n33 conv",
    "Macro-F1 của các bậc đã chốt (trung bình ± độ lệch chuẩn 3 seed; A7-seed chỉ 1 số)":
        "Macro-F1 của các mạng đã chốt (trung bình ± độ lệch chuẩn 3 seed; ensemble 3 seed chỉ có 1 số)",
    "Thí nghiệm 5: cùng mạng A2, chỉ khác cách chia tập": "Cùng mạng VGG + BN, chỉ khác cách chia tập",
    "B0: YOLOv8s train từ đầu, 3 seed": "YOLOv8s train từ đầu, 3 seed",
    "A1, A2, A3-a cùng khoảng 2,4 triệu tham số (vẽ lệch nhẹ cho dễ đọc)":
        "VGG nhỏ, VGG + BN, VGG-BN + tăng cường cùng khoảng 2,4 triệu tham số (vẽ lệch nhẹ cho dễ đọc)",
    "A4-res-sâu: recall từng lớp trên test (41 lớp, trung bình 3 seed)":
        "ResNet 9 conv: recall từng lớp trên test (41 lớp, trung bình 3 seed)",
    "Recall của A4-res-sâu (phân loại ảnh cắt)": "Recall của ResNet 9 conv (phân loại ảnh cắt)",
    "AP50-95 của B0 (phát hiện trên ảnh gốc)": "AP50-95 của YOLOv8s (phát hiện trên ảnh gốc)",
    "Làm thêm trên A4-res-sâu: chỉ báo val": "Thử thêm trên ResNet 9 conv: chỉ báo val",
    "A4-res-sâu gán vùng nền vào một loại biển với độ tin cậy cao (gộp 3 seed)":
        "ResNet 9 conv gán vùng nền vào một loại biển với độ tin cậy cao (gộp 3 seed)",
    "A0, A1, A2: train loss về gần 0, val loss không giảm theo": "LeNet, VGG, VGG + BN: train loss về gần 0, val loss không giảm theo",
    "A3: dropout và tăng cường dữ liệu": "Dropout và tăng cường dữ liệu trên VGG + BN",
    "A4: mạng sâu hơn có train tệ hơn không?": "Mạng sâu hơn có train tệ hơn không?",
    "A5: lịch lr với Adam 1e-3": "Lịch lr với Adam 1e-3 trên ResNet 9 conv",
    "A4 làm thêm: mạng trơn 33 conv train kém hơn mạng trơn 9 conv": "Mạng trơn 33 conv train kém hơn mạng trơn 9 conv",
    "G: chia theo nhóm frame": "chia theo nhóm frame", "R: chia ngẫu nhiên từng ảnh": "chia ngẫu nhiên từng ảnh",
    "Hướng A (tự xây mạng)": "Phân loại (tự xây mạng)", "Hướng B (mốc so sánh)": "Phát hiện (mốc so sánh)",
    "Phân tích lỗi, H1–H4": "Phân tích lỗi",
    "CNN A0 → A7": "CNN tự xây", "B0: YOLOv8s từ đầu": "YOLOv8s từ đầu",
    "B0 khoanh biển → A4-res-sâu phân loại": "YOLO khoanh biển → ResNet phân loại",
}


def doi_ten(fig):
    """Đổi chữ trên hình theo DOI_TEN (khi --ten-moi). Nhãn trục đổi qua set_*ticklabels để không bị vẽ lại."""
    fig.canvas.draw()
    for t in fig.findobj(matplotlib.text.Text):
        if t.get_text() in DOI_TEN:
            t.set_text(DOI_TEN[t.get_text()])
    for ax in fig.axes:
        for truc in (ax.xaxis, ax.yaxis):
            nhan = [x.get_text() for x in truc.get_ticklabels()]
            if any(x in DOI_TEN for x in nhan):
                truc.set_ticks(truc.get_ticklocs(), [DOI_TEN.get(x, x) for x in nhan])
        leg = ax.get_legend()
        if leg:
            for t in leg.get_texts():
                t.set_text(DOI_TEN.get(t.get_text(), t.get_text()))


def ghi(fig, ten):
    if TEN_MOI:
        doi_ten(fig)
    fig.savefig(f"{OUT}/{ten}.png", dpi=150)
MAU = ["#2a78d6", "#eb6834", "#1baf7a", "#eda100"]
CHU, CHU_PHU, LUOI, TRUC = "#0b0b0b", "#52514e", "#e1e0d9", "#c3c2b7"

plt.rcParams.update({
    "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "savefig.facecolor": "#fcfcfb",
    "axes.edgecolor": TRUC, "axes.labelcolor": CHU_PHU, "xtick.color": CHU_PHU, "ytick.color": CHU_PHU,
    "text.color": CHU, "axes.grid": True, "grid.color": LUOI, "grid.linewidth": 0.6,
    "axes.spines.top": False, "axes.spines.right": False, "font.size": 10,
    "axes.titlesize": 11, "axes.titleweight": "bold", "legend.frameon": False, "lines.linewidth": 2,
})


def doc_log(pref):
    """Trả về dict cột → list 3 seed × 30 epoch."""
    out = {}
    for s in range(3):
        for r in csv.DictReader(open(f"{RUNS}/{pref}_s{s}/log.csv")):
            for k, v in r.items():
                out.setdefault(k, [[], [], []])[s].append(float(v))
    return out


def ve_duong(ax, x, ys, mau, nhan):
    tb = [st.mean(c) for c in zip(*ys)]
    ax.fill_between(x, [min(c) for c in zip(*ys)], [max(c) for c in zip(*ys)], color=mau, alpha=0.15, lw=0)
    ax.plot(x, tb, color=mau, label=nhan)


def hinh_duong(ten, cac_ban, o, tieu_de, logy=()):
    """cac_ban: [(tiền tố, nhãn)]; o: [(cột, tiêu đề ô, nhãn trục y)]."""
    fig, axes = plt.subplots(1, len(o), figsize=(4.6 * len(o), 3.6))
    for (pref, nhan), mau in zip(cac_ban, MAU):
        d = doc_log(pref)
        x = [int(e) for e in d["epoch"][0]]
        for ax, (cot, _, _) in zip(axes, o):
            ve_duong(ax, x, d[cot], mau, nhan)
    for i, (ax, (cot, td, nhan_y)) in enumerate(zip(axes, o)):
        ax.set_title(td, loc="left")
        ax.set_xlabel("Epoch")
        ax.set_ylabel(nhan_y)
        if cot in logy:
            ax.set_yscale("log")
    axes[0].legend(loc="best")
    fig.suptitle(tieu_de, x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    ghi(fig, ten)
    plt.close(fig)
    print("Đã ghi", f"{OUT}/{ten}.png")


def ket_qua():
    rows = list(csv.DictReader(open("ket_qua/ket_qua.csv", encoding="utf-8")))
    return rows


def hinh_test(rows):
    """Val (35 lớp) và test (41 lớp) macro-F1 của các bậc đã chốt, trung bình ± độ lệch chuẩn 3 seed."""
    bac = [("A0", "A0 LeNet"), ("A1", "A1 VGG"), ("A2", "A2 +BN"), ("A3-a", "A3-a\n+tăng cường"),
           ("A4-res-sau", "A4-res-sâu\n(= A5)"), ("A7-seed", "A7-seed"), ("A7-kientruc", "A7\nkiến trúc")]
    fig, ax = plt.subplots(figsize=(9.6, 4.2))
    for j, (nhan_tap, cot, mau) in enumerate([("Val (35 lớp)", "val_chinh", MAU[0]),
                                              ("Test (41 lớp)", "test_chinh", MAU[1])]):
        xs, tb, sd = [], [], []
        for i, (key, _) in enumerate(bac):
            v = [float(r[cot]) for r in rows if r["thi_nghiem"] == key and r[cot]]
            xs.append(i + (j - 0.5) * 0.3)
            tb.append(st.mean(v))
            sd.append(st.stdev(v) if len(v) > 1 else 0)
        ax.errorbar(xs, tb, yerr=sd, fmt="o", ms=8, color=mau, ecolor=mau, elinewidth=1.5, capsize=4,
                    label=nhan_tap, mec="#fcfcfb", mew=1.5)
        for x, y in zip(xs, tb):
            ax.annotate(f"{y:.3f}".replace(".", ","), (x, y), xytext=(7 if j else -7, 0), va="center",
                        textcoords="offset points", ha="left" if j else "right", fontsize=8, color=CHU_PHU)
    ax.set_xticks(range(len(bac)), [b[1] for b in bac], fontsize=9)
    ax.set_ylabel("Macro-F1")
    ax.set_ylim(0.35, 0.8)
    ax.legend(loc="upper left")
    ax.set_title("Macro-F1 của các bậc đã chốt (trung bình ± độ lệch chuẩn 3 seed; A7-seed chỉ 1 số)", loc="left")
    fig.tight_layout()
    ghi(fig, "h5_val_test")
    plt.close(fig)
    print("Đã ghi", f"{OUT}/h5_val_test.png")


def hinh_tn5():
    """Thí nghiệm 5, số lấy từ báo cáo mục 7.3, tính từ ket_qua.csv (macro-F1 trên lớp chung: val 35, test 41)."""
    so = {"G: chia theo nhóm frame": ([0.6044, 0.4667], [0.0141, 0.0408]),
          "R: chia ngẫu nhiên từng ảnh": ([0.9503, 0.9628], [0.0162, 0.0056])}
    fig, ax = plt.subplots(figsize=(6.2, 3.6))
    w = 0.36
    for j, ((nhan, (tb, sd)), mau) in enumerate(zip(so.items(), MAU)):
        xs = [i + (j - 0.5) * (w + 0.02) for i in range(2)]
        ax.bar(xs, tb, w, yerr=sd, color=mau, label=nhan, capsize=4, ecolor=CHU_PHU)
        for x, y in zip(xs, tb):
            ax.text(x, y + 0.03 + sd[xs.index(x)], f"{y:.3f}".replace(".", ","), ha="center", fontsize=9, color=CHU)
    ax.set_xticks([0, 1], ["Val (35 lớp chung)", "Test (41 lớp chung)"])
    ax.set_ylabel("Macro-F1")
    ax.set_ylim(0, 1.3)
    ax.set_yticks([0, 0.2, 0.4, 0.6, 0.8, 1.0])
    ax.legend(loc="upper left", ncol=2, fontsize=9)
    ax.set_title("Thí nghiệm 5: cùng mạng A2, chỉ khác cách chia tập", loc="left")
    fig.tight_layout()
    ghi(fig, "h6_tn5")
    plt.close(fig)
    print("Đã ghi", f"{OUT}/h6_tn5.png")


def hinh_b0():
    files = ["ket_qua/b0_results.csv", "ket_qua/b0_results_s1.csv", "ket_qua/b0_results_s2.csv"]
    fig, axes = plt.subplots(1, 2, figsize=(9.6, 3.6))
    for s, (f, mau) in enumerate(zip(files, MAU)):
        rows = [{k.strip(): float(v) for k, v in r.items()} for r in csv.DictReader(open(f))]
        e = [r["epoch"] for r in rows]
        axes[0].plot(e, [r["metrics/mAP50-95(B)"] for r in rows], color=mau, label=f"seed {s}", lw=1.6)
        b = max(rows, key=lambda r: r["metrics/mAP50-95(B)"])
        axes[0].plot([b["epoch"]], [b["metrics/mAP50-95(B)"]], "o", ms=8, color=mau, mec="#fcfcfb", mew=1.5)
        axes[1].plot(e, [r["val/cls_loss"] for r in rows], color=mau, lw=1.6, label=f"val, seed {s}")
        axes[1].plot(e, [r["train/cls_loss"] for r in rows], color=mau, lw=1.2, ls="--")
    axes[0].set_title("Val mAP50-95 (35 lớp); chấm tròn = best.pt", loc="left")
    axes[0].set_ylabel("mAP50-95")
    axes[1].set_title("cls loss: liền = val, nét đứt = train", loc="left")
    axes[1].set_ylabel("cls loss")
    axes[1].set_ylim(0, 3)
    for ax in axes:
        ax.set_xlabel("Epoch")
    axes[0].legend(loc="lower right")
    fig.suptitle("B0: YOLOv8s train từ đầu, 3 seed", x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    ghi(fig, "h8_b0")
    plt.close(fig)
    print("Đã ghi", f"{OUT}/h8_b0.png")


def luu(fig, ten):
    ghi(fig, ten)
    plt.close(fig)
    print("Đã ghi", f"{OUT}/{ten}.png")


def tb_sd(v):
    return st.mean(v), (st.stdev(v) if len(v) > 1 else 0.0)


def hinh_luong():
    """Sơ đồ luồng xử lý: dữ liệu → hai hướng → chấm test → demo. Chỉ là sơ đồ, không có số liệu đo."""
    from matplotlib.patches import FancyBboxPatch
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(-0.1, 4.6)  # chừa mép dưới, nếu không viền hộp hàng cuối bị cắt
    ax.axis("off")

    def hop(x, y, w, chu, mau, phu=""):
        ax.add_patch(FancyBboxPatch((x, y), w, 0.78, boxstyle="round,pad=0.02,rounding_size=0.08",
                                    fc=mau + "22", ec=mau, lw=1.4))
        ax.text(x + w / 2, y + 0.5, chu, ha="center", va="center", fontsize=9.5, fontweight="bold", color=CHU)
        if phu:
            ax.text(x + w / 2, y + 0.2, phu, ha="center", va="center", fontsize=7.8, color=CHU_PHU)
        return (x, y, w)

    def mui(a, b, nhan=""):
        (x0, y0, w0), (x1, y1, w1) = a, b
        if abs(y0 - y1) < 0.01:
            p, q = (x0 + w0, y0 + 0.39), (x1, y1 + 0.39)
        else:
            p, q = (x0 + w0 / 2, y0 + (0 if y1 < y0 else 0.78)), (x1 + w1 / 2, y1 + (0.78 if y1 < y0 else 0))
        ax.annotate("", q, p, arrowprops=dict(arrowstyle="-|>", color=CHU_PHU, lw=1.2, shrinkA=2, shrinkB=2))
        if nhan:
            ax.text((p[0] + q[0]) / 2 + 0.05, (p[1] + q[1]) / 2, nhan, fontsize=7.5, color=CHU_PHU, va="center")

    ax.text(0.45, 4.35, "Dữ liệu", fontsize=10, fontweight="bold", color=MAU[0])
    d1 = hop(0.45, 3.4, 1.9, "archive", MAU[0], "3216 ảnh, 52 lớp, YOLO")
    d2 = hop(2.75, 3.4, 2.2, "Làm sạch nhãn", MAU[0], "bỏ 25 ảnh rỗng, sửa box")
    d3 = hop(5.35, 3.4, 2.5, "Chia theo nhóm frame", MAU[0], "train/val/test 2138/474/579")
    mui(d1, d2)
    mui(d2, d3)

    ax.text(0.45, 2.55, "Hướng A (tự xây mạng)", fontsize=10, fontweight="bold", color=MAU[1])
    a1 = hop(0.45, 1.6, 1.9, "Cắt ảnh 64×64", MAU[1], "manifest.csv, 8329 ảnh cắt")
    a2 = hop(2.75, 1.6, 2.2, "CNN A0 → A7", MAU[1], "3 seed, chọn trên val (35 lớp)")
    a3 = hop(5.35, 1.6, 2.5, "Chấm test một lần", MAU[1], "macro-F1 trên 41 lớp")
    a4 = hop(8.25, 1.6, 2.7, "Phân tích lỗi, H1–H4", MAU[1], "confusion matrix, vùng nền")
    mui(a1, a2)
    mui(a2, a3)
    mui(a3, a4)

    ax.text(0.45, 0.95, "Hướng B (mốc so sánh)", fontsize=10, fontweight="bold", color=MAU[2])
    b1 = hop(0.45, 0.0, 1.9, "Dataset YOLO", MAU[2], "ảnh gốc, imgsz 960")
    b2 = hop(2.75, 0.0, 2.2, "B0: YOLOv8s từ đầu", MAU[2], "Kaggle T4, 100 epoch, 3 seed")
    b3 = hop(5.35, 0.0, 2.5, "Chấm test một lần", MAU[2], "mAP50-95 trên 41 lớp")
    mui(b1, b2)
    mui(b2, b3)

    dm = hop(8.25, 0.0, 2.7, "Demo Streamlit", MAU[3], "B0 khoanh biển → A4-res-sâu phân loại")
    mui(b3, dm)
    ax.annotate("", (9.6, 0.8), (6.6, 1.6), arrowprops=dict(arrowstyle="-|>", color=CHU_PHU, lw=1.2))
    # cả hai hướng dùng cùng một cách chia: đường gom từ "Chia theo nhóm frame" xuống lề trái
    ax.plot([6.45, 6.45, 0.18, 0.18], [3.4, 3.0, 3.0, 0.39], color=CHU_PHU, lw=1.2)
    for y in (1.99, 0.39):
        ax.annotate("", (0.45, y), (0.18, y), arrowprops=dict(arrowstyle="-|>", color=CHU_PHU, lw=1.2))
    ax.plot([0.18, 0.18], [1.99, 1.99])
    ax.text(0.26, 3.08, "cùng một cách chia cho cả hai hướng", fontsize=7.5, color=CHU_PHU)
    fig.suptitle("Luồng xử lý của đề tài", x=0.01, ha="left", fontsize=12, fontweight="bold")
    fig.tight_layout()
    luu(fig, "h10_luong_xu_ly")


def hinh_tham_so(rows):
    """Số tham số so với test macro-F1 (41 lớp): nhiều tham số không đồng nghĩa với tốt hơn."""
    bac = [("A0", "A0 LeNet"), ("A1", "A1 VGG"), ("A2", "A2 +BN"), ("A3-a", "A3-a"),
           ("A4-res-sau", "A4-res-sâu"), ("A7-kientruc", "A7 kiến trúc")]
    fig, ax = plt.subplots(figsize=(7.4, 4.0))
    for key, nhan in bac:
        r = [x for x in rows if x["thi_nghiem"] == key and x["test_chinh"]]
        tb, sd = tb_sd([float(x["test_chinh"]) for x in r])
        p = int(r[0]["so_tham_so"]) * {"A1": 0.84, "A3-a": 1.19}.get(key, 1.0)  # A1, A2, A3-a cùng số tham số: lệch nhẹ cho dễ đọc
        mau = MAU[1] if key.startswith("A4") else MAU[0]
        ax.errorbar([p], [tb], yerr=[sd], fmt="o", ms=9, color=mau, capsize=4, mec="#fcfcfb", mew=1.5)
        ax.annotate(f"{nhan}\n{tb:.3f}".replace(".", ","), (p, tb), xytext=(8, -4), textcoords="offset points",
                    fontsize=8.5, color=CHU_PHU)
    ax.set_xscale("log")
    ax.set_xlabel("Số tham số (thang log)")
    ax.set_ylabel("Test macro-F1 (41 lớp)")
    ax.set_xlim(2.5e5, 1.2e7)
    ax.set_ylim(0.36, 0.62)
    ax.set_title("Số tham số và test macro-F1 (trung bình ± độ lệch chuẩn 3 seed)", loc="left")
    ax.text(0.99, 0.03, "A1, A2, A3-a cùng khoảng 2,4 triệu tham số (vẽ lệch nhẹ cho dễ đọc)",
            transform=ax.transAxes, ha="right", fontsize=8, color=CHU_PHU)
    fig.tight_layout()
    luu(fig, "h11_tham_so_f1")


def recall_tung_lop(pref):
    """recall trung bình 3 seed và số ảnh test của từng lớp có ở test."""
    rc, n = {}, {}
    for s in range(3):
        for r in csv.DictReader(open(f"{RUNS}/{pref}_s{s}/danh_gia_test/tung_lop.csv")):
            rc.setdefault(int(r["class_id"]), []).append(float(r["recall"]))
            n[int(r["class_id"])] = int(r["so_anh"])
    return {c: st.mean(v) for c, v in rc.items()}, n


def so_canh_test():
    g = {}
    for r in csv.DictReader(open("data/vn_signs_crops/manifest.csv")):
        if r["split"] == "test":
            g.setdefault(int(r["class_id"]), set()).add(r["group"])
    return {c: len(v) for c, v in g.items()}


def hinh_recall_tung_lop():
    rc, n = recall_tung_lop("a4rs_adam_lr0.001_auga3")
    canh = so_canh_test()
    lop = sorted(rc, key=lambda c: rc[c])
    fig, ax = plt.subplots(figsize=(11, 3.9))
    mau = [MAU[1] if canh[c] == 1 else MAU[0] for c in lop]
    ax.bar(range(len(lop)), [rc[c] for c in lop], color=mau, width=0.75)
    ax.set_xticks(range(len(lop)), [str(c) for c in lop], fontsize=7.5)
    ax.set_xlabel("Lớp (xếp theo recall tăng dần)")
    ax.set_ylabel("Recall trên test")
    ax.set_ylim(0, 1.08)
    mot = sum(canh[c] == 1 for c in lop)
    tb1 = st.mean(rc[c] for c in lop if canh[c] == 1)
    tb2 = st.mean(rc[c] for c in lop if canh[c] > 1)
    from matplotlib.patches import Patch
    ax.legend([Patch(color=MAU[1]), Patch(color=MAU[0])],
              [f"lớp chỉ có 1 cảnh ở test ({mot} lớp, recall TB {tb1:.2f})".replace(".", ","),
               f"lớp có ≥ 2 cảnh ở test ({len(lop) - mot} lớp, recall TB {tb2:.2f})".replace(".", ",")],
              loc="upper left", fontsize=8.5)
    ax.set_title("A4-res-sâu: recall từng lớp trên test (41 lớp, trung bình 3 seed)", loc="left")
    fig.tight_layout()
    luu(fig, "h12_recall_tung_lop")
    return mot, tb1, tb2


def hinh_b0_vs_a4():
    import numpy as np
    rc, _ = recall_tung_lop("a4rs_adam_lr0.001_auga3")
    ap = {}
    for f in ["ket_qua/b0_ket_qua.json", "ket_qua/b0_ket_qua_s1.json", "ket_qua/b0_ket_qua_s2.json"]:
        for x in json.load(open(f, encoding="utf-8"))["test_tung_lop"]:
            ap.setdefault(x["class_id"], []).append(x["ap50_95"])
    lop = sorted(set(rc) & set(ap))
    x = np.array([rc[c] for c in lop])
    y = np.array([st.mean(ap[c]) for c in lop])
    r = float(np.corrcoef(x, y)[0, 1])
    fig, ax = plt.subplots(figsize=(6.4, 4.6))
    ax.scatter(x, y, s=34, color=MAU[0], ec="#fcfcfb", lw=0.8, zorder=3)
    for c, xi, yi in zip(lop, x, y):
        ax.annotate(str(c), (xi, yi), xytext=(3, 3), textcoords="offset points", fontsize=7, color=CHU_PHU)
    k, b = np.polyfit(x, y, 1)
    xx = np.linspace(0, 1, 10)
    ax.plot(xx, k * xx + b, color=MAU[1], lw=1.4, ls="--")
    ax.set_xlabel("Recall của A4-res-sâu (phân loại ảnh cắt)")
    ax.set_ylabel("AP50-95 của B0 (phát hiện trên ảnh gốc)")
    ax.set_xlim(-0.03, 1.05)
    ax.set_ylim(-0.03, 0.9)
    ax.set_title(f"Hai mạng khác nhau khó ở cùng lớp: Pearson r = {r:.2f}".replace(".", ","), loc="left")
    ax.text(0.98, 0.03, f"{len(lop)} lớp có ở test, mỗi điểm là một lớp,\ntrung bình 3 seed của mỗi mạng",
            transform=ax.transAxes, ha="right", fontsize=8, color=CHU_PHU)
    fig.tight_layout()
    luu(fig, "h13_b0_vs_a4")
    return r


def hinh_lam_them(rows):
    def g(key, cot="val_chinh"):
        return tb_sd([float(r[cot]) for r in rows if r["thi_nghiem"] == key and r[cot]])

    fig, axes = plt.subplots(1, 2, figsize=(11, 4.0), gridspec_kw={"width_ratios": [1.45, 1]})
    ban = [("A4-res-sau", "mặc định\n(ReLU)"), ("A5-init-he", "init He"), ("A5-init-xavier", "init Xavier"),
           ("A5-init-normal001", "init\nN(0; 0,01)"), ("A5-act-leaky", "LeakyReLU"), ("A5-act-swish", "Swish"),
           ("A4-res-rat-sau", "res\n33 conv")]
    ax = axes[0]
    for i, (k, nhan) in enumerate(ban):
        tb, sd = g(k)
        mau = MAU[0] if i == 0 else (MAU[2] if "init" in k else (MAU[3] if "act" in k else MAU[1]))
        ax.bar(i, tb, 0.62, yerr=sd, color=mau, capsize=4, ecolor=CHU_PHU)
        ax.text(i, tb + sd + 0.012, f"{tb:.3f}".replace(".", ","), ha="center", fontsize=8.5, color=CHU)
    ax.axhline(g("A4-res-sau")[0], color=MAU[0], lw=1, ls=":")
    ax.set_xticks(range(len(ban)), [b[1] for b in ban], fontsize=8.5)
    ax.set_ylim(0, 0.9)
    ax.set_ylabel("Val macro-F1 (35 lớp)")
    ax.set_title("Làm thêm trên A4-res-sâu: chỉ báo val", loc="left")

    ax = axes[1]
    chia = [("A4-res-sau", "Chia 0\n(đang dùng)"), ("Chia-1", "Chia 1"), ("Chia-2", "Chia 2")]
    w = 0.36
    for j, (cot, nhan, mau) in enumerate([("val_chinh", "Val", MAU[0]), ("test_chinh", "Test", MAU[1])]):
        for i, (k, _) in enumerate(chia):
            tb, sd = g(k, cot)
            x = i + (j - 0.5) * (w + 0.02)
            ax.bar(x, tb, w, yerr=sd, color=mau, capsize=3, ecolor=CHU_PHU, label=nhan if i == 0 else None)
            ax.text(x, tb + sd + 0.012, f"{tb:.3f}".replace(".", ","), ha="center", fontsize=8, color=CHU)
    ax.set_xticks(range(3), [c[1] for c in chia], fontsize=8.5)
    ax.set_ylim(0, 0.9)
    ax.set_ylabel("Macro-F1")
    ax.legend(loc="upper right", ncol=2, fontsize=8.5)
    ax.set_title("Đổi cách chia tập: test ổn định hơn val", loc="left")
    fig.tight_layout()
    luu(fig, "h14_lam_them")


def hinh_ood():
    import numpy as np
    d = {"nen": [], "bien_that": []}
    for r in csv.DictReader(open("ket_qua/ood_nen_msp.csv")):
        d[r["loai"]].append(float(r["msp"]))
    fig, ax = plt.subplots(figsize=(7.4, 3.8))
    bins = np.linspace(0, 1, 26)
    for (k, nhan), mau in zip([("bien_that", "biển thật (ảnh cắt test)"), ("nen", "vùng nền không có biển")],
                              [MAU[0], MAU[1]]):
        v = np.array(d[k])
        ax.hist(v, bins=bins, weights=np.ones_like(v) / len(v), color=mau, alpha=0.55,
                label=f"{nhan}: {(v > 0.9).mean():.0%} có MSP > 0,9".replace(".", ","))
    ax.axvline(0.9, color=CHU_PHU, lw=1, ls="--")
    ax.set_xlabel("Xác suất softmax lớn nhất (MSP)")
    ax.set_ylabel("Tỉ lệ")
    ax.legend(loc="upper left", fontsize=8.5)
    ax.set_title("A4-res-sâu gán vùng nền vào một loại biển với độ tin cậy cao (gộp 3 seed)", loc="left")
    fig.tight_layout()
    luu(fig, "h15_ood_msp")


def main():
    global TEN_MOI, OUT
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--ten-moi", action="store_true", help="tên mạng mô tả, ghi vào bao_cao/hinh_v2")
    if ap.parse_args().ten_moi:
        TEN_MOI, OUT = True, "bao_cao/hinh_v2"
    os.makedirs(OUT, exist_ok=True)
    o3 = [("train_loss", "Train loss (thang log)", "loss"), ("val_loss", "Val loss", "loss"),
          ("val_macro_f1", "Val macro-F1 (35 lớp)", "macro-F1")]
    hinh_duong("h1_a0_a1_a2", [("a0_adam_lr0.001", "A0 LeNet"), ("a1_adam_lr0.001", "A1 VGG"),
                               ("a2_adam_lr0.001", "A2 VGG + BN")], o3,
               "A0, A1, A2: train loss về gần 0, val loss không giảm theo", logy=("train_loss",))
    hinh_duong("h2_a3", [("a2_adam_lr0.001", "A3-0 (= A2)"), ("a3d_adam_lr0.001", "A3-d dropout"),
                         ("a2_adam_lr0.001_auga3", "A3-a tăng cường"), ("a3d_adam_lr0.001_auga3", "A3-da cả hai")],
               o3, "A3: dropout và tăng cường dữ liệu", logy=("train_loss",))
    hinh_duong("h3_a4", [("a4pn_adam_lr0.001_auga3", "plain-nông (5 conv)"),
                         ("a4ps_adam_lr0.001_auga3", "plain-sâu (9 conv)"),
                         ("a4rs_adam_lr0.001_auga3", "res-sâu (9 conv + tắt)")],
               o3, "A4: mạng sâu hơn có train tệ hơn không?", logy=("train_loss",))
    hinh_duong("h4_a5_lich_lr", [("a4rs_adam_lr0.001_auga3", "lr không đổi"),
                                 ("a4rs_adam_lr0.001_step_auga3", "step"),
                                 ("a4rs_adam_lr0.001_cosine_auga3", "cosine"),
                                 ("a4rs_adam_lr0.001_linear_auga3", "linear")],
               [("lr", "Learning rate (thang log)", "lr"), ("train_loss", "Train loss (thang log)", "loss"),
                ("val_macro_f1", "Val macro-F1 (35 lớp)", "macro-F1")],
               "A5: lịch lr với Adam 1e-3", logy=("lr", "train_loss"))
    hinh_duong("h9_a4_rat_sau", [("a4ps_adam_lr0.001_auga3", "plain 9 conv"),
                                 ("a4pr_adam_lr0.001_auga3", "plain 33 conv"),
                                 ("a4rs_adam_lr0.001_auga3", "res 9 conv"),
                                 ("a4rr_adam_lr0.001_auga3", "res 33 conv")],
               o3, "A4 làm thêm: mạng trơn 33 conv train kém hơn mạng trơn 9 conv", logy=("train_loss",))
    rows = ket_qua()
    hinh_test(rows)
    hinh_tn5()
    hinh_b0()
    hinh_luong()
    hinh_tham_so(rows)
    print("lớp 1 cảnh / recall TB 1 cảnh / ≥ 2 cảnh:", hinh_recall_tung_lop())
    print("Pearson B0 và A4:", round(hinh_b0_vs_a4(), 3))
    hinh_lam_them(rows)
    hinh_ood()


if __name__ == "__main__":
    main()
