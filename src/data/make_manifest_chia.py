"""Dựng cách chia tập khác (seed chia khác 0) để đo điểm dao động bao nhiêu theo cách chia (làm thêm 2026-11-30).

Khi đổi seed chia (đo với 5 seed), chỉ 59–74% ảnh giữ nguyên tập khi đổi seed chia, nên điểm test phụ thuộc vào một cách chia
cụ thể. Mục đó đề xuất "train cấu hình chính trên 2–3 split với seed khác nhau". Script này dựng các split đó.

Cách làm: đúng thuật toán gán nhóm của du_lieu/scripts/make_split.py (hàm assign: simulated annealing,
20 lần khởi tạo × 8000 bước, cùng hàm phạt), chỉ khác hai chỗ:
  - nhóm frame lấy từ cột group của manifest.csv (cut 0,5, merge 0,95, giống split đang dùng);
  - nhãn lấy từ cột class_id của manifest.csv, tức nhãn ĐÃ SỬA (md5 80a393b9...). make_split.py chạy trên nhãn
    archive trước khi sửa, nên seed 0 ở đây có thể lệch vài nhóm so với split đang dùng. Script in ra mức lệch đó.
Không cắt lại ảnh, không sửa du_lieu/splits hay manifest.csv: chỉ ghi manifest mới (cột split khác).

Ghi ra:
  data/vn_signs_crops/manifest_chia<seed>.csv   (git ignore)
  du_lieu/crops_info_chia<seed>.json             mean/std trên train của cách chia đó (có trong git)

Dùng: python -m src.data.make_manifest_chia --seed 1
Train: python -m src.train ... --manifest data/vn_signs_crops/manifest_chia1.csv --info du_lieu/crops_info_chia1.json
"""
import argparse
import csv
import json
import math
import os
import random
import sys

import numpy as np

from src.data.make_crops import train_mean_std

NC, RATIOS, TAG = 52, np.array([0.70, 0.15, 0.15]), ("train", "val", "test")


def assign(stems, labels, grp, seed):
    """Chép nguyên hàm assign của du_lieu/scripts/make_split.py. stems: danh sách ảnh có nhãn, theo thứ tự tên."""
    gids = sorted({grp[s] for s in stems})
    gmap = {g: k for k, g in enumerate(gids)}
    GC, GI = np.zeros((len(gids), NC)), np.zeros(len(gids))
    for s in stems:
        k = gmap[grp[s]]
        GI[k] += 1
        for c in labels[s]:
            GC[k, c] += 1
    Cn = GC.sum(0)
    feasible = (GC > 0).sum(0) >= 2
    tc, ti = RATIOS[:, None] * Cn[None, :], RATIOS * GI.sum()

    def cost(S, I):
        c = ((S - tc) ** 2 / (tc + 1)).sum() + 3.0 * ((I - ti) ** 2 / ti).sum()
        c += 1e4 * (S[0] == 0).sum()
        c += 800.0 * ((S[1] == 0) & feasible).sum() + 1200.0 * ((S[2] == 0) & feasible).sum()
        return c

    rng, best = random.Random(seed), None
    for _ in range(20):
        asg = np.array([rng.choices([0, 1, 2], RATIOS)[0] for _ in gids])
        S = np.stack([GC[asg == s].sum(0) for s in range(3)])
        I = np.array([GI[asg == s].sum() for s in range(3)])
        cur, T = cost(S, I), 20.0
        for _ in range(8000):
            k = rng.randrange(len(gids))
            old = asg[k]
            new = rng.choice([x for x in range(3) if x != old])
            S[old] -= GC[k]; S[new] += GC[k]; I[old] -= GI[k]; I[new] += GI[k]
            c2 = cost(S, I)
            if c2 < cur or rng.random() < math.exp((cur - c2) / T):
                asg[k] = new
                cur = c2
            else:
                S[old] += GC[k]; S[new] -= GC[k]; I[old] += GI[k]; I[new] -= GI[k]
            T = max(0.01, T * 0.999)
        if best is None or cur < best[0]:
            best = (cur, asg.copy())
    return {s: TAG[int(best[1][gmap[grp[s]]])] for s in stems}


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--seed", type=int, required=True)
    ap.add_argument("--manifest", default="data/vn_signs_crops/manifest.csv")
    ap.add_argument("--info-g", default="du_lieu/crops_info.json")
    ap.add_argument("--chi-so", action="store_true", help="chỉ in so sánh, không ghi file (dùng để kiểm seed 0)")
    args = ap.parse_args()
    out = f"data/vn_signs_crops/manifest_chia{args.seed}.csv"
    info_out = f"du_lieu/crops_info_chia{args.seed}.json"
    if not args.chi_so and os.path.exists(out):
        sys.exit(f"Dừng: {out} đã tồn tại, không ghi đè.")

    rows = list(csv.DictReader(open(args.manifest, newline="")))
    labels, grp, g_split = {}, {}, {}
    for r in rows:
        labels.setdefault(r["stem"], []).append(int(r["class_id"]))
        grp[r["stem"]] = int(r["group"])
        g_split[r["stem"]] = r["split"]
    stems = sorted(labels)
    sp = assign(stems, labels, grp, args.seed)

    same = sum(sp[s] == g_split[s] for s in stems) / len(stems)
    n_img = {t: sum(v == t for v in sp.values()) for t in TAG}
    new_rows = [{**r, "split": sp[r["stem"]]} for r in rows]
    n_crop = {t: sum(r["split"] == t for r in new_rows) for t in TAG}
    cls = {t: sorted({int(r["class_id"]) for r in new_rows if r["split"] == t}) for t in TAG}
    groups_split = {}
    for s in stems:
        groups_split.setdefault(grp[s], set()).add(sp[s])
    assert all(len(v) == 1 for v in groups_split.values()), "Có nhóm frame bị tách ra nhiều tập"
    g_test = {int(r["class_id"]) for r in rows if r["split"] == "test"}
    print(f"seed chia {args.seed}: ảnh cùng tập với split đang dùng {same:.1%}; ảnh {n_img}; ảnh cắt {n_crop}; "
          f"số lớp train/val/test {len(cls['train'])}/{len(cls['val'])}/{len(cls['test'])}; "
          f"lớp test chung với test đang dùng {len(set(cls['test']) & g_test)}")
    print(f"  lớp không có ở val: {sorted(set(range(NC)) - set(cls['val']))}")
    print(f"  lớp không có ở test: {sorted(set(range(NC)) - set(cls['test']))}")
    if args.chi_so:
        return

    fields = list(rows[0])
    with open(out, "w", newline="") as f:
        wr = csv.DictWriter(f, fieldnames=fields)
        wr.writeheader()
        wr.writerows(new_rows)
    mean, std = train_mean_std(new_rows, os.path.dirname(os.path.abspath(out)))
    info_g = json.load(open(args.info_g, encoding="utf-8"))
    info = dict(nguon=args.manifest, manifest=out,
                cach_chia=f"theo nhóm frame, thuật toán assign của make_split.py, seed {args.seed}, nhãn đã sửa",
                md5_nhan=info_g["md5_nhan"], margin=info_g["margin"], so_anh=n_img, so_anh_cat=n_crop,
                so_lop={t: len(cls[t]) for t in TAG}, lop_test=cls["test"], lop_val=cls["val"],
                anh_cung_tap_voi_split_dang_dung=round(same, 4), mean_std_size=64, mean=mean, std=std)
    with open(info_out, "w", encoding="utf-8") as f:
        json.dump(info, f, ensure_ascii=False, indent=2)
    print("Đã ghi", out, "và", info_out)


if __name__ == "__main__":
    main()
