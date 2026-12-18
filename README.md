# Nhận diện biển báo giao thông Việt Nam bằng mạng tích chập tự xây

Bài tập lớn môn **Học sâu và ứng dụng (IT4653)**, mã lớp 172901, Đại học Bách khoa Hà Nội. Giảng viên hướng dẫn: Nguyễn Thị Kim Anh. **Nhóm 15.**

| STT | Họ và tên | MSSV |
|---|---|---|
| 1 | Nguyễn Trọng Dũng | 20235054 |
| 2 | Phan Anh Đức | 20235047 |
| 3 | Trần Minh Quân | 20235201 |
| 4 | Trần Sỹ Nguyên | 20235181 |

Nhóm **tự xây dựng và train từ đầu** mọi mạng. Không dùng mạng hay trọng số đã học trước: không file `.pt` có sẵn, không trọng số ImageNet hay COCO.

## Báo cáo, slide, demo

| | File |
|---|---|
| Báo cáo | [`bao_cao/bao_cao_v2.docx`](bao_cao/bao_cao_v2.docx), bản PDF [`bao_cao/bao_cao_v2.pdf`](bao_cao/bao_cao_v2.pdf), bản Markdown [`bao_cao/bao_cao_v2.md`](bao_cao/bao_cao_v2.md) |
| Slide thuyết trình | [`bao_cao/slide_v2.pptx`](bao_cao/slide_v2.pptx), bản PDF [`bao_cao/slide_v2.pdf`](bao_cao/slide_v2.pdf) |
| Số liệu mọi lần chạy | [`ket_qua/ket_qua.csv`](ket_qua/ket_qua.csv) (mỗi lần chạy một dòng) |
| Bảng tham số tính tay | [`ket_qua/bang_tham_so.md`](ket_qua/bang_tham_so.md) |
| Giao diện demo | [`demo/app.py`](demo/app.py) |

Bản đầu, dài hơn, vẫn giữ để tra cứu: [`bao_cao/bao_cao.md`](bao_cao/bao_cao.md), [`bao_cao/slide.pdf`](bao_cao/slide.pdf).

## Bài toán và hai hướng làm

- **Hướng A (chính): mạng phân loại tự xây.** CNN viết bằng PyTorch, phân loại 52 loại biển trên ảnh cắt 64×64. Xây từng bước. Code và `ket_qua.csv` dùng mã A0–A7, báo cáo v2 gọi bằng tên:
  - A0: LeNet;
  - A1: VGG nhỏ;
  - A2: VGG + BatchNorm;
  - A3: dropout và tăng cường dữ liệu;
  - A4: mạng trơn và ResNet, 5, 9 và 33 conv. Mạng chốt là **ResNet 9 conv** (`a4rs`);
  - A5: optimizer và lịch lr;
  - A7: ensemble.
- **Hướng B (so sánh): phát hiện biển trên cả khung hình.** B0 là YOLOv8s tạo từ file `yolov8s.yaml`, train từ đầu trên Kaggle.

## Dữ liệu

- **Nguồn:** bộ `archive`, định dạng YOLO, 52 lớp, ảnh camera hành trình ở TP.HCM.
- **Đã sửa trên bản copy:** loại 25 ảnh nhãn rỗng, sửa box trùng và box vượt khung, xoay lại 39 ảnh, đặt tên lớp tiếng Việt. Bản gốc giữ nguyên.
- **Quy mô sau khi sửa:** 3191 ảnh, 8329 box.
- **Chia theo nhóm frame,** để ảnh liền nhau của cùng một đoạn video không rơi vào hai tập khác nhau. Split gốc của `archive` có 30,7% ảnh test gần trùng ảnh train.

| Tập | Ảnh | Box | Số lớp có mặt |
|---|---:|---:|---:|
| train | 2138 | 5621 | 52 |
| val | 474 | 1078 | 35 |
| test | 579 | 1630 | 41 |

Mọi macro-F1 và mAP trên test chỉ tính trên 41 lớp có mặt, trên val là 35 lớp.

**Ảnh không có trong git.** Dataset đã sửa nhãn (ảnh YOLO, ảnh cắt, manifest) ở Kaggle: [`dngnguyntrng/vn-sign`](https://www.kaggle.com/datasets/dngnguyntrng/vn-sign).

## Cấu trúc thư mục

```
src/                 code PyTorch: dữ liệu, mạng, train, đánh giá, phân tích, vẽ hình
  data/              cắt ảnh, dataset, tăng cường, các cách chia khác
  models/            A0–A4, khởi tạo trọng số
  yolo/              script B0 cho Kaggle
demo/app.py          giao diện Streamlit
du_lieu/
  scripts/           script dựng dataset từ archive, chia tập, kiểm tra
  splits/            danh sách ảnh train/val/test, groups.csv (nhóm frame)
  log/               log khi dựng và kiểm tra dataset
ket_qua/             ket_qua.csv, bảng tham số, số liệu B0, MSP vùng nền
bao_cao/             báo cáo, slide, hình; tao_word.py và tao_slide_v2.py dựng bản Word và slide
data/                không có trong git: dataset làm việc, ảnh cắt, trọng số
```

## Chạy lại

**Môi trường:** Python 3.14, PyTorch 2.14 (MPS hoặc CUDA), torchvision, NumPy, Pillow, Matplotlib. B0 cần Ultralytics 8.4.191. Demo cần Streamlit và OpenCV.

**Dựng dataset từ `archive`.** Các script chỉ đọc `archive`, ghi ra thư mục mới, và dừng nếu thư mục đích đã có:

```bash
python3 -I du_lieu/scripts/build_dataset.py <archive_dir> du_lieu/splits data/vn_signs_yolo
python3 -I du_lieu/scripts/verify_dataset.py <archive_dir> data/vn_signs_yolo
python -m src.data.make_crops
```

Hoặc tải thẳng bộ đã dựng từ Kaggle.

**Train và đánh giá** (chạy từ gốc repo):

```bash
python -m src.summary --model a4rs
python -m src.train --model a4rs --augment a3 --seed 0
python -m src.evaluate --run data/runs_a/a4rs_adam_lr0.001_auga3_s0 --split val
python -m src.ve_hinh_bao_cao
```

**B0:** dán `src/yolo/b0_train.py` vào notebook Kaggle (GPU, có Internet), sửa `SEED`, chạy Save & Run All.

**Demo:**

```bash
streamlit run demo/app.py
```

Phần phát hiện của demo cần `data/b0/best.pt` (output `runs_b/b0_s0/weights/best.pt` của notebook B0).

**Dựng lại bản Word và slide** bản v2 (số liệu slide nằm trong script; bảng phân công lấy từ `bao_cao_v2.md`):

```bash
python bao_cao/tao_word.py --nguon bao_cao/bao_cao_v2.md --ra bao_cao/bao_cao_v2.docx
python bao_cao/tao_slide_v2.py
```

Mở file Word rồi cập nhật mục lục (chuột phải → Update Field) để có số trang. Hình biểu đồ của bản v2 vẽ bằng `python -m src.ve_hinh_bao_cao --ten-moi`.

## Nguồn gốc repo

Repo được tạo từ đồ án [thuanvipghe/Traffic-sign-VietNam-recognition](https://github.com/thuanvipghe/Traffic-sign-VietNam-recognition) (ĐH Tôn Đức Thắng, 2023–2024), dùng bộ 46 lớp khác và các model đã train sẵn. Nhóm không dùng dữ liệu, model hay code của đồ án đó. Nội dung cũ đã xoá khỏi repo ngày 2026-11-10 và vẫn xem được trong lịch sử git, ở commit [`7dde2b3`](https://github.com/ntdunggg/TrafficSignDetection/tree/7dde2b30b64a77ef5ac806c10e6cfa27076d303a).
