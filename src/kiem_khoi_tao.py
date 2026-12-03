"""A5 làm thêm: đo tín hiệu và gradient ngay sau khi khởi tạo, trước khi train (giáo trình 4.3).

Với mỗi mạng và mỗi cách khởi tạo: đưa một batch 128 ảnh train (không tăng cường) qua mạng ở chế độ train,
rồi lan truyền ngược cross-entropy một lần. In ra:
  - độ lệch chuẩn đầu ra của từng conv (trước BN nếu có) và của logit;
  - chuẩn gradient của trọng số conv đầu tiên và của lớp FC cuối;
  - loss ban đầu (đoán đều 52 lớp thì loss = ln 52 ≈ 3,95).
Không cập nhật trọng số, không ghi gì vào ket_qua.csv.

So A1 (không có BN) với A4-res-sâu (BN ngay sau mỗi conv), để thấy BN làm cách khởi tạo bớt quan trọng thế nào.

Dùng: python -m src.kiem_khoi_tao [--models a1 a4rs]
"""
import argparse
import math

import torch
from torch import nn

from src.data.dataset import CropDataset, load_mean_std
from src.models import get_model
from src.models.khoi_tao import INITS, khoi_tao


def do(model, x, y):
    stds, names = [], []

    def hook(name):
        def f(m, i, o):
            stds.append(o.detach().float().std().item())
            names.append(name)
        return f

    hs = [m.register_forward_hook(hook(n)) for n, m in model.named_modules() if isinstance(m, (nn.Conv2d, nn.Linear))]
    model.train()
    logits = model(x)
    loss = nn.functional.cross_entropy(logits, y)
    model.zero_grad()
    loss.backward()
    for h in hs:
        h.remove()
    lin = [m for m in model.modules() if isinstance(m, (nn.Conv2d, nn.Linear))]
    return names, stds, lin[0].weight.grad.norm().item(), lin[-1].weight.grad.norm().item(), loss.item()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--models", nargs="+", default=["a1", "a4rs"])
    ap.add_argument("--manifest", default="data/vn_signs_crops/manifest.csv")
    ap.add_argument("--info", default="du_lieu/crops_info.json")
    args = ap.parse_args()
    mean, std = load_mean_std(args.info)
    ds = CropDataset(args.manifest, "train", 64, None, mean, std)
    g = torch.Generator().manual_seed(0)
    x, y = next(iter(torch.utils.data.DataLoader(ds, batch_size=128, shuffle=True, generator=g)))
    print(f"Loss nếu đoán đều 52 lớp: ln 52 = {math.log(52):.3f}")
    for name in args.models:
        print(f"\n== {name} ==")
        for ini in INITS:
            torch.manual_seed(0)
            model = khoi_tao(get_model(name), ini)
            names, stds, g_dau, g_cuoi, loss = do(model, x, y)
            conv = [s for n, s in zip(names, stds) if "head" not in n and not n.startswith("fc") and "classifier" not in n]
            print(f"{ini:<10} std đầu ra conv: đầu {stds[0]:.3g}, giữa {stds[len(stds) // 2]:.3g}, "
                  f"cuối {conv[-1]:.3g} | std logit {stds[-1]:.3g} | loss {loss:.3f} | "
                  f"‖grad‖ conv đầu {g_dau:.3g}, FC cuối {g_cuoi:.3g}")


if __name__ == "__main__":
    main()
