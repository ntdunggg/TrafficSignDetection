"""Vẽ sơ đồ ResNet 9 conv cho báo cáo (mục 5.6): toàn mạng, và một tầng của mạng trơn so với khối dư.

Số kênh, kích thước và số tham số lấy từ src/models/a4_resnet.py, đã kiểm bằng PyTorch.

Dùng (từ gốc repo): python bao_cao/ve_so_do_mang.py   → bao_cao/hinh_v2/h16_resnet9.png
"""
import os

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

RA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hinh_v2", "h16_resnet9.png")
NEN, CHU, CHU_PHU = "#fcfcfb", "#1f2937", "#5b6472"
XANH, CAM, LUC, XAM = "#2a78d6", "#eb6834", "#1baf7a", "#e8ecf2"


def hop(ax, x, y, w, h, chu, mau=XAM, vien="#9aa5b4", co=9, dam=False, mau_chu=CHU):
    ax.add_patch(FancyBboxPatch((x - w / 2, y - h / 2), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=mau, ec=vien, lw=1))
    ax.text(x, y, chu, ha="center", va="center", fontsize=co, color=mau_chu, fontweight="bold" if dam else None)


def mui_ten(ax, a, b, mau=CHU_PHU, cong=0.0, lw=1.2):
    ax.add_patch(FancyArrowPatch(a, b, arrowstyle="-|>", mutation_scale=10, color=mau, lw=lw,
                                 connectionstyle=f"arc3,rad={cong}", shrinkA=2, shrinkB=2))


plt.rcParams.update({"font.family": "DejaVu Sans", "savefig.facecolor": NEN})
fig = plt.figure(figsize=(8.6, 7.2))

# ---------------------------------------------------------------- (a) toàn mạng
ax = fig.add_axes([0, 0.62, 1, 0.38])
ax.set_xlim(0, 11)
ax.set_ylim(0, 2.6)
ax.axis("off")
ax.text(0.15, 2.5, "(a) Toàn mạng ResNet 9 conv: 1.239.764 tham số", fontsize=11.5, fontweight="bold", color=CHU,
        va="top")
khoi = [("Ảnh vào", "3×64×64", "", "#ffffff"),
        ("Conv đầu\n3→32", "32×64×64", "928", XAM),
        ("Tầng 1\n32 kênh", "32×64×64", "18.560", "#dbe8f8"),
        ("Tầng 2\n64, s2", "64×32×32", "57.728", "#dbe8f8"),
        ("Tầng 3\n128, s2", "128×16×16", "230.144", "#dbe8f8"),
        ("Tầng 4\n256, s2", "256×8×8", "919.040", "#dbe8f8"),
        ("GAP", "256", "0", XAM),
        ("FC\n256→52", "52", "13.364", XAM)]
xs = [0.75 + i * 1.36 for i in range(len(khoi))]
for x, (ten, ra, ts, mau) in zip(xs, khoi):
    hop(ax, x, 1.45, 1.2, 0.8, ten, mau=mau, co=9.5, dam=True)
    ax.text(x, 0.85, ra, ha="center", fontsize=9, color=XANH)
    if ts:
        ax.text(x, 0.55, ts, ha="center", fontsize=9, color=CHU_PHU)
for a, b in zip(xs, xs[1:]):
    mui_ten(ax, (a + 0.6, 1.45), (b - 0.6, 1.45))
ax.text(0.15, 0.3, "Mỗi tầng là một khối dư. Dòng xanh: kích thước đầu ra (kênh × cao × rộng); dòng xám: số tham số.\n"
        "s2: conv đầu của tầng có stride 2, cạnh giảm một nửa, số kênh gấp đôi.",
        fontsize=9, color=CHU_PHU, va="top")

# ---------------------------------------------------------------- (b), (c) một tầng
for k, (tieu_de, du) in enumerate([("(b) Tầng 2, mạng trơn 9 conv\n55.552 tham số", False),
                                   ("(c) Tầng 2, ResNet 9 conv (khối dư)\n57.728 tham số", True)]):
    ax = fig.add_axes([0.02 + 0.5 * k, 0.0, 0.47, 0.6])
    ax.set_xlim(0, 5)
    ax.set_ylim(0, 6.6)
    ax.axis("off")
    ax.text(0.05, 6.35, tieu_de, fontsize=11, fontweight="bold", color=CHU, va="top")
    cx = 2.0
    ys = [5.2, 4.2, 3.3, 2.4, 1.5, 0.55]
    hop(ax, cx, ys[0], 2.2, 0.5, "x: 32×64×64", mau="#ffffff")
    hop(ax, cx, ys[1], 2.6, 0.55, "Conv 3×3, 32→64, stride 2\n18.432 + BN 128", mau="#dbe8f8", co=9)
    hop(ax, cx, ys[2], 1.4, 0.42, "ReLU", co=9)
    hop(ax, cx, ys[3], 2.6, 0.55, "Conv 3×3, 64→64, stride 1\n36.864 + BN 128", mau="#dbe8f8", co=9)
    for a, b in zip(ys[:3], ys[1:4]):
        mui_ten(ax, (cx, a - 0.28), (cx, b + 0.3))
    if du:
        hop(ax, cx, ys[4], 0.5, 0.5, "+", mau="#fde3d6", vien=CAM, co=14, dam=True, mau_chu=CAM)
        mui_ten(ax, (cx, ys[3] - 0.3), (cx, ys[4] + 0.26))
        hop(ax, 4.15, 3.3, 1.55, 0.8, "Nhánh tắt\nconv 1×1, 32→64\nstride 2\n2.048 + BN 128", mau="#fde3d6",
            vien=CAM, co=8.5)
        mui_ten(ax, (cx + 1.12, ys[0]), (4.15, 3.72), mau=CAM, cong=-0.25, lw=1.5)
        mui_ten(ax, (4.15, 2.88), (cx + 0.27, ys[4]), mau=CAM, cong=-0.25, lw=1.5)
        hop(ax, cx, ys[5], 2.6, 0.5, "ReLU → 64×32×32", mau="#ffffff", co=9)
        mui_ten(ax, (cx, ys[4] - 0.26), (cx, ys[5] + 0.26))
        ax.text(0.05, -0.15, "y = ReLU(F(x) + tắt(x)).\nTầng không cần đổi gì thì F chỉ cần về gần 0.\n"
                "Tầng 1 không đổi kênh và cạnh:\nnhánh tắt là chính x, 0 tham số.",
                fontsize=9, color=CHU_PHU, va="top")
    else:
        hop(ax, cx, ys[4], 1.4, 0.42, "ReLU", co=9)
        mui_ten(ax, (cx, ys[3] - 0.3), (cx, ys[4] + 0.22))
        hop(ax, cx, ys[5], 2.6, 0.5, "64×32×32", mau="#ffffff", co=9)
        mui_ten(ax, (cx, ys[4] - 0.22), (cx, ys[5] + 0.26))
        ax.text(0.05, -0.15, "Tín hiệu chỉ có một đường:\nmuốn giữ nguyên x, hai conv phải\n"
                "tự học ánh xạ đồng nhất.", fontsize=9, color=CHU_PHU, va="top")

fig.savefig(RA, dpi=150, bbox_inches="tight", pad_inches=0.15)
print("Đã ghi", RA)
