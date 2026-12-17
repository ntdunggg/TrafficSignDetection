# Nhận diện biển báo giao thông Việt Nam bằng mạng tích chập tự xây

**Báo cáo bài tập lớn môn Học sâu và ứng dụng, Đại học Bách khoa Hà Nội**

| | |
|---|---|
| Môn | Học sâu và ứng dụng |
| Mã học phần | IT4653 |
| Mã lớp | 172901 |
| Giảng viên hướng dẫn | Nguyễn Thị Kim Anh |
| Nhóm sinh viên thực hiện | Nhóm 15 |

| STT | Họ và tên | MSSV |
|---|---|---|
| 1 | Nguyễn Trọng Dũng | 20235054 |
| 2 | Phan Anh Đức | 20235047 |
| 3 | Trần Minh Quân | 20235201 |
| 4 | Trần Sỹ Nguyên | 20235181 |

Mọi con số trong báo cáo lấy từ bảng [`ket_qua/ket_qua.csv`](../ket_qua/ket_qua.csv) (mỗi lần chạy một dòng) và các file khác trong `ket_qua/`; chỗ nào lấy từ đâu đã ghi kèm. Bảng tính tay đầy đủ của từng mạng ở [`ket_qua/bang_tham_so.md`](../ket_qua/bang_tham_so.md).

**Quy ước số liệu.**
- Mỗi cấu hình chạy 3 seed (0, 1, 2). Báo cáo trung bình ± độ lệch chuẩn mẫu (chia n − 1).
- **Val có 35 lớp, test có 41 lớp** (mục 3.3 giải thích vì sao). Mọi macro-F1 và mAP đều tính trên các lớp có mặt trong tập đó, trừ khi ghi khác.
- Dấu thập phân là dấu phẩy.

---

## Tóm tắt

Bài toán: nhận ra 52 loại biển báo giao thông Việt Nam trong ảnh camera hành trình quay ở TP.HCM (3191 ảnh, 8329 box). **Mọi mạng đều tự xây và train từ đầu**, không dùng trọng số đã học trước.

Ba kết quả chính:

1. **Cách chia dữ liệu quan trọng hơn kiến trúc mạng.** Ảnh trong bộ dữ liệu là các frame liền nhau của video. Split gốc chia ngẫu nhiên từng ảnh, nên 612/639 ảnh test có frame liền kề nằm trong train. Nhóm chia lại theo nhóm frame. Cùng một mạng A2, cùng cách train:
   - chia ngẫu nhiên: test macro-F1 **0,963 ± 0,006**;
   - chia theo nhóm frame: **0,467 ± 0,041** (41 lớp chung).

   Con số 0,96 đo khả năng nhớ cảnh đã thấy, không đo khả năng nhận biển ở cảnh mới.
2. **Xây mạng từng bậc giúp được, nhưng ít.** Test macro-F1 (41 lớp) tăng gần như đúng theo thứ tự xây mạng: A0 LeNet 0,434 → A2 VGG + BN 0,467 → A3-a (thêm tăng cường dữ liệu) 0,497 ≈ A4 có kết nối tắt 0,497 → ensemble 3 kiến trúc **0,544 ± 0,044**. Mỗi bậc liền kề chỉ hơn nhau cỡ một độ lệch chuẩn. Phần làm thêm sau khi chấm test (mục 4.9) có hai kết quả:
   - Mạng trơn 33 conv có suy biến: khớp train kém hơn mạng trơn 9 conv. Kết nối tắt bỏ được suy biến này.
   - Đổi cách chia tập thì test macro-F1 vẫn ở khoảng 0,50–0,52.
3. **Cái khó nằm ở dữ liệu.** Nhiều lớp chỉ có 1–4 cảnh quay ở train. Khi cảnh test khác cảnh train, recall rơi về gần 0: lớp chỉ có 1 cảnh ở test có recall trung bình 0,42, lớp có từ 2 cảnh trở lên đạt 0,82. Cỡ ảnh cắt không giải thích được lỗi. Một bộ phát hiện khác hẳn (YOLOv8s train từ đầu, test mAP50-95 **0,343 ± 0,034**) kém ở đúng những lớp mà mạng phân loại kém: tương quan từng lớp là 0,80.

### Phân công và mức đóng góp

Phân công công việc và đánh giá của nhóm về kết quả thực hiện của từng thành viên (tổng đóng góp 100%).

| Thành viên | Vai trò | Công việc chính | Đóng góp |
|---|---|---|---|
| Nguyễn Trọng Dũng | Trưởng nhóm; dữ liệu, tổng hợp | Làm sạch nhãn, chia tập theo nhóm frame, cắt ảnh; khung code; A0–A2 và bảng tham số; chấm test, Thí nghiệm 5; báo cáo, slide, demo | 28% |
| Phan Anh Đức | Ensemble, đánh giá | A7 ensemble; phân tích lỗi trên test; ảnh ngoài phân phối; trả lời H1–H4 | 24% |
| Trần Minh Quân | Huấn luyện, chống overfitting | A3 dropout, tăng cường dữ liệu; A4 kết nối tắt; khởi tạo trọng số, hàm kích hoạt | 24% |
| Trần Sỹ Nguyên | Hướng B: YOLO | B0 YOLOv8s trên Kaggle; A5 optimizer, lịch lr; mạng 33 conv, đổi cách chia tập | 24% |

---

## Mục lục

- [1. Giới thiệu đề tài](#1-giới-thiệu-đề-tài)
- [2. Mô tả bài toán](#2-mô-tả-bài-toán)
- [3. Tập dữ liệu sử dụng](#3-tập-dữ-liệu-sử-dụng)
- [4. Xây dựng mạng](#4-xây-dựng-mạng)
- [5. Thiết kế hệ thống](#5-thiết-kế-hệ-thống)
- [6. Cài đặt hệ thống](#6-cài-đặt-hệ-thống)
- [7. Kết quả trên test và phân tích](#7-kết-quả-trên-test-và-phân-tích)
- [8. Trả lời các câu hỏi H1–H4](#8-trả-lời-các-câu-hỏi-h1h4)
- [9. Hỏi đáp theo từng phần](#9-hỏi-đáp-theo-từng-phần)
- [10. Hướng dẫn sử dụng](#10-hướng-dẫn-sử-dụng)
- [11. Khó khăn và cách giải quyết](#11-khó-khăn-và-cách-giải-quyết)
- [12. Kết luận và hướng phát triển](#12-kết-luận-và-hướng-phát-triển)
- [Tài liệu tham khảo](#tài-liệu-tham-khảo)
- [Phụ lục A. Bảng tham số từng mạng (tính tay)](#phụ-lục-a-bảng-tham-số-từng-mạng-tính-tay)
- [Phụ lục B. Danh sách file nộp](#phụ-lục-b-danh-sách-file-nộp)

---

## 1. Giới thiệu đề tài

### 1.1. Bối cảnh thực tế

Biển báo giao thông cho người lái biết đoạn đường phía trước cấm gì, nguy hiểm gì và phải làm gì. Một hệ thống tự nhận ra biển báo từ camera trên xe có thể nhắc người lái khi họ không để ý biển. Đây cũng là một phần của các hệ hỗ trợ lái xe và xe tự hành.

Camera hành trình nay đã phổ biến, nên có sẵn rất nhiều video đường phố. Nhưng nhận biển báo Việt Nam từ ảnh camera hành trình khó vì ba lý do:
- **Biển rất nhỏ trong khung hình.** Trung vị cạnh dài của box chỉ 36 px.
- **Nhiều loại biển gần giống nhau.** Ví dụ cùng khung tròn đỏ, chỉ khác biểu tượng hoặc chữ số bên trong.
- **Dữ liệu có ít cảnh quay khác nhau.** Ảnh là các frame liền nhau của vài đoạn video. Nhiều loại biển chỉ xuất hiện ở 1–4 đoạn đường.

### 1.2. Mục tiêu của đề tài

1. **Tự xây và tự train mạng tích chập phân loại 52 loại biển.** Không dùng mạng hay trọng số đã học trước.
2. **Xây mạng từng bậc, từ A0 đến A7.** Mỗi bậc đổi một yếu tố và gắn với một phần của bài giảng: LeNet, VGG, BatchNorm, dropout và tăng cường dữ liệu, kết nối tắt, optimizer, ensemble.
3. **Đo mỗi thay đổi bằng số liệu:** 3 seed, chọn trên val, test chỉ chấm một lần.
4. **Kiểm tra cách chia dữ liệu và sửa lại nếu sai.** Đo xem cách chia làm thay đổi điểm bao nhiêu.
5. **So với một bộ phát hiện chuẩn:** YOLOv8s, cũng train từ đầu.
6. **Trả lời các câu hỏi của môn (H1–H4) bằng số liệu**, và làm một giao diện demo.

### 1.3. Phạm vi bài toán

| Nội dung | Mô tả |
|---|---|
| Loại bài toán chính | Phân loại ảnh 52 lớp (hướng A). Phát hiện kèm phân loại trên cả khung hình (hướng B, để so sánh) |
| Đầu vào | Ảnh camera hành trình 960×540 hoặc 1920×1080. Hướng A nhận ảnh cắt quanh biển, đưa về 64×64 |
| Đầu ra | Loại biển (một trong 52 lớp). Hướng B có thêm vị trí biển (box) |
| Mạng chính | A4-res-sâu: mạng có kết nối tắt, 9 conv, 1.239.764 tham số, tự xây bằng PyTorch |
| Dữ liệu | 3191 ảnh, 8329 box, chia theo nhóm frame: train 2138, val 474, test 579 ảnh |
| Ràng buộc | Không dùng mạng hay trọng số đã học trước (yêu cầu của cô). Không lật ảnh |
| Thước đo | Macro-F1: val tính trên 35 lớp, test trên 41 lớp. B0 dùng mAP50-95 |

---

## 2. Mô tả bài toán

### 2.1. Phát biểu bài toán: đầu vào và đầu ra

- **Đầu vào:** ảnh camera hành trình 960×540 hoặc 1920×1080, có thể chứa nhiều biển (trung bình 2,6 biển mỗi ảnh, nhiều nhất 12).
- **Đầu ra:** loại biển, một trong 52 lớp theo QCVN (biển cấm P, nguy hiểm W, hiệu lệnh R, chỉ dẫn I, biển phụ S).
- Biển rất nhỏ: cạnh dài của box có trung vị 36 px trên ảnh gốc, 46,7% box nhỏ hơn 32×32 px.

### 2.2. Hai hướng làm

| Hướng | Làm gì | Vai trò |
|---|---|---|
| **A (chính)** | Cắt vùng biển theo box có sẵn, đưa về 64×64. Tự viết CNN phân loại 52 lớp bằng PyTorch, xây theo bậc A0 → A7, mỗi bậc đổi một yếu tố và gắn với một bài giảng | Phần "tự xây mạng" |
| **B (bổ sung)** | B0: YOLOv8s tạo từ file cấu hình `yolov8s.yaml` (khởi tạo ngẫu nhiên), train từ đầu, phát hiện và phân loại trên cả khung hình | Mốc so sánh. Không phải mạng tự xây: kiến trúc là của Ultralytics |

Hướng A phân loại ảnh cắt từ **box thật**. Nó tương ứng với giai đoạn 2 của một hệ hai giai đoạn, khi giai đoạn 1 (tìm biển) làm hoàn hảo. Vì vậy macro-F1 của hướng A và mAP của B0 **không cùng thước đo**, chỉ so được ở mức ý tưởng (chương 8, H2).

| Bậc | Thay đổi so với bậc trước | Câu hỏi của môn | Bài giảng |
|---|---|---|---|
| A0 | Mạng kiểu LeNet: 2 conv 5×5, pooling, 3 FC | Đếm tham số, kích thước đầu ra | Giáo trình chương 3 |
| A1 | Khối conv 3×3 kiểu VGG, sâu hơn | Vì sao chồng nhiều conv 3×3 | Slide VGG (bài 3) |
| A2 | Thêm BatchNorm | Tham số của BN, train khác suy diễn thế nào, có hội tụ nhanh hơn không | Giáo trình 4.4 |
| A3 | Dropout, tăng cường dữ liệu | Overfitting, giảm được bao nhiêu | Giáo trình 4.7, 4.8 |
| A4 | Khối residual | Mạng sâu có suy biến không | Slide ResNet (bài 3) |
| A5 | Optimizer, lịch lr | SGD + momentum so với Adam, lịch lr | Giáo trình 4.5, 4.6; slide bài 5 |
| A7 | Ensemble | Kết hợp mô hình tăng bao nhiêu, tốn gì | Giáo trình 4.9 |

A6 (tinh chỉnh ResNet-18 đã học trên ImageNet) đã bỏ, vì cô không cho dùng mạng đã học trước. Câu transfer learning trả lời bằng lý thuyết (mục 9.3).

### 2.3. Quy tắc thí nghiệm (đặt trước khi chạy)

1. **Không dùng mạng hoặc trọng số đã học trước.** Không file `.pt` có sẵn, không `pretrained=True`. Ultralytics 8.4.191 tự tải `yolo26n.pt` để kiểm tra AMP trước khi train; nhóm thay hàm `check_amp` để không tải file đó (mục 4.10).
2. **Không lật ảnh.** Nhiều lớp chỉ khác nhau ở chiều trái/phải (cấm rẽ trái / cấm rẽ phải, ngoặt trái / ngoặt phải). Lật ảnh mà giữ nhãn sẽ tạo mẫu sai. YOLO đặt `fliplr=0` (mặc định của Ultralytics là 0,5).
3. **Chọn trên val, test chỉ chấm một lần** cho cấu hình đã chốt. Danh sách cấu hình chấm test được chốt và ghi lại trước khi chấm.
4. **Mỗi cấu hình 3 seed**, đổi một yếu tố mỗi lần.
5. **Quy tắc chọn:** trung bình val macro-F1 cao nhất. Nếu chênh lệch nhỏ hơn độ lệch chuẩn thì coi là hoà, chọn bản có độ lệch chuẩn nhỏ hơn.
6. **Ghi phiên bản nhãn:** md5 thư mục nhãn `80a393b981121f57e7080674c2750722` giống nhau ở mọi lần chạy.

**Vì sao dùng macro-F1:** các lớp lệch nhau rất nhiều (lớp ít nhất 5 box, lớp nhiều nhất hàng trăm). Accuracy bị các lớp lớn chi phối. Macro-F1 lấy trung bình F1 của từng lớp, nên lớp nhỏ được tính ngang lớp lớn.

### 2.4. Các chỉ số đánh giá

| Chỉ số | Ý nghĩa | Dùng ở đâu |
|---|---|---|
| Accuracy | Tỉ lệ ảnh cắt được phân loại đúng | Kèm theo, không dùng để chọn |
| **Macro-F1** | Trung bình F1 của từng lớp có trong tập đánh giá. F1 của lớp c = 2·TP / (2·TP + FP + FN) | **Chỉ số chính** để chọn cấu hình (val) và báo cáo (test) |
| Recall từng lớp | Trong các ảnh thật sự thuộc lớp c, tỉ lệ được nhận đúng | Phân tích lỗi (mục 7.4) |
| Confusion matrix | Hàng là lớp thật, cột là lớp dự đoán | Tìm cặp lớp hay nhầm (mục 7.4) |
| mAP50, mAP50-95 | Trung bình AP của các lớp. AP tính ở ngưỡng IoU 0,5, hoặc trung bình các ngưỡng IoU từ 0,5 đến 0,95 | B0 (mục 7.2) |
| Precision, recall (B0) | Trong các box B0 báo, tỉ lệ đúng; trong các biển thật, tỉ lệ được tìm thấy | B0 (mục 7.2) |
| MSP, AUROC | Xác suất softmax lớn nhất, và khả năng dùng nó để tách biển thật khỏi vùng nền (0,5 là đoán bừa, 1 là tách hoàn hảo) | Ảnh ngoài phân phối (mục 7.5) |

---

## 3. Tập dữ liệu sử dụng

### 3.1. Nguồn và quy mô

- Bộ `archive` định dạng YOLO, 52 lớp, ảnh camera hành trình ở TP.HCM.
- Sau khi làm sạch: **3191 ảnh, 8329 box**. Bản gốc giữ nguyên (đã kiểm md5 của 6437 file trước và sau). Mọi sửa đổi làm trên bản copy `data/vn_signs_yolo/`.

### 3.2. Làm sạch nhãn

| Việc | Chi tiết |
|---|---|
| Loại 25 ảnh nhãn rỗng | Một số ảnh có biển nhỏ chưa gán nhãn, nên không dùng làm ảnh nền |
| Xoá 2 box chồng khít khác lớp | Ảnh 1965, 2095: cùng một biển gán hai lớp. Giữ lớp 23 |
| Sửa 1 box vượt khung ảnh | Ảnh 0248 |
| Xoay lại 39 ảnh 1319–1357 | Ảnh dọc 540×960 bị xoay 90° cả khung, không có thẻ EXIF. Xoay ảnh và đổi toạ độ box theo `x' = y, y' = 1 − x, w' = h, h' = w`, vẽ lại box để kiểm |
| Xem bằng mắt 683 box qua catalog | 599 đúng, 80 không rõ (giữ nhãn), 4 sai |
| Xoá 3 box lớp 16 bị đánh Sai, chuyển box 1193#2 từ lớp 28 sang lớp 30 | Box 1193#2 là biển "chỉ xe tải". Vì box này là box lớp 28 duy nhất ở test, lớp 28 thành không đánh giá được |
| Đặt tên lớp tiếng Việt | |

### 3.3. Chia theo nhóm frame

**Vấn đề.** Ảnh đánh số liền nhau là các frame của video, hai frame liền nhau có tương quan trung vị 0,9. Split gốc chia ngẫu nhiên từng ảnh:
- 612/639 ảnh test có ảnh train liền số;
- 30,7% ảnh test có một ảnh train giống trên 0,95 (tương quan ảnh xám thu nhỏ).

Đây là kiểu rò rỉ đã được ghi nhận: GTSRB chia train/test theo *track* (chuỗi ảnh của cùng một biển) để mọi ảnh của một biển nằm cùng một tập (Stallkamp và cộng sự 2011). Barz và Denzler (2020) cho thấy ảnh gần trùng giữa train và test làm điểm test bị thổi phồng.

**Cách làm** (`du_lieu/scripts/`, log ở `du_lieu/log/`):
1. Tính tương quan giữa ảnh xám thu nhỏ 64×36 của các ảnh.
2. Cắt nhóm khi hai ảnh liền số có tương quan dưới 0,5, hoặc khi đổi kích thước ảnh.
3. Gộp hai nhóm nếu có cặp ảnh tương quan trên 0,95 (cùng cảnh quay lại).
4. Gán **nguyên nhóm** vào một tập bằng simulated annealing (20 lần khởi tạo × 8000 bước, seed 0). Thứ tự ưu tiên: mọi lớp có ở train; lớp có từ 2 nhóm trở lên có mặt ở val và test; tỉ lệ ảnh và box gần 70/15/15.

Không dùng `StratifiedGroupKFold` của scikit-learn vì hàm đó chỉ dành cho mỗi mẫu một nhãn, còn ở đây một ảnh có nhiều box thuộc nhiều lớp.

**Kết quả:**

| | Số ảnh | Box | Số lớp có mặt | Ảnh giống train > 0,95 |
|---|---:|---:|---:|---:|
| train | 2138 | 5621 | 52 | |
| val | 474 | 1078 | **35** | 0,0% |
| test | 579 | 1630 | **41** | 0,0% (split gốc: 30,7%) |

**Cái giá:**
- **11 lớp chỉ có ở train, không đánh giá được** (15, 21, 24, 27, 28, 29, 42, 44, 47, 48, 51). Mỗi lớp này chỉ xuất hiện trong đúng một nhóm frame. Một nhóm phải nằm trọn một tập, nên toàn bộ box của lớp đó chỉ nằm được ở một tập, và thuật toán đặt chúng vào train để mạng còn học được. Đổi seed chia (đo với 5 seed) thì 10 lớp đầu luôn giống hệt nhau, nên nguyên nhân là dữ liệu, không phải seed.
- **6 lớp có ở test nhưng không có ở val** (11, 20, 33, 38, 43, 50). Lúc chọn epoch không ai thấy các lớp này (mục 7.1).
- Chỉ 59–74% ảnh giữ nguyên tập khi đổi seed chia. Điểm test phụ thuộc vào một cách chia cụ thể.

### 3.4. Ảnh cắt cho hướng A

- **Cách cắt** (`src/data/make_crops.py`): hình vuông, tâm là tâm box, cạnh = round(1,2 × cạnh dài box). Phần vượt ra ngoài ảnh đệm bằng pixel mép. Cắt vuông để biển không bị méo; lề 10% mỗi bên theo cách làm của GTSRB.
- **Số ảnh cắt:** train 5621, val 1078, test 1630 (một ảnh cắt mỗi box). Đọc qua `manifest.csv` có `class_id` cố định. Không dùng `ImageFolder`, vì val chỉ có 35 lớp và test 41 lớp, `ImageFolder` sẽ đánh số lớp khác nhau giữa các tập.
- **Kích thước 64×64:** 78,1% box có cạnh dài ≤ 64 px, nên 64×64 giữ được gần hết chi tiết. Đổi lại, 71,4% ảnh cắt có cạnh ≤ 64 px sẽ bị phóng to; phóng to không thêm thông tin. Cạnh ảnh cắt: nhỏ nhất 8 px, trung vị 43 px, lớn nhất 570 px.
- **Chuẩn hoá** bằng mean/std tính trên train (giáo trình 4.2): mean (0,468; 0,437; 0,462), std (0,207; 0,199; 0,208).

---

## 4. Xây dựng mạng

Chương này mô tả từng mạng (kích thước đầu ra, số tham số từng lớp, lý do chọn) và kết quả trên val dùng để chọn cấu hình. Kết quả trên test ở chương 7.

### 4.1. Cấu hình chung

| Thứ | Giá trị |
|---|---|
| Code | `src/models/`, `src/train.py`, `src/evaluate.py`, `src/summary.py` |
| Đầu vào | 3×64×64, chuẩn hoá theo mean/std của train |
| Loss | `CrossEntropyLoss` (softmax nằm trong loss) |
| Optimizer | Adam, lr 1e-3, lr không đổi, weight decay 0 (A5 thử các lựa chọn khác) |
| Batch, số epoch | 128, 30 |
| Chọn checkpoint | epoch có val macro-F1 cao nhất |
| Máy | MacBook M2, GPU qua MPS. Python 3.14.7, PyTorch 2.14.1 |

Mọi số tham số dưới đây được **tính tay trước, rồi kiểm bằng `python -m src.summary --model <tên>`**, khớp hết. Receptive field (RF) chỉ tính tay.

**Ba công thức dùng cho mọi bảng:**

    Kích thước:       N_ra = (N_vào + 2P − F) / S + 1
    Tham số conv:     (F · F · C_vào + 1) · C_ra          (không có +1 nếu bias=False)
    Tham số Linear:   (số_vào + 1) · số_ra
    Receptive field:  r_ra = r_vào + (k − 1) · j_vào,   j_ra = j_vào · s     (bắt đầu r = 1, j = 1)

ReLU, max pool, flatten, dropout, global average pooling có 0 tham số.

### 4.2. A0: kiểu LeNet-5

Code `src/models/a0_lenet.py`.

| # | Lớp | Đầu ra | Tham số | RF | j |
|---|---|---|---:|---:|---:|
| 0 | Đầu vào | 3×64×64 | | 1 | 1 |
| 1 | Conv 5×5, 3→6, S 1, P 0 + ReLU | 6×60×60 | (5·5·3 + 1)·6 = 456 | 5 | 1 |
| 2 | MaxPool 2 | 6×30×30 | 0 | 6 | 2 |
| 3 | Conv 5×5, 6→16 + ReLU | 16×26×26 | (5·5·6 + 1)·16 = 2.416 | 14 | 2 |
| 4 | MaxPool 2 | 16×13×13 | 0 | **16** | 4 |
| 5 | Flatten | 2704 | 0 | | |
| 6 | Linear 2704→120 + ReLU | 120 | 2705·120 = **324.600** | toàn ảnh | |
| 7 | Linear 120→84 + ReLU | 84 | 121·84 = 10.164 | | |
| 8 | Linear 84→52 | 52 | 85·52 = 4.420 | | |
| | **Tổng** | | **342.056** | | |

- **Phần conv chỉ có 2.872 tham số (0,8%).** Riêng Linear 2704→120 chiếm 94,9%. Lý do: một bộ lọc conv dùng chung ở mọi vị trí (chia sẻ trọng số), nên số tham số không phụ thuộc cỡ ảnh; lớp FC có một trọng số riêng cho mỗi cặp (đầu vào, đầu ra).
- RF cuối phần conv là 16×16, một phần tư cạnh ảnh. Mỗi đặc trưng chỉ nhìn một mảng của tấm biển.
- **Khác LeNet-5 gốc** (LeCun và cộng sự 1998):
  - LeNet-5 nhận ảnh xám 32×32, A0 nhận ảnh màu 64×64.
  - LeNet-5 dùng tanh, A0 dùng ReLU (không bão hoà ở vùng dương).
  - LeNet-5 lấy mẫu kiểu trung bình có hệ số học được, A0 dùng max pool không có tham số.
  - Conv thứ hai của LeNet-5 chỉ nối một phần các bản đồ vào theo bảng nối, A0 nối đầy đủ.
  - LeNet-5 ra 10 đơn vị RBF, A0 ra 52 logit.
  - Giữ đúng 6 và 16 kênh, FC 120 và 84.

**Kết quả** (val, 35 lớp): **0,6087 ± 0,0310**, val acc 0,781. Mỗi lần chạy 0,5 phút.

### 4.3. A1: kiểu VGG

Code `src/models/a1_vgg.py`: 3 khối [conv 3×3 → ReLU → conv 3×3 → ReLU → max pool 2] với 32, 64, 128 kênh, rồi FC 256 → FC 52. Mọi conv P = 1, S = 1 nên giữ nguyên cạnh; chỉ max pool làm cạnh giảm một nửa.

| # | Lớp | Đầu ra | Tham số | RF | j |
|---|---|---|---:|---:|---:|
| 1 | Conv 3×3, 3→32 | 32×64×64 | 28·32 = 896 | 3 | 1 |
| 2 | Conv 3×3, 32→32 | 32×64×64 | 289·32 = 9.248 | 5 | 1 |
| 3 | MaxPool 2 | 32×32×32 | 0 | 6 | 2 |
| 4 | Conv 3×3, 32→64 | 64×32×32 | 289·64 = 18.496 | 10 | 2 |
| 5 | Conv 3×3, 64→64 | 64×32×32 | 577·64 = 36.928 | 14 | 2 |
| 6 | MaxPool 2 | 64×16×16 | 0 | 16 | 4 |
| 7 | Conv 3×3, 64→128 | 128×16×16 | 577·128 = 73.856 | 24 | 4 |
| 8 | Conv 3×3, 128→128 | 128×16×16 | 1153·128 = 147.584 | 32 | 4 |
| 9 | MaxPool 2 | 128×8×8 | 0 | **36** | 8 |
| 10 | Flatten | 8192 | 0 | | |
| 11 | Linear 8192→256 | 256 | 8193·256 = **2.097.408** | | |
| 12 | Linear 256→52 | 52 | 257·52 = 13.364 | | |
| | **Tổng** | | **2.397.780** | | |

- Gấp 7 lần tham số của A0. Linear 8192→256 vẫn chiếm 87,5%: sau 3 lần pool còn 8×8 vị trí × 128 kênh = 8192 số, mỗi số nối với cả 256 nơ-ron.
- RF cuối phần conv là 36, hơn nửa cạnh ảnh: sâu hơn, và mỗi lần pool làm j gấp đôi nên các conv sau mở rộng RF nhanh hơn.

**Hai conv 3×3 so với một conv 5×5** (32→32 kênh):

| | RF | Tham số | Số lần ReLU |
|---|---:|---:|---:|
| Hai conv 3×3 | 5 | 2·(3·3·32 + 1)·32 = **18.496** | 2 |
| Một conv 5×5 | 5 | (5·5·32 + 1)·32 = **25.632** | 1 |

Cùng RF, ít hơn 28% trọng số (18C² so với 25C²), thêm một lần phi tuyến. Đây là lập luận của VGG (Simonyan và Zisserman 2014).

**Kết quả** (val, 35 lớp): **0,5799 ± 0,0263**, val acc 0,771. 2,5 phút mỗi lần chạy.

- **A1 không tốt hơn A0**, dù gấp 7 lần tham số và chậm gấp 5 lần. Chênh lệch −0,029 nhỏ hơn độ lệch chuẩn, nên coi là hoà.
- **Overfitting nặng:** train acc khoảng 0,998, val acc 0,77. Val loss nhỏ nhất ở epoch 2–4 (2 trong 3 seed), sau đó tăng lên 2,13–2,93 ở epoch 30 (A0: 1,66–2,42). Hình 1.

![Hình 1](hinh/h1_a0_a1_a2.png)

*Hình 1. Đường liền là trung bình 3 seed, dải mờ là khoảng từ seed thấp nhất đến seed cao nhất. Train loss về khoảng 0,01–0,05, val loss không giảm theo.*

### 4.4. A2: A1 thêm BatchNorm

Code `src/models/a2_vgg_bn.py`. Chỉ đổi một yếu tố so với A1: mỗi conv thành [conv 3×3, `bias=False` → BatchNorm2d → ReLU].

- **BatchNorm2d(C) có 2C tham số học được:** γ (co giãn) và β (dịch) cho mỗi kênh. Thêm **2C + 1 buffer** không học bằng gradient: running mean, running var và một bộ đếm.
- **Conv đặt `bias=False`** vì BN trừ trung bình của kênh, mọi bias cộng trước đó đều bị trừ mất; β của BN làm thay việc dịch.
- A2 có **2.398.228** tham số, hơn A1 448: bỏ 448 bias (32 + 32 + 64 + 64 + 128 + 128), thêm 896 γ, β. Buffer 902. Kích thước đầu ra và RF không đổi so với A1.

**Lúc train và lúc suy diễn khác nhau** (PyTorch, `momentum=0.1`, `eps=1e-5`):
- **Train** (`model.train()`): mỗi kênh tính μ_B, σ²_B trên cả batch và mọi vị trí (128 ảnh × H × W giá trị), chuẩn hoá x̂ = (x − μ_B)/√(σ²_B + ε), ra y = γx̂ + β. Đồng thời cập nhật running = 0,9·running + 0,1·giá trị của batch.
- **Suy diễn** (`model.eval()`): dùng running mean và var đã tích luỹ. Kết quả của một ảnh không phụ thuộc các ảnh khác trong batch, chạy được với batch 1. `src/evaluate.py` gọi `model.eval()` trước khi chấm.

**Kết quả** (val, 35 lớp): **0,6044 ± 0,0141**, val acc 0,772.

- Hơn A1 0,0245, xấp xỉ độ lệch chuẩn của A1, chưa đủ để nói tốt hơn hẳn. Độ lệch chuẩn giảm gần một nửa: ổn định hơn giữa các seed.
- **Hội tụ nhanh hơn ở các epoch đầu** (trung bình 3 seed), đúng với giáo trình 4.4:

  | Epoch | 1 | 2 | 3 | 5 |
  |---|---:|---:|---:|---:|
  | Train loss A1 | 2,965 | 1,324 | 0,578 | 0,188 |
  | Train loss A2 | 2,399 | 0,758 | 0,350 | 0,125 |
  | Val F1 A1 | 0,184 | 0,372 | 0,420 | 0,477 |
  | Val F1 A2 | 0,306 | 0,438 | 0,480 | 0,511 |

  Epoch đầu tiên đạt val F1 ≥ 0,5: A2 là 5, 4, 5; A1 là 5, 12, 6.
- Val loss ở epoch 30 thấp hơn rõ (1,31–1,91 so với 2,13–2,93): mạng bớt tự tin sai.
- **Overfitting vẫn còn:** khoảng cách train acc − val acc 0,227, gần bằng A1. BN không phải cách chữa overfitting chính.

### 4.5. A3: dropout và tăng cường dữ liệu

Xuất phát từ A2 (A3-0 chính là A2). Ba bản, mỗi bản đổi một yếu tố:

| Bản | Đổi gì so với A2 | Tham số |
|---|---|---:|
| A3-d | `Dropout(p=0,5)` trước FC cuối (`src/models/a3_dropout.py`) | 2.398.228 (dropout 0 tham số) |
| A3-a | Tăng cường: `RandomAffine(10°, dịch 10%, co giãn 0,9–1,1)`, `ColorJitter(độ sáng 0,3, tương phản 0,3)` | 2.398.228 |
| A3-da | Cả hai | 2.398.228 |

- **Không lật, không đổi hue** (màu mang nghĩa của biển). Đã xem 8 ảnh × 5 bản tăng cường để kiểm: không ảnh nào bị lật, biển vẫn trong khung.
- **Dropout đặt sau FC 8192→256**, là lớp chiếm 87,5% tham số, chỗ dễ học thuộc nhất.
- **Dropout lúc train và lúc suy diễn:** lúc train, mỗi phần tử của vector 256 bị đặt về 0 với xác suất 0,5, phần còn lại nhân 1/(1 − p) = 2 để kỳ vọng không đổi (inverted dropout). Lúc suy diễn, dropout trả lại nguyên đầu vào.

**Lưu ý đo:** `train_acc` trong log đo trên ảnh đã tăng cường và lúc dropout đang bật, nên thấp hơn độ chính xác thật trên train. Để so khoảng cách train và val công bằng, chấm lại train ở chế độ eval, không tăng cường (`python -m src.evaluate --split train`), gọi là "train acc sạch".

| Bản | Val macro-F1 | Val acc | Train acc sạch | Khoảng cách acc sạch | Khoảng cách theo log | Val loss nhỏ nhất |
|---|---|---|---|---|---|---|
| A3-0 (A2) | 0,6044 ± 0,0141 | 0,772 | 0,9997 | 0,228 | 0,227 | 1,206 |
| A3-d | 0,6513 ± 0,0075 | 0,786 | 0,9986 | 0,213 | 0,195 | 1,014 |
| **A3-a** | **0,6825 ± 0,0360** | 0,789 | 0,9945 | 0,205 | 0,186 | 1,091 |
| A3-da | 0,6429 ± 0,0385 | 0,793 | 0,9779 | 0,185 | 0,095 | 0,835 |

![Hình 2](hinh/h2_a3.png)

*Hình 2. A3: đường liền là trung bình 3 seed. A3-da (vàng) có train loss cao nhất, chưa học xong ở epoch 30.*

**Đọc kết quả:**
- Cả ba bản đều hơn A2: dropout +0,047, tăng cường +0,078 macro-F1, lớn hơn độ lệch chuẩn của A2 (0,014).
- **Khoảng cách train và val giảm ít hơn log cho thấy.** Theo log, A3-da giảm từ 0,227 xuống 0,095. Đo sạch thì chỉ từ 0,228 xuống 0,185. Cả 4 bản vẫn gần như thuộc lòng train (train acc sạch ≥ 0,978): overfitting giảm nhưng chưa hết.
- **A3-da chưa học xong ở 30 epoch:** epoch tốt nhất 28–29 ở cả 3 seed, train loss e30 còn 0,25–0,40, val loss còn đang giảm. Đây là thiếu khớp vì số epoch cố định, chưa chứng minh được ghép cả hai thì tệ hơn.

**Chọn A3-a làm nền cho A4.** Theo quy tắc, A3-a và A3-d hoà (chênh 0,031 < độ lệch chuẩn 0,036), lẽ ra chọn A3-d. Nhóm chọn A3-a vì:
1. A3-a hơn ở từng seed: 0,6558 / 0,6683 / 0,7234 so với 0,6504 / 0,6442 / 0,6592. Ghép 9 cặp seed thì A3-a thắng 8.
2. Tăng cường gắn với dữ liệu, dùng được cho mọi mạng. Dropout gắn với lớp FC 8192→256 của A2, mà A4 bỏ lớp này.

Kiểm định t Welch cho t ≈ 1,47, p ≈ 0,27: **chưa đủ bằng chứng thống kê** rằng A3-a hơn A3-d.

### 4.6. A4: mạng trơn nông, trơn sâu, và có kết nối tắt

**Câu cần trả lời:** mạng trơn sâu hơn có tệ hơn ngay trên **train** không? Đó là **suy biến** (degradation), khác overfitting. Kết nối tắt có sửa được không?

Ba mạng (`src/models/a4_resnet.py`), cùng khung: stem conv 3×3 3→32; bốn tầng 32, 64, 128, 256 kênh; tầng 2–4 giảm kích thước bằng conv stride 2 (64 → 32 → 16 → 8); global average pooling → FC 256→52. Dùng GAP thay FC 8192→256 để tham số nằm ở phần conv, là phần A4 muốn so.

| Bản | Mỗi tầng | Số conv 3×3 | Tham số | RF cuối |
|---|---|---:|---:|---:|
| A4-plain-nông (`a4pn`) | 1 conv + BN + ReLU | 5 | 411.540 | 19 |
| A4-plain-sâu (`a4ps`) | 2 conv + BN + ReLU | 9 | 1.195.860 | 49 |
| A4-res-sâu (`a4rs`) | 1 basic block: 2 conv, cộng nhánh tắt | 9 | 1.239.764 | 49 |

plain-nông và plain-sâu chỉ khác độ sâu; plain-sâu và res-sâu chỉ khác kết nối tắt.

**Bảng từng lớp của A4-plain-sâu** (mọi conv 3×3 P = 1, `bias=False`, có BN ngay sau):

| # | Lớp | Đầu ra | Tham số (conv + BN) | RF | j |
|---|---|---|---:|---:|---:|
| 1 | Stem conv 3→32, s1 | 32×64×64 | 864 + 64 | 3 | 1 |
| 2 | Tầng 1, conv 32→32, s1 | 32×64×64 | 9.216 + 64 | 5 | 1 |
| 3 | Tầng 1, conv 32→32, s1 | 32×64×64 | 9.216 + 64 | 7 | 1 |
| 4 | Tầng 2, conv 32→64, **s2** | 64×32×32 | 18.432 + 128 | 9 | 2 |
| 5 | Tầng 2, conv 64→64, s1 | 64×32×32 | 36.864 + 128 | 13 | 2 |
| 6 | Tầng 3, conv 64→128, **s2** | 128×16×16 | 73.728 + 256 | 17 | 4 |
| 7 | Tầng 3, conv 128→128, s1 | 128×16×16 | 147.456 + 256 | 25 | 4 |
| 8 | Tầng 4, conv 128→256, **s2** | 256×8×8 | 294.912 + 512 | 33 | 8 |
| 9 | Tầng 4, conv 256→256, s1 | 256×8×8 | 589.824 + 512 | 49 | 8 |
| 10 | Global average pooling | 256 | 0 | | |
| 11 | FC 256→52 | 52 | 13.364 | | |
| | **Tổng** | | **1.195.860** | | |

- Conv stride 2: (64 + 2 − 3)/2 + 1 = 32,5, lấy phần nguyên 32.
- GAP lấy trung bình 8×8 giá trị mỗi kênh, không có tham số. FC cuối chỉ còn 13.364 tham số, thay cho 2.110.772 ở A2. 98,7% tham số nằm ở các conv.
- **A4-plain-nông** giữ conv đầu mỗi tầng (lớp 1, 2, 4, 6, 8): 397.152 (conv) + 1.024 (BN) + 13.364 (FC) = 411.540. RF: 3 → 5 → 7 → 11 → 19.
- **A4-res-sâu:** mỗi block y = ReLU(BN(conv(ReLU(BN(conv(x))))) + tắt(x)). Tầng 1 giữ nguyên x. Tầng 2–4 đổi số kênh và stride, nên nhánh tắt là conv 1×1 stride 2 + BN (phương án B của He và cộng sự 2016): 2.176 + 8.448 + 33.280 = 43.904 tham số, tức 3,7% so với plain-sâu.
- **Ý tưởng của kết nối tắt:** nếu một block chỉ cần "gần như không làm gì", hai conv của nó chỉ cần ra gần 0. Mạng trơn thì phải tự học hàm đồng nhất bằng conv, khó hơn.
- **Số phép nhân-cộng mỗi ảnh** (tham số conv × số vị trí đầu ra): A2 ≈ 157 triệu, plain-nông ≈ 98 triệu, plain-sâu ≈ 249 triệu, res-sâu ≈ 255 triệu.

**Dự đoán ghi trước khi chạy:** ở độ sâu 9 conv có BN có thể **chưa thấy suy biến**. Bài ResNet thấy suy biến ở mạng sâu hơn nhiều (20 so với 56 lớp trên CIFAR-10).

Cấu hình train như A3-a: Adam 1e-3, tăng cường `a3`, không dropout. Vì cùng tăng cường và không dropout, `train_loss` trong log so được giữa 3 bản.

| Bản | Val macro-F1 | Val acc | Val loss nhỏ nhất | Train acc sạch | Khoảng cách acc sạch |
|---|---|---|---|---|---|
| A3-a (để so) | 0,6825 ± 0,0360 | 0,789 | 1,091 | 0,9945 | 0,205 |
| A4-plain-nông | 0,5175 ± 0,0182 | 0,684 | 1,379 | 0,9539 | 0,270 |
| A4-plain-sâu | 0,6605 ± 0,0244 | 0,838 | 0,610 | 0,9963 | 0,159 |
| A4-res-sâu | 0,6517 ± 0,0139 | 0,814 | 0,798 | 0,9927 | 0,179 |

**Train loss theo epoch** (trung bình 3 seed):

| Bản | e1 | e2 | e3 | e5 | e10 | e20 | e30 |
|---|---|---|---|---|---|---|---|
| A4-plain-nông | 2,511 | 1,740 | 1,425 | 1,072 | 0,635 | 0,305 | 0,174 |
| A4-plain-sâu | 2,399 | 1,525 | 1,157 | 0,727 | 0,278 | 0,053 | 0,029 |
| A4-res-sâu | 2,183 | 1,351 | 1,042 | 0,682 | 0,301 | 0,072 | 0,029 |

![Hình 3](hinh/h3_a4.png)

*Hình 3. A4: mạng sâu (cam, xanh lá) có train loss thấp hơn mạng nông (xanh dương) ở mọi epoch, tức không có suy biến.*

**Trả lời câu hỏi A4:**
- **Không thấy suy biến ở độ sâu này, đúng như dự đoán.** Mạng trơn sâu có train loss thấp hơn mạng trơn nông ở cả 30 epoch (0,029 so với 0,174 ở e30), train acc sạch 0,996 so với 0,954. Ở 33 conv thì có suy biến (mục 4.9).
- Không có suy biến nên kết nối tắt không có gì để sửa: ở e30 train loss của res-sâu và plain-sâu bằng nhau. Kết nối tắt chỉ giúp **hội tụ nhanh hơn ở vài epoch đầu** (e1–e3: 2,18 / 1,35 / 1,04 so với 2,40 / 1,53 / 1,16).
- Trên val, plain-sâu và res-sâu hoà (chênh 0,009).
- Plain-nông thiếu khớp (train acc sạch 0,954). Nó khác plain-sâu ở cả độ sâu, số tham số và RF (19 so với 49), nên không tách được yếu tố nào gây ra.

**Chọn A4-res-sâu làm nền cho A5.** A3-a, plain-sâu và res-sâu hoà nhau trên val; res-sâu có độ lệch chuẩn nhỏ nhất (0,0139). So với A3-a, res-sâu còn có val acc cao hơn (0,814 so với 0,789), val loss nhỏ nhất thấp hơn (0,80 so với 1,09), và dùng một nửa số tham số.

### 4.7. A5: optimizer và lịch lr

Nền: A4-res-sâu. Bước 1 đổi optimizer, bước 2 đổi lịch lr cho optimizer thắng.

**Bước 1, optimizer** (val, 35 lớp):

| Bản | Seed 0 / 1 / 2 | Val macro-F1 | Train loss e10 / e30 |
|---|---|---|---|
| **Adam 1e-3** (= A4-res-sâu) | 0,6556 / 0,6362 / 0,6632 | **0,6517 ± 0,0139** | 0,301 / 0,029 |
| SGD 0,01, momentum 0,9 | 0,5524 / 0,5780 / 0,5720 | 0,5675 ± 0,0134 | 0,574 / 0,101 |
| Adam 5e-4 | 0,6323 / 0,6503 / 0,6641 | 0,6489 ± 0,0159 | 0,351 / 0,038 |
| AdamW 1e-3, wd 0,01 | 0,6992 / 0,6133 / 0,6579 | 0,6568 ± 0,0430 | 0,303 / 0,028 |

- AdamW dùng wd 0,01 (mặc định của `torch.optim.AdamW`). Với wd 0, AdamW giống hệt Adam, vì AdamW chỉ khác Adam ở chỗ trừ weight decay tách khỏi gradient (Loshchilov và Hutter 2019).
- **Áp quy tắc: Adam 1e-3 thắng.** AdamW, Adam 1e-3, Adam 5e-4 hoà; Adam 1e-3 có độ lệch chuẩn nhỏ nhất. SGD thua rõ (kém 0,084, gấp 6 lần độ lệch chuẩn).
- **SGD lr 0,01 học chậm hơn hẳn,** chưa xong ở 30 epoch (train loss e30 0,101, các bản Adam khoảng 0,03; epoch tốt nhất 25, 29, 30). Slide bài 5 nói SGD + momentum có thể tốt hơn Adam nhưng phải chỉnh lr và có lịch giảm lr. Ở đây chỉ thử một mức lr, lr không đổi. Kết luận được: "SGD lr 0,01, lr không đổi, 30 epoch thì kém Adam", chưa phải "SGD kém Adam".
- **Adam 5e-4 so với 1e-3:** train loss giảm chậm hơn, đúng với "lr nhỏ thì giảm chậm" (giáo trình 4.5). Val thì hoà.
- **Mức nhiễu của phép đo.** AdamW với wd 0,01 cho train loss giống Adam đến 3 chữ số: mỗi bước trọng số chỉ nhân (1 − lr·wd) = 1 − 1e-5, sau 1320 bước chỉ co khoảng 1,3%. Vậy mà val macro-F1 từng seed lệch Adam +0,044 / −0,023 / −0,005. Một thay đổi rất nhỏ cũng làm F1 ở epoch tốt nhất dao động khoảng ±0,04. **Các mức chênh dưới khoảng 0,04 giữa các cấu hình (A3, A4, A5) phần lớn nằm trong mức nhiễu này.**

**Bước 2, lịch lr với Adam 1e-3:**

| Lịch lr | Val macro-F1 | Dao động val F1 ở e21–30 | Val F1 trung bình e26–30 |
|---|---|---|---|
| **none** (lr không đổi) | **0,6517 ± 0,0139** | 0,0388 | 0,609 |
| step (×0,1 ở e16 và e23) | 0,6089 ± 0,0158 | 0,0058 | 0,602 |
| cosine | 0,6316 ± 0,0232 | 0,0138 | 0,625 |
| linear | 0,6444 ± 0,0215 | 0,0196 | 0,629 |

"Dao động" là độ lệch chuẩn của val macro-F1 qua 10 epoch cuối trong một lần chạy, trung bình 3 seed.

![Hình 4](hinh/h4_a5_lich_lr.png)

*Hình 4. A5: lr theo epoch, train loss và val macro-F1 của 4 lịch lr.*

- **Áp quy tắc: lr không đổi thắng.** Linear và cosine kém trong mức độ lệch chuẩn nên hoà; `none` có độ lệch chuẩn nhỏ nhất. Step thua rõ (kém 0,043).
- **Giảm lr làm val ổn định hẳn:** dao động giảm từ 0,039 xuống 0,006–0,020, đúng với "lr lớn thì dao động" (giáo trình 4.5).
- **Step giảm quá sớm.** Ở e15 train loss còn 0,146. Lr 1e-4 làm train loss giảm ngay nhưng val dừng ở khoảng 0,60; từ e23, lr 1e-5 gần như không học nữa.
- **Hai cách đo cho thứ hạng khác nhau.** Theo F1 lớn nhất qua 30 epoch (quy tắc đã đặt), `none` đứng đầu. Theo trung bình 5 epoch cuối, linear (0,629) và cosine (0,625) hơn `none` (0,609). Lấy giá trị lớn nhất của một đường dao động mạnh thì được lợi khi chọn, nhưng giá trị đó khó lặp lại. Vẫn theo quy tắc đã đặt trước, không đổi cách đo sau khi thấy kết quả.

**Cấu hình chốt sau A5:** trùng A4-res-sâu (Adam 1e-3, lr không đổi, wd 0).

### 4.8. A7: ensemble

Lấy trung bình xác suất softmax của các mạng, rồi chọn lớp lớn nhất (giáo trình 4.9). Code `src/ensemble.py`. Thành viên chốt trước khi chạy, để không chọn thành viên theo val rồi lại chấm trên val:
- **A7-seed:** 3 seed của A4-res-sâu. Ra một số.
- **A7-kiến trúc:** với mỗi seed s, ghép A3-a (`a2`), A4-plain-sâu, A4-res-sâu cùng seed s (ba kiến trúc có val trung bình cao nhất). Ra 3 số.

| Ensemble | Val macro-F1 (35 lớp) | Tham số | ms mỗi ảnh (MPS) |
|---|---|---:|---|
| A7-seed | 0,6734 | 3.719.292 | 3,35 (mạng đơn 1,11–1,13) |
| A7-kiến trúc | **0,6954 ± 0,0287** | 4.833.852 | 2,41–2,91 |

- Trên val, ensemble hơn trung bình các thành viên 0,018–0,039 ở cả 4 ensemble.
- **Cái giá:** phải train và chạy 3 mạng. A7-seed gấp đúng 3 lần A4-res-sâu về số tham số và thời gian suy diễn (3.719.292 tham số; 3,35 ms so với 1,11–1,13 ms mỗi ảnh). A7-kiến trúc bằng tổng ba mạng thành viên: 4.833.852 tham số, gấp 3,9 lần A4-res-sâu.
- **Số tham số không quyết định tốc độ.** A2 (2,4 triệu tham số) chạy 0,56–0,78 ms mỗi ảnh, nhanh hơn A4-res-sâu (1,24 triệu, 0,89–1,15 ms). A4 tốn nhiều phép nhân-cộng hơn (255 triệu so với 157 triệu), vì conv chạy trên bản đồ đặc trưng lớn.

### 4.9. Làm thêm sau khi chấm test: khởi tạo, hàm kích hoạt, mạng rất sâu, cách chia khác

Phần này làm ngày 2026-11-30, sau khi đã chấm test cho cấu hình chốt (mục 7.1).
- **Quy tắc đặt trước khi chạy:**
  - Mọi bản xuất phát từ A4-res-sâu và chỉ đổi một yếu tố.
  - Phần khởi tạo, hàm kích hoạt và mạng rất sâu **chỉ báo trên val**. Bản nào thắng trên val cũng không thay cấu hình đã chốt. Lý do: nếu đổi bây giờ thì việc chọn đã diễn ra sau khi thấy test.
  - Phần đổi cách chia chấm test của chính mỗi cách chia mới, một lần. Kết quả đó không dùng để chọn gì.
- Dự đoán cho từng phần được ghi lại trước khi chạy, rồi đối chiếu với kết quả ở dưới.

**Khởi tạo** (`src/models/khoi_tao.py`; giáo trình 4.3, trang 58–62). Bốn cách, áp cho mọi conv và FC:
- mặc định của PyTorch, `kaiming_uniform_(a=√5)`, tức var(w) = 1/(3·N_in);
- He: var(w) = 2/N_in;
- Xavier: var(w) = 2/(N_in + N_out);
- Gaussian với độ lệch chuẩn 0,01.

Trước khi train, cho một batch 128 ảnh train qua mạng và lan truyền ngược một lần (`src/kiem_khoi_tao.py`):

| Mạng | Khởi tạo | Std đầu ra conv: đầu → giữa → cuối | ‖grad‖ conv đầu |
|---|---|---|---|
| A1 (không BN) | mặc định | 0,49 → 0,030 → 0,021 | 1,5·10⁻³ |
| A1 | He | 1,37 → 1,82 → 1,78 | 2,29 |
| A1 | N(0; 0,01) | 0,050 → 2,8·10⁻⁵ → 6,5·10⁻⁶ | 5,7·10⁻⁶ |
| A4-res-sâu (BN) | mặc định | 0,48 → 0,57 → 0,57 | 0,27 |
| A4-res-sâu | He | 1,45 → 1,37 → 1,42 | 0,35 |
| A4-res-sâu | N(0; 0,01) | 0,053 → 0,23 → 0,11 | 0,96 |

- **Không có BN:** N(0; 0,01) làm tín hiệu nhỏ đi khoảng 10 lần qua mỗi lớp, và gradient ở conv đầu gần như bằng 0. Đúng như giáo trình 4.3.2: trọng số quá nhỏ thì phương sai giảm dần qua từng lớp. He giữ được std quanh 1,4–1,8, đúng mục đích của nó.
- **Có BN:** mọi cách khởi tạo đều cho gradient cỡ 0,3–1. BN chia lại cho độ lệch chuẩn của batch ngay sau mỗi conv.

**Kết quả train, khởi tạo và hàm kích hoạt** (val macro-F1, 35 lớp, 3 seed):

| Bản | Val macro-F1 | Chênh so với mặc định | Train loss e5 / e30 |
|---|---|---|---|
| A4-res-sâu (mặc định, ReLU) | 0,6517 ± 0,0139 | — | 0,682 / 0,029 |
| Khởi tạo He | 0,6305 ± 0,0192 | −0,021 | 0,586 / 0,031 |
| Khởi tạo Xavier | 0,6643 ± 0,0304 | +0,013 | 0,586 / 0,029 |
| Khởi tạo N(0; 0,01) | 0,6049 ± 0,0143 | −0,047 | 0,998 / 0,056 |
| LeakyReLU 0,01 | 0,6683 ± 0,0190 | +0,017 | 0,686 / 0,034 |
| Swish (SiLU) | 0,6970 ± 0,0341 | +0,045 | 0,676 / 0,030 |

- **He và Xavier hoà với mặc định**, đúng như dự đoán: có BN thì cỡ trọng số ban đầu không quan trọng mấy.
- **N(0; 0,01) vẫn train được**, khác hẳn A1 không có BN, **nhưng kém 0,047 và học chậm hơn**: train loss ở e5 là 0,998, ba bản kia 0,59–0,68. Mức kém này lớn hơn độ lệch chuẩn của cả hai bên. Vậy BN giảm mạnh ảnh hưởng của khởi tạo nhưng không xoá hết. Vì sao vẫn chậm thì chưa đo. Có thể do lớp FC cuối và nhánh tắt, là những chỗ không có BN đứng ngay sau.
- **LeakyReLU hoà với ReLU** (chênh 0,017, nhỏ hơn độ lệch chuẩn). Với độ dốc 0,01 ở phần âm, nó gần như là ReLU.
- **Swish hơn ReLU 0,045**, lớn hơn độ lệch chuẩn của cả hai bên. Theo quy tắc chọn thì Swish thắng trên val. Nhưng seed 2 chỉ đạt 0,658, ngang ReLU, nên 3 seed chưa đủ để chắc. Dự đoán "Swish hoà" là sai.

**Mạng rất sâu.** Giữ 4 tầng 32–256 kênh, đổi số block mỗi tầng thành (3, 4, 6, 3) như ResNet-34 (He 2016, Bảng 1). Tổng là 1 + 2·16 = 33 conv 3×3.
- A4-plain-rất-sâu không có nhánh tắt: 5.293.396 tham số. Tính tay: 1.195.860 của plain-sâu cộng 4.097.536 của 11 block thêm.
- A4-res-rất-sâu có nhánh tắt: 5.337.300 tham số.

"Train sạch" là chấm lại train bằng `best.pt` ở chế độ eval, không tăng cường.

| Mạng | Conv | Tham số | Val macro-F1 | Train loss e20 / e30 | Train sạch loss | Train sạch acc |
|---|---|---:|---|---|---|---|
| A4-plain-sâu | 9 | 1.195.860 | 0,6605 ± 0,0244 | 0,053 / 0,029 | 0,015 | 0,9963 |
| **A4-plain-rất-sâu** | 33 | 5.293.396 | 0,7272 ± 0,1011 | **0,299 / 0,122** | **0,094** | **0,9736** |
| A4-res-sâu | 9 | 1.239.764 | 0,6517 ± 0,0139 | 0,072 / 0,029 | 0,031 | 0,9927 |
| A4-res-rất-sâu | 33 | 5.337.300 | **0,7367 ± 0,0384** | 0,062 / 0,043 | 0,037 | 0,9894 |

![Hình 5](hinh/h9_a4_rat_sau.png)

*Hình 5. Mạng 33 conv so với mạng 9 conv. Mạng trơn 33 conv (cam) có train loss cao hơn hẳn ở mọi epoch; mạng có kết nối tắt 33 conv (vàng) thì không.*

- **Có suy biến ở mạng trơn 33 conv.** Mạng này khớp train kém hơn mạng trơn 9 conv ở mọi epoch: train sạch loss gấp 6 lần, acc thấp hơn 2,3 điểm. Đây là điều bài ResNet thấy trên ImageNet (Bảng 2, Hình 4). Mạng 9 conv ở mục 4.6 chưa đủ sâu để thấy hiện tượng này.
- **Kết nối tắt bỏ được suy biến.** Mạng có kết nối tắt 33 conv có train loss gần bằng mạng 9 conv (train sạch loss 0,037 so với 0,031). Mạng trơn 33 conv còn dao động giữa các seed hơn hẳn: val có độ lệch chuẩn 0,10, mạng có kết nối tắt chỉ 0,038.
- **Nhưng trên val, cả hai mạng 33 conv đều tốt hơn mạng 9 conv.** Mạng có kết nối tắt hơn 0,085, gấp hơn 2 lần độ lệch chuẩn. Mạng trơn hơn 0,067, nhưng độ lệch chuẩn tới 0,10 nên theo quy tắc là hoà.
  - Khác ImageNet ở chỗ: ở đây mạng 9 conv đã khớp train gần hết (99,3–99,6%), mà val chỉ khoảng 0,65. Thứ giới hạn val là overfitting, không phải khả năng khớp train. Nên một mạng khớp train kém hơn một chút vẫn có thể tổng quát tốt hơn.
  - Vì sao mạng sâu tổng quát tốt hơn thì chưa đo. Có thể do vùng nhìn rộng hơn, hoặc do nhiễu của BN qua 33 lớp. Đây là giả thuyết.
- Epoch tốt nhất của mạng trơn 33 conv là 29 ở cả 3 seed, và val F1 còn tăng đến cuối. **30 epoch chưa đủ cho mạng này.**
- **Ảnh hưởng tới cấu hình đã chốt.** Nếu thử mạng rất sâu trước khi chốt, mạng có kết nối tắt 33 conv đã được chọn (val 0,737 so với 0,652). Theo quy tắc ở đầu mục, không đổi cấu hình đã chốt và không chấm test cho mạng này (mục 12.2).

**Đổi cách chia tập.** Chạy lại thuật toán chia theo nhóm frame (mục 3.3) với seed chia 1 và 2 (`src/data/make_manifest_chia.py`). Kiểm thuật toán: chạy seed 0 trên nhãn gốc thì ra đúng split đang dùng, trùng 3191/3191 ảnh. Train A4-res-sâu 3 seed trên mỗi cách chia, rồi chấm test của chính cách chia đó.

| Cách chia | Ảnh cùng tập với chia 0 | Lớp val / test | Val macro-F1 | Test macro-F1 | Val − test |
|---|---|---|---|---|---|
| Chia 0 (đang dùng) | 100% | 35 / 41 | 0,6517 ± 0,0139 | 0,4969 ± 0,0306 | 0,155 |
| Chia 1 | 77,3% | 35 / 41 | 0,5846 ± 0,0140 | 0,5221 ± 0,0142 | 0,063 |
| Chia 2 | 75,6% | 36 / 40 | 0,6299 ± 0,0104 | 0,5161 ± 0,0253 | 0,114 |

- **Điểm test ổn định giữa các cách chia, ngược với dự đoán.** Trung bình test của 3 cách chia nằm trong khoảng 0,497–0,522. Độ lệch chuẩn giữa 3 cách chia là 0,013, không lớn hơn độ lệch chuẩn giữa các seed (0,014–0,031). Cách chia đang dùng cho test thấp nhất, nhưng chỉ thấp hơn khoảng 0,02.
- **Val dao động theo cách chia nhiều hơn test** (0,585–0,652), nên khoảng cách val − test thay đổi từ 0,06 đến 0,15. Khoảng cách 0,155 ở cách chia đang dùng một phần do val của nó dễ hơn. Phần còn lại, ít nhất 0,06, có ở mọi cách chia.
- Vậy con số test macro-F1 khoảng 0,50 của mạng chốt không phải may rủi của một bộ test. Con số val cụ thể thì phụ thuộc cách chia nhiều hơn.

![Hình 6](hinh/h14_lam_them.png)

*Hình 6. Trái: các bản làm thêm trên A4-res-sâu, val macro-F1 (35 lớp); đường chấm là bản mặc định. Phải: ba cách chia tập; test của chia 0 và chia 1 tính trên 41 lớp, chia 2 trên 40 lớp. Thanh sai số là ± một độ lệch chuẩn qua 3 seed.*

### 4.10. B0: YOLOv8s train từ đầu, cấu hình

| Thứ | Giá trị |
|---|---|
| Mạng | `YOLO("yolov8s.yaml")`, khởi tạo ngẫu nhiên, `pretrained=False`. 11.155.724 tham số, 28,8 GFLOPs, 52 lớp |
| Ảnh | `imgsz=960`, `fliplr=0` |
| Optimizer | SGD lr0 0,01, momentum 0,937, ghi cố định (không để `auto`, vì `auto` tự đổi optimizer theo số bước) |
| Batch, epoch | 16 (nbs 64), 100 epoch, `close_mosaic=10`, các tham số khác mặc định của Ultralytics 8.4.191 |
| Máy | Kaggle, Tesla T4. Chép dữ liệu sang `/tmp` trước khi train |
| Chọn checkpoint | `best.pt` = epoch có val mAP50-95 cao nhất |
| Code | `src/yolo/b0_train.py` |

- **Vì sao chọn `imgsz=960`:** ở 640, trung vị cạnh ngắn của box chỉ 17,7 px và 9,7% box có cạnh ngắn dưới 8 px, nhỏ hơn bước lưới nhỏ nhất của YOLOv8 (8 px). Ở 960 còn 0,9%, chi phí tăng 2,25 lần thay vì 4 lần như 1280.
- **Không tải trọng số:** trên GPU CUDA, hàm `check_amp` của Ultralytics 8.4.191 tải `yolo26n.pt` (trọng số đã học trước) để so fp16 với fp32. Script thay hàm này bằng `lambda model: True`: AMP vẫn bật và không tải file `.pt` nào.
- **Thời gian:** 1,59–1,77 giờ mỗi seed (khoảng 60 giây mỗi epoch). Lần đo thử đọc ảnh thẳng từ `/kaggle/input` mất 214 giây mỗi epoch; chép dữ liệu sang `/tmp` nhanh hơn 3,5 lần (suy luận, chưa đo hai cách trên cùng máy).

---

## 5. Thiết kế hệ thống

### 5.1. Luồng xử lý tổng quát

![Hình 7](hinh/h10_luong_xu_ly.png)

*Hình 7. Luồng xử lý. Hai hướng dùng chung một cách chia tập. Mỗi hướng chọn cấu hình trên val và chấm test một lần. Demo ghép bộ phát hiện của hướng B với mạng phân loại của hướng A.*

1. **Dữ liệu:**
   - Bản gốc `archive` không sửa.
   - Mọi sửa nhãn làm trên bản copy (mục 3.2).
   - Chia theo nhóm frame một lần, cả hai hướng dùng chung (mục 3.3).
2. **Hướng A:**
   - Cắt ảnh quanh mỗi box, ghi vào `manifest.csv` (mục 3.4).
   - Train các bậc A0 → A7, chọn trên val (chương 4).
   - Chấm test một lần cho danh sách đã chốt trước (mục 7.1), rồi phân tích lỗi (mục 7.3–7.5).
3. **Hướng B:** train YOLOv8s từ đầu trên Kaggle (mục 4.10), chấm test một lần (mục 7.2).
4. **Demo:** ghép hai hướng thành hệ hai giai đoạn (mục 5.3). Demo chỉ để minh hoạ, không có số liệu đo.

### 5.2. Các chức năng chính

| Chức năng | File | Mô tả |
|---|---|---|
| Làm sạch và chia dữ liệu | `du_lieu/scripts/` | Sửa nhãn, tìm nhóm frame, chia train/val/test theo nhóm |
| Cắt ảnh | `src/data/make_crops.py` | Cắt vuông 1,2 × cạnh dài box, ghi `manifest.csv`, tính mean/std trên train |
| Định nghĩa mạng | `src/models/` | A0–A4, khởi tạo, hàm kích hoạt |
| Đếm tham số | `src/summary.py` | Kích thước đầu ra và số tham số từng lớp, để kiểm bảng tính tay |
| Train | `src/train.py` | Một lần chạy: optimizer, lịch lr, tăng cường, seed. Lưu `best.pt` theo val macro-F1, ghi một dòng vào `ket_qua.csv` |
| Đánh giá | `src/evaluate.py` | Macro-F1, recall từng lớp, confusion matrix. Chấm test phải thêm `--cham-test` |
| Ensemble | `src/ensemble.py` | Trung bình softmax của nhiều mạng |
| Phân tích test | `src/phan_tich_test.py`, `src/ood_nen.py` | Cặp nhầm, cỡ box, vùng nền ngoài phân phối |
| YOLO B0 | `src/yolo/b0_train.py` | Script chạy trên Kaggle, train từ `yolov8s.yaml`, chấm test một lần |
| Hình báo cáo | `src/ve_hinh_bao_cao.py` | Vẽ mọi hình từ log và `ket_qua.csv` |
| Giao diện demo | `demo/app.py` | Streamlit: camera, ảnh/video, kết quả (mục 5.3) |

### 5.3. Giao diện demo

Code ở `demo/app.py`, chạy bằng Streamlit. Demo ghép hai hướng thành một **hệ hai giai đoạn**:
1. **Giai đoạn 1:** B0 (`best.pt` của seed 0) tìm vị trí biển trên khung hình, ở `imgsz=960`, ngưỡng độ tin cậy chỉnh được.
2. **Giai đoạn 2:** mỗi box được cắt bằng đúng hàm `crop_box()` lúc tạo dữ liệu, đưa về 64×64, chuẩn hoá bằng mean/std của train, rồi A4-res-sâu phân loại 52 lớp.
   - Có thể chọn một mạng (seed 0), hoặc A7-seed (trung bình softmax 3 seed).
   - Đã kiểm: chạy phần phân loại của demo trên 1630 ảnh cắt test cho accuracy 0,5933, trùng với `src.evaluate` của seed 0. A7-seed cho 0,634, trùng mục 7.1. Vậy demo xử lý ảnh y như lúc chấm.

| Tab | Làm gì |
|---|---|
| Ảnh | Tải ảnh lên, hoặc chọn một ảnh test. Với ảnh test có thể chạy giai đoạn 2 trên **box thật**, đúng cách hướng A được chấm, và so với nhãn thật: box đỏ là đoán sai |
| Video | Chạy hai giai đoạn trên từng khung của một video camera hành trình |
| Camera realtime | Đọc camera của máy bằng OpenCV, chạy hai giai đoạn trên từng khung, hiện số khung mỗi giây |
| Kết quả | Bảng macro-F1 của các bậc A0 → A7 (đọc thẳng từ `ket_qua.csv`) và các hình chính của báo cáo |

**Giới hạn của demo:**
- Hệ hai giai đoạn này **chưa được chấm trên test**, nên demo không cho con số nào về hệ ghép. Mọi con số của đề tài nằm ở chương 7.
- Trên test, B0 có recall 0,40 (mục 7.2). Với camera hướng vào biển thật hoặc ảnh trên màn hình, cảnh khác hẳn dữ liệu train (một camera ở TP.HCM), nên dự kiến sót nhiều hơn.
- Mạng phân loại vẫn gán vùng không phải biển vào một loại biển (mục 7.5). Vì vậy box sai của B0 vẫn nhận được một nhãn biển.

---

## 6. Cài đặt hệ thống

### 6.1. Hình thức triển khai

Code viết thành các module Python trong `src/`, chạy bằng `python -m src.<tên>`, không dùng notebook. Lý do:
- Mỗi lần train là một lệnh có đủ tham số.
- Lệnh đó tự ghi một dòng vào `ket_qua/ket_qua.csv`, kèm seed, md5 nhãn và số tham số.
- Nhờ vậy, chạy lại một kết quả bất kỳ chỉ cần chép lại đúng lệnh (chương 10).

Riêng B0 chạy trên Kaggle: dán `src/yolo/b0_train.py` vào notebook rồi chọn Save & Run All.

### 6.2. Cấu trúc thư mục

```
├── src/                   code: dữ liệu, mạng, train, đánh giá, vẽ hình
│   ├── data/              cắt ảnh, dataset, tăng cường, các cách chia khác
│   ├── models/            A0–A4, khởi tạo trọng số
│   └── yolo/              script B0 cho Kaggle
├── demo/app.py            giao diện Streamlit
├── du_lieu/               script chia tập, danh sách chia, log, mean/std
├── ket_qua/               ket_qua.csv (mỗi lần chạy một dòng), bảng tham số, số liệu B0
├── bao_cao/               báo cáo và hình
└── data/                  ảnh, ảnh cắt, trọng số (không đưa vào git)
```

Ảnh và trọng số không đưa vào git. Dataset đã sửa nhãn đặt ở Kaggle (Phụ lục B).

### 6.3. Môi trường và thư viện

| | Mạng phân loại, demo | B0 |
|---|---|---|
| Máy | MacBook M2, GPU qua MPS | Kaggle, Tesla T4 |
| Python, PyTorch | Python 3.14.7, PyTorch 2.14.1, torchvision 0.29.1 | torch 2.11.0+cu130 |
| Thư viện khác | NumPy, Pillow, Matplotlib; Streamlit 1.68.0, OpenCV 5.0.0 cho demo | Ultralytics 8.4.191 |

---

## 7. Kết quả trên test và phân tích

Chương này không chọn hay đổi cấu hình nào. Mục 7.1 và 7.2 là các con số chấm test một lần, cho danh sách cấu hình đã chốt trước khi chấm. Mục 7.3–7.5 đọc lại dự đoán của các mạng đó.

### 7.1. Hướng A: kết quả trên test

Chấm test một lần ngày 2026-11-23, theo danh sách đã chốt trước. Macro-F1 trên **41 lớp** có ở test.

| Bậc | Tham số | Val macro-F1 (35 lớp) | **Test macro-F1 (41 lớp)** | Từng seed (test) | Test acc |
|---|---:|---|---|---|---|
| A0 LeNet | 342.056 | 0,6087 ± 0,0310 | 0,4341 ± 0,0094 | 0,4304 / 0,4270 / 0,4448 | 0,563 |
| A1 VGG | 2.397.780 | 0,5799 ± 0,0263 | 0,4429 ± 0,0061 | 0,4399 / 0,4390 / 0,4499 | 0,577 |
| A2 VGG + BN | 2.398.228 | 0,6044 ± 0,0141 | 0,4667 ± 0,0408 | 0,4920 / 0,4885 / 0,4196 | 0,616 |
| A3-a (+ tăng cường) | 2.398.228 | 0,6825 ± 0,0360 | 0,4972 ± 0,0505 | 0,4404 / 0,5372 / 0,5139 | 0,605 |
| A4-res-sâu (= A5) | 1.239.764 | 0,6517 ± 0,0139 | 0,4969 ± 0,0306 | 0,4625 / 0,5211 / 0,5072 | 0,621 |
| A7-seed | 3.719.292 | 0,6734 | 0,5190 | | 0,634 |
| **A7-kiến trúc** | 4.833.852 | 0,6954 ± 0,0287 | **0,5439 ± 0,0437** | 0,4935 / 0,5716 / 0,5666 | 0,667 |

![Hình 8](hinh/h5_val_test.png)

*Hình 8. Val (35 lớp) và test (41 lớp) macro-F1. Thanh sai số là ± một độ lệch chuẩn qua 3 seed.*

![Hình 9](hinh/h11_tham_so_f1.png)

*Hình 9. Số tham số và test macro-F1. A4-res-sâu chỉ có khoảng một nửa số tham số của A3-a mà điểm test bằng nhau (0,497). Nhiều tham số hơn không đồng nghĩa với tốt hơn.*

- **Thứ tự trên test gần như theo đúng thứ tự xây mạng:** A0 < A1 < A2 < A3-a ≈ A4 < A7. Mỗi bậc liền kề hơn nhau dưới hoặc cỡ một độ lệch chuẩn, nhưng từ A0 đến A7-kiến trúc tăng 0,11.
- Trên val A1 kém A0, trên test A1 nhỉnh hơn 0,009: coi là hoà ở cả hai tập.
- **Ensemble trên test:** A7-kiến trúc hơn trung bình các thành viên ở cả 3 seed, nhưng **chỉ hơn thành viên tốt nhất ở seed 1**. Ở seed 0 và 2, A4-plain-sâu một mình cao hơn (0,5291, 0,5770). Câu đúng là "ensemble hơn trung bình các thành viên", không phải "hơn mọi thành viên".
- **Test thấp hơn val 0,14–0,19 ở mọi mạng.** Hai lý do đã đo:
  1. **6 lớp có ở test mà không có ở val** (11, 20, 33, 38, 43, 50; 182 ảnh cắt). F1 trên 6 lớp này khoảng 0,37–0,39, trên 35 lớp còn lại 0,48–0,52 (A2, A3-a, A4-res-sâu).
  2. **Trên cùng 35 lớp, test vẫn thấp hơn val khoảng 0,13** (A4-res-sâu: 0,516 so với 0,652). Test là các nhóm frame khác val. Thêm nữa, F1 val được chọn ở đỉnh của một đường dao động nên lạc quan (đã dự đoán ở A5).
- Test loss: A0, A1 là 4,1–5,5; A4-res-sâu 1,7–2,5. A0, A1 sai mà rất tự tin.

### 7.2. B0: kết quả 3 seed

| Seed | Epoch tốt nhất | Val mAP50 | Val mAP50-95 | Test mAP50 | **Test mAP50-95** | Test P | Test R |
|---|---|---|---|---|---|---|---|
| 0 | 74 | 0,6455 | 0,4772 | 0,5027 | 0,3813 | 0,768 | 0,399 |
| 1 | 39 | 0,6128 | 0,4502 | 0,4391 | 0,3186 | 0,730 | 0,381 |
| 2 | 43 | 0,6142 | 0,4706 | 0,4628 | 0,3284 | 0,599 | 0,422 |
| **TB ± std** | | 0,624 ± 0,019 | **0,466 ± 0,014** | 0,468 ± 0,032 | **0,343 ± 0,034** | 0,699 ± 0,089 | 0,401 ± 0,020 |

Val tính trên 35 lớp, test trên 41 lớp.

![Hình 10](hinh/h8_b0.png)

*Hình 10. B0: val mAP50-95 theo epoch (trái) và cls loss của train và val (phải), 3 seed.*

- **Seed 0 tình cờ là seed tốt nhất.** Nếu chỉ chạy 1 seed thì B0 bị báo cao hơn trung bình 0,038. Đây là bằng chứng cụ thể cho quy tắc 3 seed.
- **Thứ tự 3 seed giống nhau trên val và test** (0 > 2 > 1). Độ lệch chuẩn trên test lớn hơn trên val khoảng 2,4 lần.
- **Đường cong:** val mAP50-95 lên nhanh đến epoch 10, rồi gần như không tăng từ khoảng epoch 30. Đỉnh của mỗi seed rơi vào epoch rất khác nhau (74, 39, 43), vì đỉnh chỉ là chỗ cao nhất của một đường dao động. Val cls loss thấp nhất ở epoch 64–86 rồi tăng lại, trong khi train cls loss vẫn giảm (còn khoảng 0,31 ở e100): overfitting nhẹ ở cuối.
- **Recall test chỉ 0,40:** B0 bỏ sót khoảng 60% biển. Những biển nó báo thì phần lớn đúng (precision 0,70).
- **Tái lập được:** chạy lại seed 0 ra trùng từng số ở cả 100 epoch (Ultralytics mặc định `deterministic: true`, cùng loại GPU). Khác biệt giữa các seed hoàn toàn do seed.

**AP từng lớp trên test** (trung bình 3 seed, 41 lớp):
- 2 lớp AP50 = 0 ở cả 3 seed: 20 (Cấm ô tô) và 26 (Chướng ngại vật, vòng tránh hai bên). Thêm 9, 11, 31 gần 0.
- Cao nhất (AP50-95 0,76–0,82): 35, 33, 40, 23, 36.
- AP một lớp dao động rất mạnh giữa các seed, không phụ thuộc số box: lớp 38 (89 box) là 0,62 / 0,19 / 0,53.

**B0 và mạng phân loại khó ở cùng những lớp.** Tương quan Pearson giữa AP50-95 từng lớp của B0 và recall từng lớp của A4-res-sâu (đều trung bình 3 seed, 41 lớp) là **0,80** (Spearman 0,80). Hai mạng khác hẳn nhau (phát hiện trên cả khung hình, so với phân loại ảnh cắt từ box thật) mà kém ở cùng lớp. Điều này ủng hộ kết luận ở mục 7.4: cái khó nằm ở dữ liệu. Chỉ so được thứ hạng và xu hướng, vì AP và recall là hai thước đo khác nhau.

![Hình 11](hinh/h13_b0_vs_a4.png)

*Hình 11. Mỗi điểm là một lớp có ở test (41 lớp). Trục ngang: recall của A4-res-sâu; trục dọc: AP50-95 của B0. Cả hai lấy trung bình 3 seed. Đường nét đứt là đường hồi quy tuyến tính.*

### 7.3. Thí nghiệm 5: chia theo nhóm frame so với chia ngẫu nhiên

**Cách làm.** Dựng bản R (`manifest_random.csv`) dùng đúng các ảnh cắt và nhãn của bản G, chỉ đổi cách chia:
- test = danh sách test của split gốc;
- val = 15% `train_files` chọn ngẫu nhiên theo ảnh (seed 0);
- chuẩn hoá bằng mean/std của train bản R.

Train A2 (cấu hình nền, không tăng cường) trên R, 3 seed. Bản G là 3 lần chạy A2 có sẵn. So trên lớp chung: 35 lớp ở val, 41 lớp ở test.

| | G (chia theo nhóm frame) | R (chia ngẫu nhiên từng ảnh) |
|---|---|---|
| Ảnh test có ảnh train liền số | 4,0% | 89,0% |
| Val macro-F1 (35 lớp chung) | 0,6044 ± 0,0141 | 0,9503 ± 0,0162 |
| **Test macro-F1 (41 lớp chung)** | **0,4667 ± 0,0408** | **0,9628 ± 0,0056** |
| Train acc − val acc | 0,227 | 0,025 |
| Val loss nhỏ nhất | 1,17–1,24 | 0,16–0,19 |

![Hình 12](hinh/h6_tn5.png)

*Hình 12. Thí nghiệm 5: cùng mạng, cùng nhãn, cùng cách train, chỉ khác cách chia.*

- **Chia ngẫu nhiên thổi phồng điểm test thêm khoảng 0,50 macro-F1.** Mạng không nhận biển tốt hơn: gần 90% ảnh test có frame liền kề trong train, nên mạng chỉ cần nhớ cảnh.
- **Ở bản R, overfitting không lộ ra:** khoảng cách train và val chỉ 0,025, val loss thấp. Cũng mạng đó, chia theo nhóm thì khoảng cách là 0,227. Val bị rò rỉ thì không dùng để phát hiện overfitting được.
- Con số 0,96 là điểm mà ai dùng split gốc của `archive` sẽ báo cáo.

### 7.4. Thí nghiệm 3: mạng nhầm ở đâu, vì sao

Cộng confusion matrix của 3 seed A4-res-sâu trên test (`src/phan_tich_test.py`).

![Hình 13](hinh/h7_cm_test.png)

*Hình 13. Confusion matrix trên test, cộng 3 seed, chuẩn hoá theo hàng (mỗi hàng là recall của lớp thật). Hàng là 41 lớp có ở test, cột là đủ 52 lớp. Số đỏ ở trục ngang là lớp không có ở test: mạng vẫn đoán ra các lớp này, ví dụ 13 → 48.*

**Các cặp nhầm nhiều nhất** (trung bình mỗi seed):

| Lớp thật → dự đoán | Số ảnh mỗi seed | % của lớp thật |
|---|---|---|
| 13 W.245a Đi chậm → 48 W.210 Đường sắt có rào chắn | 71,7 | 77% của 93 |
| 18 P.107 Cấm ô tô khách và tải → 34 B.8a Cấm sơ-mi rơ-moóc | 43,7 | 53% của 83 |
| 6 W.201a Ngoặt trái → 10 P.130 Cấm dừng và đỗ | 28,7 | 29% của 100 |
| 30 S.505a Xe tải → 24 P.129 Kiểm tra | 25,7 | 49% của 52 |
| 32 P.123b Cấm rẽ phải → 18 P.107 | 21,0 | 40% của 52 |
| 43 W.239b → 13 W.245a Đi chậm | 19,3 | 88% của 22 |
| 41 Tốc độ 40 → 39 Tốc độ 60 | 16,3 | 19% của 87 |

**Nhóm dễ nhầm** (cùng khung tròn đỏ, chỉ khác biểu tượng hoặc chữ số bên trong):

| Nhóm | Acc cả nhóm | Lỗi rơi vào lớp khác cùng nhóm |
|---|---|---|
| Cấm rẽ, cấm quay đầu | 0,53 | 55% |
| Cấm xe | 0,41 | 51% |
| Giới hạn tốc độ | 0,73 | 71% |
| Trái/phải 6/50 (ngoặt nguy hiểm) | 0,18 | 7% |

- Ở ba nhóm khung tròn đỏ, một nửa đến ba phần tư số lỗi là nhầm sang lớp cùng nhóm.
- **Cặp trái/phải 6/50 không nhầm sang nhau nhiều như dự đoán.** Lớp 6 sai 96%, nhưng chỉ khoảng 8/100 ảnh mỗi seed bị gán sang 50; phần lớn rơi vào lớp 10 và 48.

**Cỡ ảnh cắt không giải thích được lỗi** (độ chính xác theo cạnh dài của box trên ảnh gốc, cộng 3 seed):

| Cạnh dài | ≤ 12 px | 13–16 | 17–24 | 25–32 | 33–48 | > 48 |
|---|---|---|---|---|---|---|
| Ảnh cắt test | 71 | 114 | 285 | 236 | 347 | 577 |
| Acc | 0,700 | 0,541 | 0,664 | 0,518 | 0,645 | 0,633 |

Không có xu hướng box lớn thì đúng hơn. Giả thuyết "sai vì ảnh cắt quá nhỏ" **không được dữ liệu ủng hộ** ở mạng này.

**Lỗi bám theo cảnh quay.** Đếm số nhóm frame của các lớp nhầm nhiều:

| Lớp | Ảnh cắt train (số nhóm) | Ảnh cắt test (số nhóm) | Recall test |
|---|---|---|---|
| 13 Đi chậm | 227 (10) | 93 (2) | thấp, 77% sang lớp 48 |
| 18 P.107 | 121 (3) | 83 (1) | 0,27 |
| 6 Ngoặt trái | 41 (4) | 100 (1) | 0,04 |
| 30 S.505a Xe tải | 68 (1) | 52 (2) | 0,22 |
| 43 W.239b | 5 (1) | 22 (1) | gần 0 |
| 19 P.124d | 6 (1) | 13 (1) | 0,03 |
| 20 P.103a | 30 (1) | 22 (1) | 0,00 |

- Nhiều lớp ở test chỉ đến từ **một cảnh**, nên cả trăm ảnh cắt của lớp đó đúng hoặc sai cùng nhau. Ở train lớp đó cũng chỉ có 1–4 cảnh. **Số mẫu thật sự của một lớp gần với số cảnh hơn là số ảnh cắt.**
- Xem bằng mắt 10 ảnh mỗi loại: lớp 13 ở test chủ yếu có nền trời sáng, ở train phần lớn có nền cây tối; lớp 48 ở train luôn có nền trời với dây điện. **Giả thuyết** (từ 10 ảnh mẫu, chưa kiểm bằng thí nghiệm): mạng dùng cả màu nền quanh biển để phân lớp, tức học lối tắt.

**Gộp lại cho cả 41 lớp** (Hình 14):
- 25 lớp chỉ có 1 cảnh ở test có recall trung bình **0,42**. 16 lớp có từ 2 cảnh trở lên có **0,82**.
- Lớp 1 cảnh thường đúng hết hoặc sai hết: 10 lớp có recall dưới 0,05, 5 lớp trên 0,95. Ở 16 lớp có từ 2 cảnh, không lớp nào có recall dưới 0,05.
- Vậy điểm của một lớp phụ thuộc nhiều vào việc cảnh test có giống cảnh train hay không.

![Hình 14](hinh/h12_recall_tung_lop.png)

*Hình 14. Recall từng lớp trên test của A4-res-sâu (trung bình 3 seed), xếp tăng dần. Màu cam: lớp chỉ có 1 nhóm frame (1 cảnh) ở test.*

### 7.5. Ảnh không có biển: phép thử vùng nền

Cắt ngẫu nhiên 500 vùng vuông từ ảnh test, không chạm box nào, cỡ lấy theo phân bố cỡ ảnh cắt test thật (`src/ood_nen.py`). Đưa qua 3 mạng A4-res-sâu, đo xác suất softmax lớn nhất (MSP).

| | Seed 0 | Seed 1 | Seed 2 |
|---|---|---|---|
| Nền: MSP > 0,5 | 79,4% | 69,2% | 73,4% |
| **Nền: MSP > 0,9** | **32,2%** | **25,8%** | **23,2%** |
| Biển thật (1630 ảnh cắt test): MSP > 0,9 | 66,9% | 64,9% | 60,1% |
| AUROC của MSP (biển thật so với nền) | 0,729 | 0,760 | 0,742 |

- Mạng không có lớp "không phải biển", nên gán mọi vùng nền vào một trong 52 lớp. **Khoảng 1/4 đến 1/3 vùng nền được gán với xác suất trên 0,9.**
- Ngưỡng MSP không đủ để lọc: AUROC chỉ khoảng 0,74 (0,5 là đoán bừa, Hendrycks và Gimpel 2017). Đặt ngưỡng 0,9 thì vẫn giữ 23–32% vùng nền và bỏ mất 33–40% biển thật.
- Nền hay bị gán vào R.302a (biển xanh tròn) và I.434a (biển xanh vuông), có lẽ vì trời xanh, mảng xanh.

![Hình 15](hinh/h15_ood_msp.png)

*Hình 15. Phân bố MSP của 1630 ảnh cắt biển thật và 500 vùng nền trên test, gộp 3 seed của A4-res-sâu. Đường nét đứt là ngưỡng 0,9.*

---

## 8. Trả lời các câu hỏi H1–H4

### H1. Thí nghiệm cần lưu ý gì về tập nhãn?

- **Tập nhãn quyết định điểm đo cái gì.** Macro-F1 và mAP chỉ lấy trung bình trên các lớp có trong tập đánh giá. Test ở đây chỉ đo 41/52 lớp, val 35 lớp. 11 lớp chỉ có ở train không đánh giá được, và 6 lớp có ở test lại không có ở val (mục 3.3).
- **Lớp có ở test mà không có ở val thì kém hơn hẳn,** vì lúc chọn epoch không ai thấy chúng: F1 khoảng 0,37–0,39 so với 0,48–0,52 trên 35 lớp còn lại (mục 7.1).
- **Đổi tập nhãn thì phải ghi phiên bản.** Mọi lần chạy ghi md5 thư mục nhãn (`80a393b9...`). Khi sửa box 1193#2 (lớp 28 → 30), lớp 28 biến mất khỏi test, số lớp test giảm từ 42 xuống 41. Không so điểm giữa hai phiên bản nhãn khác nhau, trừ khi quy về cùng tập lớp, như Thí nghiệm 5 đã làm (41 lớp chung).
- **Một lớp có thể gom nhiều biển khác nhau:** lớp 16 gom biển giới hạn chiều cao 2,0 / 2,2 / 2,5 m; lớp 30 gom biển phụ có chữ ghi kèm khác nhau. Mạng phải học chung, và điểm của lớp đó lẫn nhiều thứ.
- **Nhãn sai hoặc sót ở test làm điểm đo sai mà mạng không đổi.** Nhóm đã xem 683 box qua catalog và sửa các lỗi thấy được, nhưng không ước lượng được tỉ lệ biển bị sót nhãn. Với B0, biển thật chưa gán nhãn mà mạng tìm ra bị tính là báo nhầm, làm giảm precision và mAP.

### H2. Phân đoạn trước rồi phân loại, hay ngược lại, thì sao?

Không có số liệu của một hệ hai giai đoạn hoàn chỉnh (nhóm không làm hệ B1). Phần dưới là lý thuyết (giáo trình 6.3–6.4) cộng các số đã đo được.

**Lý thuyết.**
- Hai giai đoạn (R-CNN, Fast R-CNN, Faster R-CNN): đề xuất vùng trước, rồi phân loại từng vùng. Một giai đoạn (YOLO, SSD): định vị và phân loại trong một lần chạy, thường nhanh hơn nhưng có thể kém chính xác hơn; YOLOv1 khó với vật nhỏ, YOLOv3 sửa bằng dự đoán ở nhiều tỉ lệ.
- **Phân đoạn (tìm vùng) trước, phân loại sau:**
  - Ưu: bộ phân loại nhìn vùng cắt ở độ phân giải cao, thêm lớp mới chỉ cần train lại bộ phân loại.
  - Nhược: lỗi dồn tầng (giai đoạn 1 sót biển nào thì giai đoạn 2 không bao giờ thấy); dataset chỉ có box, không có mặt nạ pixel; phân đoạn ngữ nghĩa không tách được các biển dính nhau trên cùng một cột, nên cần phân đoạn theo từng đối tượng; chạy hai mạng nên chậm hơn.
- **Phân loại trước, phân đoạn sau:** bước 1 đoán ảnh có những loại biển nào trên cả khung hình. Không hợp với dữ liệu này: mỗi ảnh trung bình 2,6 biển, biển chỉ rộng khoảng 2,9% ảnh, nên ở độ phân giải cả ảnh biển gần như biến mất. Chỉ hữu ích như bộ lọc nhanh "khung hình có biển hay không".

**Số liệu đã có:**
1. **Trần của giai đoạn 2:** khi cho box thật (giai đoạn 1 hoàn hảo), mạng phân loại tốt nhất đạt test macro-F1 0,497 (A4-res-sâu) đến 0,544 (A7), trên 41 lớp. Giai đoạn 1 sót biển nào thì điểm còn thấp hơn.
2. **Giai đoạn 2 phải xử lý được vùng không có biển.** Mạng hiện tại gán 23–32% vùng nền vào một loại biển với xác suất trên 0,9 (mục 7.5). Nếu giai đoạn 1 đề xuất nhầm vùng nền, giai đoạn 2 sẽ biến nó thành báo nhầm có độ tin cậy cao. Muốn ghép hai giai đoạn thì phải thêm lớp "nền" khi train bộ phân loại, như R-CNN.
3. **Lợi ích "nhìn vùng cắt ở độ phân giải cao" chưa thấy rõ:** độ chính xác không tăng theo cỡ box (mục 7.4).
4. **Hệ một giai đoạn B0** đạt test mAP50-95 0,343 ± 0,034, recall 0,40 (mục 7.2). AP từng lớp của B0 tương quan 0,80 với recall từng lớp của mạng phân loại. Hai cách làm khó ở cùng những lớp, nên tách thành hai giai đoạn chưa chắc sửa được những lớp này.

### H3. Gặp ảnh nằm ngoài phân phối thì sao?

- **Lý thuyết:** mạng phân loại 52 lớp (và YOLO) không có lớp "không biết". Với mọi đầu vào, softmax vẫn chia xác suất cho 52 lớp, nên mạng có thể báo nhầm với độ tin cậy cao, ví dụ biển hiệu cửa hàng tròn màu đỏ bị nhận thành biển cấm. Với ảnh khác điều kiện (ban đêm, mưa, camera khác, thành phố khác), thường sẽ sót nhiều hơn.
- **Đo được 1: vùng nền không có biển** (mục 7.5). 23–32% vùng nền được gán một loại biển với MSP > 0,9. MSP tách biển thật với nền chỉ ở AUROC 0,73–0,76. **Softmax đo "lớp nào giống nhất trong 52 lớp", không đo "có phải biển hay không".** Cần thêm một lớp "nền", hoặc một cách phát hiện ngoài phân phối riêng.
- **Đo được 2: cảnh mới mà lớp đó chưa từng gặp ở train** (mục 7.4). Khi cảnh test khác cảnh train (nền trời thay vì nền cây, ảnh mờ), recall có thể rơi về gần 0, ví dụ lớp 6, 19, 20, 43. Đây là một dạng lệch phân phối nhẹ ngay trong cùng bộ dữ liệu.
- **Chưa đo:** ảnh khác hẳn (ban đêm, thành phố khác). Toàn bộ ảnh đến từ một camera ở TP.HCM, và không có ảnh tự chụp.

### H4. Ảnh mới không giống ảnh train thì kết quả thế nào? Có phải overfitting không?

- **Kết quả thấp hơn nhiều.** Cùng mạng A2: khi test có frame liền kề trong train (chia ngẫu nhiên) thì macro-F1 0,963; khi test là cảnh mới (chia theo nhóm frame) thì 0,467 (mục 7.3). Ngay giữa val và test của bản G (đều là cảnh mới, nhưng cảnh khác nhau), điểm còn giảm 0,13 trên cùng 35 lớp (mục 7.1).
- **Cần tách hai hiện tượng:**
  - **Overfitting:** mạng học thuộc dữ liệu train, nên tốt trên train mà kém trên dữ liệu chưa thấy cùng nguồn. Dấu hiệu: train loss tiếp tục giảm trong khi val loss tăng. Ở bản G có overfitting rõ: A0–A2 có train acc khoảng 0,999, val acc khoảng 0,77; ở phần lớn các lần chạy, val loss nhỏ nhất ở epoch 2–7 rồi tăng lại (Hình 1). Dropout và tăng cường chỉ giảm khoảng cách từ 0,228 xuống 0,185–0,213 (mục 4.5).
  - **Lệch phân phối:** ảnh mới khác ảnh đã học (cảnh khác, nền khác). Mạng có thể không overfit theo nghĩa trên mà vẫn kém.
- **Ở dữ liệu này hai hiện tượng chồng lên nhau:** mỗi lớp chỉ có 1–4 cảnh, nên "học thuộc train" gần như là "học thuộc vài cảnh", và mọi cảnh test đều là ảnh không giống train. Giả thuyết học lối tắt từ màu nền (mục 7.4) là một ví dụ.
- **Val bị rò rỉ thì không phát hiện được overfitting.** Ở bản R, khoảng cách train và val chỉ 0,025 và val loss thấp: nhìn đường cong thì tưởng mạng đã khái quát tốt. Cũng mạng đó, chia theo nhóm thì khoảng cách là 0,227.

---

## 9. Hỏi đáp theo từng phần

### 9.1. Dữ liệu

**Vì sao phải chia theo nhóm frame mà không chia ngẫu nhiên từng ảnh?**
Frame liền nhau gần như giống hệt nhau (tương quan trung vị 0,9). Chia ngẫu nhiên từng ảnh thì 612/639 ảnh test có frame liền kề trong train, và điểm test bị thổi phồng thêm 0,50 macro-F1 (0,963 so với 0,467, mục 7.3). Chia theo nhóm frame đưa tỉ lệ ảnh test gần trùng train (> 0,95) từ 30,7% về 0%.

**Vì sao không lật ngang ảnh?**
Nhiều cặp lớp là ảnh phản chiếu của nhau: 6/50 (ngoặt trái/phải), 15/21 (thu hẹp trái/phải), 1/37 (ngã ba), cấm rẽ trái/phải. Lật mà giữ nhãn thì tạo ra mẫu sai nhãn.

**Ảnh cắt nhỏ ảnh hưởng thế nào khi phóng lên 64×64?**
71,4% ảnh cắt có cạnh ≤ 64 px và bị phóng to, không thêm thông tin. Nhưng đo trên test, độ chính xác không tăng theo cỡ box: box ≤ 12 px đạt 0,700, box > 48 px đạt 0,633 (mục 7.4). Lỗi bám theo cảnh quay hơn là theo cỡ ảnh.

### 9.2. Xây mạng

**A0 và A1 có bao nhiêu tham số, lớp nào chiếm nhiều nhất, vì sao?**
A0: 342.056, lớp Linear 2704→120 chiếm 94,9%. A1: 2.397.780, lớp Linear 8192→256 chiếm 87,5%. Lớp FC nối mọi đầu vào với mọi đầu ra, còn conv dùng chung một bộ lọc ở mọi vị trí (mục 4.2, 4.3).

**A0 khác LeNet-5 gốc ở đâu?** Mục 4.2.

**Hai conv 3×3 so với một conv 5×5?** Cùng RF 5, ít hơn 28% trọng số (18.496 so với 25.632 với 32→32 kênh), thêm một lần ReLU (mục 4.3).

**BatchNorm có bao nhiêu tham số? Lúc train và lúc suy diễn khác nhau thế nào? A2 có hội tụ nhanh hơn A1 không?**
2C tham số (γ, β) và 2C + 1 buffer mỗi BN2d. Train dùng thống kê của batch, suy diễn dùng running mean và var. A2 hội tụ nhanh hơn ở các epoch đầu (val F1 epoch 1: 0,306 so với 0,184), val ổn định hơn giữa các seed (mục 4.4).

**Mạng sâu hơn có luôn tốt hơn không? Suy biến khác overfitting ở đâu? Kết nối tắt giải quyết thế nào?**
- Không luôn tốt hơn: A1 sâu hơn và gấp 7 lần tham số A0 mà không hơn A0 trên val.
- Overfitting là tốt trên train, kém trên dữ liệu mới. Suy biến là mạng sâu hơn mà **kém hơn ngay trên train**, tức là vấn đề tối ưu, không phải vấn đề khái quát.
- Ở độ sâu 9 conv có BN, nhóm không thấy suy biến: mạng trơn sâu train tốt hơn mạng nông. Kết nối tắt chỉ làm hội tụ nhanh hơn ở vài epoch đầu (mục 4.6).
- Ở 33 conv thì thấy suy biến (mục 4.9).
  - Mạng trơn 33 conv có train sạch loss 0,094, mạng trơn 9 conv chỉ 0,015. Train acc là 97,4% so với 99,6%.
  - Thêm kết nối tắt thì train loss về lại mức của mạng 9 conv (0,037). Lý do: mỗi block chỉ cần học phần dư F(x) = H(x) − x. Muốn block "không làm gì" thì chỉ cần đẩy F về 0, dễ hơn nhiều so với học một ánh xạ đồng nhất qua hai conv và ReLU.
  - Dù khớp train kém hơn, mạng trơn 33 conv không kém trên val. Lý do: ở đây val bị giới hạn bởi overfitting, không phải bởi khả năng khớp train.

**Khởi tạo có quan trọng khi đã có BN không? Hàm kích hoạt khác ReLU có giúp gì không?**
- Không có BN (A1), khởi tạo N(0; 0,01) làm tín hiệu nhỏ đi khoảng 10 lần qua mỗi lớp, và gradient ở conv đầu chỉ còn 5,7·10⁻⁶.
- Có BN (A4-res-sâu), He và Xavier hoà với mặc định. N(0; 0,01) vẫn train được, nhưng chậm hơn và kém 0,047.
- LeakyReLU hoà với ReLU. Swish hơn ReLU 0,045 trên val, nhưng chưa chắc với 3 seed (mục 4.9).

### 9.3. Huấn luyện

**Overfitting nhận ra từ đường cong nào?**
So train loss với val loss: train loss giảm về khoảng 0,01 trong khi val loss chạm đáy ở epoch 2–7 rồi tăng lại (Hình 1). Hoặc so train acc (khoảng 0,999) với val acc (khoảng 0,77). Lưu ý: val loss tăng nhưng val macro-F1 vẫn tăng đến epoch 20–30, vì mạng ngày càng tự tin sai trên các mẫu đã sai trong khi số mẫu đúng vẫn tăng (cách hiểu này chưa kiểm). Nên chọn epoch theo val macro-F1.

**Dropout và tăng cường dữ liệu giảm khoảng cách train và val bao nhiêu?**
Đo sạch (eval, không tăng cường): từ 0,228 xuống 0,213 (dropout), 0,205 (tăng cường), 0,185 (cả hai). Log cho thấy giảm nhiều hơn (đến 0,095) vì đo lúc dropout đang bật và ảnh đã tăng cường (mục 4.5).

**Dropout lúc train và lúc suy diễn khác nhau thế nào?** Mục 4.5.

**SGD + momentum và Adam khác nhau thế nào trên bài toán này? Lịch lr nào tốt nhất, vì sao?**
SGD lr 0,01 momentum 0,9, lr không đổi, học chậm hơn hẳn và kém Adam 0,084 sau 30 epoch. Theo quy tắc chọn, lr không đổi thắng, nhưng giảm lr (cosine, linear) làm val dao động ít hơn 2–3 lần và cho trung bình 5 epoch cuối cao hơn. Step giảm quá sớm (mục 4.7).

**Ensemble tăng được bao nhiêu, đổi lại tốn gì?**
Trên test, A7-kiến trúc 0,544 so với 0,497 của mạng đơn đã chốt: +0,047, hơn trung bình các thành viên ở cả 3 seed nhưng không phải lúc nào cũng hơn thành viên tốt nhất. Đổi lại phải train và chạy 3 mạng: 4.833.852 tham số, gấp 3,9 lần A4-res-sâu (mục 4.8, 7.1).

**Transfer learning: nếu được dùng thì kỳ vọng gì với dữ liệu ít như thế này?** (chỉ lý thuyết, không đo được vì cô không cho dùng mạng đã học trước)
- Giáo trình 4.10 (trang 86–90): học chuyển giao dùng lại mô hình đã học ở một nhiệm vụ có nhiều dữ liệu cho nhiệm vụ mới ít dữ liệu. Cách làm: đóng băng các lớp đầu và giữa, train lại các lớp cuối hoặc thêm lớp mới, có thể tinh chỉnh bằng cách mở đóng băng một số lớp và train lại **với tốc độ học thấp**. Giáo trình khuyên dùng các lớp đầu làm biểu diễn, vì các lớp cuối quá gắn với nhiệm vụ cũ.
- Kỳ vọng với dữ liệu này: các lớp đầu của mạng học trên ImageNet đã biết cạnh, màu, hình khối chung, nên mạng không phải học các thứ đó chỉ từ 5621 ảnh cắt của 1–4 cảnh mỗi lớp. Có thể giảm overfitting và tăng điểm trên cảnh mới. **Đây là suy luận, không có số liệu.** Nó cũng không sửa được việc 11 lớp không có ở val và test, hay việc lớp chỉ có một cảnh ở test.

### 9.4. Đánh giá

**Biển nào hay bị nhầm với biển nào, có phải vì ảnh cắt nhỏ không?** Mục 7.4. Không phải vì ảnh cắt nhỏ.

**Vì sao val cao hơn test 0,14–0,19?** Ba lý do (mục 7.1):
- 6 lớp không có ở val.
- Test là cảnh khác val.
- F1 val được chọn ở đỉnh của một đường dao động.

Đổi cách chia thì khoảng cách val − test chỉ còn 0,06–0,11 (mục 4.9). Vậy một phần khoảng cách là do val của cách chia đang dùng dễ hơn.

**Điểm test có phụ thuộc cách chia không?** Ít hơn dự đoán. Ba cách chia cho test macro-F1 trung bình 0,497, 0,522 và 0,516. Độ lệch chuẩn giữa ba cách chia là 0,013, không lớn hơn độ lệch chuẩn giữa các seed (mục 4.9).

---

## 10. Hướng dẫn sử dụng

**Môi trường:** mục 6.3. md5 nhãn `80a393b981121f57e7080674c2750722`.

**Dữ liệu.** Dataset đã sửa nhãn ở Kaggle [`dngnguyntrng/vn-sign`](https://www.kaggle.com/datasets/dngnguyntrng/vn-sign). Ảnh không đưa vào git. Script dựng dữ liệu, file chia tập, log ở `du_lieu/`.

**Lệnh chính** (chạy từ gốc repo):

```bash
python -m src.data.make_crops
python -m src.summary --model a4rs
python -m src.train --model a4rs --augment a3 --seed 0
python -m src.evaluate --run data/runs_a/a4rs_adam_lr0.001_auga3_s0 --split val
python -m src.ensemble --name A7-kientruc-s0 --runs data/runs_a/a2_adam_lr0.001_auga3_s0 data/runs_a/a4ps_adam_lr0.001_auga3_s0 data/runs_a/a4rs_adam_lr0.001_auga3_s0 --split val
python -m src.phan_tich_test --runs data/runs_a/a4rs_adam_lr0.001_auga3_s0 data/runs_a/a4rs_adam_lr0.001_auga3_s1 data/runs_a/a4rs_adam_lr0.001_auga3_s2 --hinh bao_cao/hinh/h7_cm_test.png
python -m src.ood_nen --runs data/runs_a/a4rs_adam_lr0.001_auga3_s0 data/runs_a/a4rs_adam_lr0.001_auga3_s1 data/runs_a/a4rs_adam_lr0.001_auga3_s2
python -m src.ve_hinh_bao_cao
# Mục 4.9, phần làm thêm
python -m src.kiem_khoi_tao --models a1 a4rs
python -m src.train --model a4rs --augment a3 --init he --seed 0
python -m src.train --model a4rs_swish --augment a3 --seed 0
python -m src.train --model a4rr --augment a3 --seed 0
python -m src.data.make_manifest_chia --seed 1
python -m src.train --model a4rs --augment a3 --seed 0 --name a4rs_adam_lr0.001_auga3_chia1_s0 --manifest data/vn_signs_crops/manifest_chia1.csv --info du_lieu/crops_info_chia1.json
```

B0: dán `src/yolo/b0_train.py` vào notebook Kaggle (GPU, có Internet), sửa `SEED`, chạy Save & Run All.

**Số liệu gốc.** Mỗi lần chạy một dòng trong `ket_qua/ket_qua.csv` (seed, md5 nhãn, số tham số, epoch tốt nhất, val, test). Log theo epoch của B0 ở `ket_qua/b0_results*.csv`, AP từng lớp ở `ket_qua/b0_ket_qua*.json`.

**Giao diện demo** (mục 5.3):

```bash
pip install streamlit
streamlit run demo/app.py
```

- Phần phân loại dùng `best.pt` trong `data/runs_a/a4rs_adam_lr0.001_auga3_s{0,1,2}/`.
- Phần phát hiện cần `data/b0/best.pt`. File này lấy từ output của notebook B0 seed 0 trên Kaggle, đường dẫn `runs_b/b0_s0/weights/best.pt`.
- Chưa có file đó thì demo chỉ chạy được giai đoạn 2.

---

## 11. Khó khăn và cách giải quyết

### 11.1. Ảnh test gần trùng ảnh train

Ảnh là các frame liền nhau của video. Split gốc chia ngẫu nhiên từng ảnh, nên 612/639 ảnh test có frame liền kề nằm trong train. Điểm test vì thế đo khả năng nhớ cảnh.

**Cách giải quyết:** tìm nhóm frame theo độ giống ảnh, rồi gán nguyên nhóm vào một tập (mục 3.3). Kết quả đo được: cùng mạng A2, chia ngẫu nhiên cho test macro-F1 0,963, chia theo nhóm chỉ còn 0,467 (mục 7.3).

### 11.2. Nhãn sai và ảnh bị xoay

Có box chồng khít khác lớp, box vượt khung ảnh, 39 ảnh bị xoay 90°, và vài box gán sai lớp.

**Cách giải quyết:**
- Sửa trên bản copy, không sửa bản gốc.
- Xem bằng mắt 683 box qua một catalog ảnh.
- Mỗi lần chạy ghi md5 của thư mục nhãn, để biết lần chạy đó dùng phiên bản nhãn nào (mục 3.2).

### 11.3. Nhiều lớp không có ở val hoặc test

Chia theo nhóm làm 11 lớp chỉ còn ở train, và 6 lớp có ở test nhưng không có ở val.

**Cách giải quyết:**
- Ghi rõ số lớp ở mọi con số: val 35, test 41.
- Macro-F1 chỉ tính trên các lớp có mặt trong tập đó.
- Đo riêng điểm trên 6 lớp chỉ có ở test (mục 7.1).

### 11.4. Không được dùng mạng đã học trước

Đây là yêu cầu của cô. Ultralytics 8.4.191 lại tự tải `yolo26n.pt`, một bộ trọng số đã học trước, để kiểm tra AMP trước khi train.

**Cách giải quyết:**
- Mọi mạng khởi tạo ngẫu nhiên. YOLO tạo từ `yolov8s.yaml`.
- Script B0 thay hàm `check_amp`, nên không tải file `.pt` nào (mục 4.10).

### 11.5. Nhiều lớp chỉ khác nhau ở chiều trái và phải

Lật ảnh mà giữ nhãn sẽ tạo mẫu sai nhãn, ví dụ ngoặt trái thành ngoặt phải.

**Cách giải quyết:** không lật ngang hay lật dọc ở mọi mạng, YOLO đặt `fliplr=0`. Tăng cường chỉ dùng xoay nhẹ, dịch, co giãn, độ sáng và độ tương phản (mục 4.5).

### 11.6. Overfitting nặng

A0–A2 đạt train acc khoảng 0,999 trong khi val acc chỉ khoảng 0,77.

**Cách giải quyết:**
- Thêm dropout và tăng cường dữ liệu.
- Đo train acc "sạch" (chế độ eval, không tăng cường), để thấy khoảng cách thật chứ không phải khoảng cách trong log (mục 4.5).
- Chọn epoch theo val macro-F1.

### 11.7. Kết quả dao động giữa các seed

Một thay đổi rất nhỏ, như weight decay 0,01, cũng làm val macro-F1 dao động khoảng ±0,04 (mục 4.7).

**Cách giải quyết:**
- Mỗi cấu hình chạy 3 seed, báo cáo trung bình ± độ lệch chuẩn.
- Quy tắc chọn đặt trước khi chạy: chênh lệch nhỏ hơn độ lệch chuẩn thì coi là hoà.
- Ví dụ thực tế: B0 seed 0 cao hơn trung bình 3 seed 0,038. Nếu chỉ chạy 1 seed thì đã báo cao (mục 7.2).

### 11.8. Máy không có GPU NVIDIA

YOLO ở 960 px cần GPU mạnh, mà máy cá nhân không có GPU NVIDIA.

**Cách giải quyết:**
- Mạng phân loại 64×64 train trên GPU của MacBook M2 qua MPS, mỗi lần 5–30 phút.
- B0 chạy trên Kaggle T4. Chép dữ liệu sang `/tmp` trước khi train: 60 giây mỗi epoch, so với 214 giây khi đọc thẳng từ `/kaggle/input` (mục 4.10).

---

## 12. Kết luận và hướng phát triển

### 12.1. Kết luận

1. **Tự xây được một chuỗi mạng phân loại từ LeNet đến ResNet và ensemble.** Mọi mạng train từ đầu, có bảng kích thước đầu ra và số tham số tính tay khớp với PyTorch.
   - Test macro-F1 (41 lớp) tăng gần như theo thứ tự xây mạng: 0,434 (A0) → 0,467 (A2) → 0,497 (A4-res-sâu) → **0,544 ± 0,044** (ensemble 3 kiến trúc).
   - Mỗi bậc liền kề chỉ hơn nhau cỡ một độ lệch chuẩn.
2. **Cách chia dữ liệu quan trọng hơn kiến trúc.** Chia ngẫu nhiên từng ảnh thổi phồng điểm test thêm khoảng 0,50 macro-F1 (0,963 so với 0,467). Chia theo nhóm frame mới đo đúng khả năng nhận biển ở cảnh mới.
3. **Câu hỏi về độ sâu được trả lời bằng số liệu:**
   - Ở 9 conv chưa có suy biến.
   - Ở 33 conv, mạng trơn khớp train kém hơn rõ: train loss sạch 0,094 so với 0,015.
   - Kết nối tắt bỏ được suy biến này (mục 4.9).
4. **Cái khó nằm ở dữ liệu.**
   - Lớp chỉ có 1 cảnh ở test có recall trung bình 0,42, lớp có từ 2 cảnh trở lên đạt 0,82 (mục 7.4).
   - YOLOv8s train từ đầu (test mAP50-95 0,343 ± 0,034) kém ở đúng những lớp mà mạng phân loại kém: tương quan từng lớp 0,80.
5. **Mạng không biết khi nào ảnh không phải biển.** 23–32% vùng nền được gán một loại biển với xác suất trên 0,9 (mục 7.5).

### 12.2. Hạn chế

**Dữ liệu và cách chia**
- Nhóm frame được suy từ độ giống ảnh, không có video gốc. Một đoạn đường quay hai lần ở góc khác có thể không bị gộp, nên có thể còn một ít rò rỉ mà phép đo không thấy.
- 11/52 lớp không đánh giá được. Nhiều lớp ở test chỉ có một cảnh, nên điểm từng lớp dao động mạnh và phụ thuộc cách chia.
- Độ dao động do cách chia mới đo với 2 cách chia khác, cho một mạng (mục 4.9).
  - Macro-F1 trung bình trên test ổn định, nhưng điểm từng lớp thì chưa so giữa các cách chia.
  - Hai cách chia mới giữ nguyên tập cho 75–77% ảnh, chưa phải 3 bộ test độc lập hẳn với nhau.
- Không ước lượng được tỉ lệ biển bị sót nhãn.

**Thí nghiệm**
- 3 seed là ít: nhiều mức chênh giữa các cấu hình nằm trong mức nhiễu khoảng ±0,04 (mục 4.7). Lựa chọn A3-a không có ý nghĩa thống kê (p ≈ 0,27).
- Chọn checkpoint theo F1 lớn nhất trên val làm số val lạc quan.
- 30 epoch cố định: A3-da, SGD và mạng trơn 33 conv chưa học xong.
- A5 dùng lưới nhỏ, đổi từng yếu tố, không dùng random search như slide bài 5 khuyên. SGD chỉ thử một mức lr.
- **Cấu hình đã chốt không phải bản tốt nhất trên val trong mọi bản đã thử.**
  - Mạng rất sâu, khởi tạo và hàm kích hoạt chỉ được thử sau khi đã chấm test (mục 4.9).
  - Trên val, mạng có kết nối tắt 33 conv (0,737) và Swish (0,697) hơn cấu hình chốt (0,652).
  - Không đổi cấu hình và không chấm test cho các bản này. Nếu đổi thì việc chọn sẽ diễn ra sau khi đã thấy test.
  - Nên trên test, chưa biết các bản này hơn bao nhiêu.
- Train trên MPS không tất định hoàn toàn: cùng seed có thể ra số hơi khác.
- B0 không tìm lr. Nhóm không làm B1 (hệ hai giai đoạn hoàn chỉnh), nên H2 không có số liệu của hệ đó.
- H3 không có ảnh thật ngoài phân phối (ban đêm, thành phố khác).


### 12.3. Hướng phát triển

- **Thêm dữ liệu theo cảnh, không chỉ theo ảnh.** Số mẫu thật sự của một lớp gần với số cảnh quay hơn là số ảnh cắt (mục 7.4). Cần quay thêm các đoạn đường khác cho những lớp chỉ có 1–4 cảnh, và ảnh ban đêm, trời mưa.
- **Thêm lớp "không phải biển"**, hoặc một cách phát hiện ảnh ngoài phân phối riêng, vì ngưỡng MSP không đủ (mục 7.5).
- **Đánh giá đầy đủ hệ hai giai đoạn** (B0 tìm biển, mạng A phân loại) bằng mAP trên test. Demo đã ghép hai phần nhưng chưa đo.
- **Chọn lại cấu hình theo đúng quy trình.** Mạng 33 conv có kết nối tắt và hàm kích hoạt Swish tốt hơn trên val (mục 4.9).
  - Cần một bộ test mới, hoặc một cách chia mới, để chấm chúng mà không dùng lại test đã thấy.
  - Nên train lâu hơn 30 epoch, vì mạng 33 conv chưa học xong.
- **Nhiều seed hơn và thử cách tìm siêu tham số khác.** Với 3 seed, nhiều mức chênh vẫn nằm trong mức nhiễu khoảng ±0,04. Có thể dùng random search thay cho lưới nhỏ (slide bài 5).

---

## Tài liệu tham khảo

**Tài liệu môn học**
- Bài giảng học phần Học sâu và ứng dụng (`dl_lecturenotes`), Trường CNTT&TT, ĐHBK Hà Nội: chương 3; mục 4.2, 4.4, 4.5, 4.6, 4.7, 4.8, 4.9, 4.10; mục 6.3–6.4.
- Slide bài 3 (mạng tích chập: VGG, ResNet), bài 4–5 (huấn luyện mạng nơ-ron).

**Bài báo và nguồn khác**
- LeCun, Bottou, Bengio, Haffner (1998). Gradient-Based Learning Applied to Document Recognition. *Proc. IEEE*.
- Simonyan, Zisserman (2014). Very Deep Convolutional Networks for Large-Scale Image Recognition. arXiv:1409.1556.
- Ioffe, Szegedy (2015). Batch Normalization. *ICML*.
- Srivastava và cộng sự (2014). Dropout: A Simple Way to Prevent Neural Networks from Overfitting. *JMLR* 15.
- He, Zhang, Ren, Sun (2016). Deep Residual Learning for Image Recognition. *CVPR*. arXiv:1512.03385.
- Loshchilov, Hutter (2019). Decoupled Weight Decay Regularization. *ICLR*. arXiv:1711.05101.
- Hendrycks, Gimpel (2017). A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks. *ICLR*. arXiv:1610.02136.
- Stallkamp, Schlipsing, Salmen, Igel (2011). The German Traffic Sign Recognition Benchmark. *IJCNN*.
- Barz, Denzler (2020). Do We Train on Test Data? Purging CIFAR of Near-Duplicates. *J. Imaging*. arXiv:1902.00423.
- Roberts và cộng sự (2017). Cross-validation strategies for data with temporal, spatial, hierarchical, or phylogenetic structure. *Ecography*.
- scikit-learn: Cross-validation iterators for grouped data. https://scikit-learn.org/stable/modules/cross_validation.html
- Ultralytics 8.4.191, mã nguồn `ultralytics/engine/trainer.py`, `ultralytics/utils/checks.py`, `ultralytics/utils/metrics.py`.

---

## Phụ lục A. Bảng tham số từng mạng (tính tay)

Chép từ `ket_qua/bang_tham_so.md`. Mọi số tham số đã kiểm bằng `python -m src.summary --model <tên>`, khớp hết. Receptive field chỉ tính tay.

### A.0. Số liệu đầu vào lấy từ đâu

| Số | Lấy từ | Vì sao |
|---|---|---|
| 3 kênh | Ảnh màu RGB | Màu sắc phân biệt được biển cấm (đỏ), biển hiệu lệnh (xanh), biển nguy hiểm (vàng) |
| 64×64 | `size=64` trong `src/data/dataset.py` | Mọi ảnh cắt được đổi về 64×64 lúc nạp. 78,1% box có cạnh dài ≤ 64 px |
| 52 lớp | `du_lieu/classes.txt` | Số loại biển, cũng là số đầu ra của lớp cuối |
| F, P, S, số kênh của từng lớp | Dòng khai báo trong `src/models/a0_lenet.py`, `a1_vgg.py` | Tham số không ghi thì lấy mặc định của PyTorch: `Conv2d` có S = 1, P = 0; `MaxPool2d(k)` có stride = k |

Không cần dữ liệu train. Kích thước và số tham số chỉ phụ thuộc vào kiến trúc, không phụ thuộc ảnh nào được đưa vào.

### A.1. Ba công thức

**Kích thước đầu ra:**

    N_ra = (N_vào + 2P − F) / S + 1

N là cạnh của đầu vào, F là cạnh bộ lọc, P là phần đệm, S là bước trượt. Bộ lọc rộng F trượt trên ảnh rộng N + 2P, mỗi lần dịch S ô, và số chỗ đặt được bộ lọc chính là cạnh của đầu ra. Số kênh ra bằng số bộ lọc. Pooling làm riêng trên từng kênh, nên giữ nguyên số kênh.

**Số tham số:**

    Conv:    (F · F · C_vào + 1) · C_ra
    Linear:  (số_vào + 1) · số_ra

- Mỗi bộ lọc conv phủ F×F điểm trên **mọi** kênh vào, nên có F·F·C_vào trọng số, cộng thêm 1 bias. Lớp có C_ra bộ lọc như vậy.
- Mỗi nơ-ron Linear nối với mọi số vào, cộng thêm 1 bias.
- ReLU, MaxPool, Flatten có **0 tham số**. Chúng là phép tính cố định (cắt số âm, lấy max, duỗi phẳng), không có gì để học.

**Receptive field** (r: một điểm ở bản đồ đặc trưng nhìn thấy vùng r×r của ảnh gốc; j: hai điểm liền nhau trên bản đồ đặc trưng cách nhau j pixel trên ảnh gốc):

    r_ra = r_vào + (k − 1) · j_vào
    j_ra = j_vào · s

Bắt đầu từ ảnh gốc với r = 1, j = 1. Ở đây k là cỡ cửa sổ, s là stride. Padding không làm đổi r và j. ReLU không đổi r và j. Lớp Linear nối với mọi điểm, nên nhìn thấy toàn ảnh.

### A.2. A0: kiểu LeNet-5

Code: `src/models/a0_lenet.py`. Cấu trúc: conv 5×5 (6 kênh) → ReLU → max pool 2 → conv 5×5 (16 kênh) → ReLU → max pool 2 → FC 120 → FC 84 → FC 52.

| # | Lớp | Tính kích thước | Đầu ra | Tính tham số | Tham số | r | j |
|---|---|---|---|---|---:|---:|---:|
| 0 | Đầu vào | | 3×64×64 | | | 1 | 1 |
| 1 | Conv 5×5, 3→6, S 1, P 0 | (64 + 0 − 5)/1 + 1 = 60 | 6×60×60 | (5·5·3 + 1)·6 = 76·6 | 456 | 1 + 4·1 = 5 | 1 |
| 2 | ReLU | giữ nguyên | 6×60×60 | | 0 | 5 | 1 |
| 3 | MaxPool 2, S 2 | (60 − 2)/2 + 1 = 30 | 6×30×30 | | 0 | 5 + 1·1 = 6 | 2 |
| 4 | Conv 5×5, 6→16 | (30 − 5)/1 + 1 = 26 | 16×26×26 | (5·5·6 + 1)·16 = 151·16 | 2.416 | 6 + 4·2 = 14 | 2 |
| 5 | ReLU | | 16×26×26 | | 0 | 14 | 2 |
| 6 | MaxPool 2, S 2 | (26 − 2)/2 + 1 = 13 | 16×13×13 | | 0 | 14 + 1·2 = **16** | 4 |
| 7 | Flatten | 16·13·13 | 2704 | | 0 | | |
| 8 | Linear 2704→120 | | 120 | (2704 + 1)·120 = 2705·120 | 324.600 | toàn ảnh | |
| 9 | ReLU | | 120 | | 0 | | |
| 10 | Linear 120→84 | | 84 | (120 + 1)·84 = 121·84 | 10.164 | | |
| 11 | ReLU | | 84 | | 0 | | |
| 12 | Linear 84→52 | | 52 | (84 + 1)·52 = 85·52 | 4.420 | | |
| | **Tổng** | | | 456 + 2.416 + 324.600 + 10.164 + 4.420 | **342.056** | | |

**Nhận xét:**
- **Phần conv chỉ có 2.872 tham số (0,8%).** Riêng lớp Linear 2704→120 đã có 324.600 (94,9%). Lý do: mỗi bộ lọc conv được **dùng chung** ở mọi vị trí trên ảnh (chia sẻ trọng số), nên số tham số không phụ thuộc kích thước ảnh. Lớp FC thì có một trọng số riêng cho từng cặp (số vào, số ra), tức 2704 × 120.
- **Receptive field cuối phần conv là 16×16,** chỉ một phần tư cạnh của ảnh 64×64. Mỗi đặc trưng ở lớp 6 chỉ nhìn được một mảng của tấm biển. Phải đến lớp FC mới ghép thông tin của cả ảnh.
- **A0 khác LeNet-5 gốc** (LeCun và cộng sự, 1998, "Gradient-Based Learning Applied to Document Recognition"):
  - LeNet-5 nhận ảnh xám 32×32 (1 kênh). A0 nhận ảnh màu 64×64 (3 kênh).
  - LeNet-5 dùng tanh. A0 dùng ReLU: không bão hòa ở vùng dương, nên gradient không bị triệt tiêu ở vùng đó.
  - LeNet-5 dùng lớp lấy mẫu kiểu trung bình, có hệ số và bias học được. A0 dùng max pool, không có tham số.
  - Lớp conv thứ hai của LeNet-5 chỉ nối mỗi bản đồ ra với một phần các bản đồ vào, theo bảng nối. A0 nối đầy đủ, nên có (5·5·6 + 1)·16 = 2.416 tham số.
  - Đầu ra của LeNet-5 là 10 đơn vị RBF. A0 dùng Linear ra 52 logit, rồi softmax nằm trong `CrossEntropyLoss`.
  - Kích thước giữ đúng tinh thần LeNet-5: 6 và 16 kênh, các lớp FC 120 và 84.

### A.3. A1: kiểu VGG

Code: `src/models/a1_vgg.py`. Cấu trúc: 3 khối [conv 3×3 → ReLU → conv 3×3 → ReLU → max pool 2] với số kênh 32, 64, 128, rồi FC 256 → FC 52. Mọi conv có P = 1, S = 1.

Với conv 3×3, P = 1, S = 1 thì cạnh giữ nguyên: (N + 2 − 3)/1 + 1 = N. Chỉ max pool làm cạnh giảm một nửa. Các dòng ReLU không đổi gì, nên không ghi vào bảng.

| # | Lớp | Đầu ra | Tính tham số | Tham số | r | j |
|---|---|---|---|---:|---:|---:|
| 0 | Đầu vào | 3×64×64 | | | 1 | 1 |
| 1 | Conv 3×3, 3→32 | 32×64×64 | (3·3·3 + 1)·32 = 28·32 | 896 | 1 + 2·1 = 3 | 1 |
| 2 | Conv 3×3, 32→32 | 32×64×64 | (3·3·32 + 1)·32 = 289·32 | 9.248 | 3 + 2·1 = 5 | 1 |
| 3 | MaxPool 2 | 32×32×32 | | 0 | 5 + 1·1 = 6 | 2 |
| 4 | Conv 3×3, 32→64 | 64×32×32 | (3·3·32 + 1)·64 = 289·64 | 18.496 | 6 + 2·2 = 10 | 2 |
| 5 | Conv 3×3, 64→64 | 64×32×32 | (3·3·64 + 1)·64 = 577·64 | 36.928 | 10 + 2·2 = 14 | 2 |
| 6 | MaxPool 2 | 64×16×16 | | 0 | 14 + 1·2 = 16 | 4 |
| 7 | Conv 3×3, 64→128 | 128×16×16 | (3·3·64 + 1)·128 = 577·128 | 73.856 | 16 + 2·4 = 24 | 4 |
| 8 | Conv 3×3, 128→128 | 128×16×16 | (3·3·128 + 1)·128 = 1153·128 | 147.584 | 24 + 2·4 = 32 | 4 |
| 9 | MaxPool 2 | 128×8×8 | | 0 | 32 + 1·4 = **36** | 8 |
| 10 | Flatten | 8192 = 128·8·8 | | 0 | | |
| 11 | Linear 8192→256 | 256 | (8192 + 1)·256 = 8193·256 | 2.097.408 | toàn ảnh | |
| 12 | Linear 256→52 | 52 | (256 + 1)·52 = 257·52 | 13.364 | | |
| | **Tổng** | | 287.008 (6 conv) + 2.097.408 + 13.364 | **2.397.780** | | |

**Nhận xét:**
- **A1 có gấp khoảng 7 lần tham số của A0** (2.397.780 so với 342.056). Lớp Linear 8192→256 vẫn chiếm phần lớn: 2.097.408, tức 87,5%. Sáu lớp conv chỉ có 287.008 (12,0%).
- **Vì sao lớp FC này lớn:** sau 3 lần pool vẫn còn 8×8 vị trí × 128 kênh = 8192 số, và mỗi số nối với cả 256 nơ-ron.
- **Receptive field cuối phần conv là 36×36** (A0 là 16×16), hơn nửa cạnh ảnh. Lý do: sâu hơn (6 conv so với 2), và mỗi lần pool làm j gấp đôi, nên các conv sau có bước nhảy lớn và mở rộng r nhanh hơn.
- **Nếu bỏ flatten và FC 256, thay bằng global average pooling** (A1b, phần làm thêm): mỗi kênh lấy trung bình 8×8 thành 1 số, còn 128 số, rồi Linear 128→52 có (128 + 1)·52 = 6.708 tham số. Tổng còn 287.008 + 6.708 = 293.716, giảm 8,2 lần. Số này mới tính tay, chưa kiểm bằng code.

### A.4. A2: A1 thêm BatchNorm

Code: `src/models/a2_vgg_bn.py`. So với A1 chỉ đổi một yếu tố: mỗi conv thành [conv 3×3, `bias=False` → BatchNorm2d → ReLU]. Phần FC giữ nguyên.

**Kích thước đầu ra và receptive field không đổi so với A1.** BN chỉ chuẩn hóa từng giá trị, không trượt cửa sổ nên không đổi kích thước. r = 36, j = 8 ở cuối phần conv.

**Số tham số của BatchNorm2d(C): 2C.** Mỗi kênh có một cặp γ (hệ số co giãn) và β (độ dịch), học bằng gradient như trọng số. Ngoài ra BN có **thống kê không học** (buffer): 2C số (running mean và running var của từng kênh), cộng 1 bộ đếm `num_batches_tracked`. Buffer không học bằng gradient, được cập nhật trong lúc train.

**Vì sao conv đặt `bias=False`:** BN trừ đi trung bình của từng kênh, nên mọi hằng số bias cộng vào trước đó đều bị trừ mất. β của BN làm thay việc dịch chuyển. Giữ bias chỉ thêm tham số vô ích.

| # | Lớp | Đầu ra | Tính tham số | Tham số | Buffer |
|---|---|---|---|---:|---:|
| 1 | Conv 3×3, 3→32, không bias | 32×64×64 | 3·3·3·32 | 864 | |
| 2 | BN(32) | 32×64×64 | 2·32 | 64 | 2·32 + 1 = 65 |
| 3 | Conv 3×3, 32→32 | 32×64×64 | 3·3·32·32 | 9.216 | |
| 4 | BN(32) | 32×64×64 | 2·32 | 64 | 65 |
| 5 | MaxPool 2 | 32×32×32 | | 0 | |
| 6 | Conv 3×3, 32→64 | 64×32×32 | 3·3·32·64 | 18.432 | |
| 7 | BN(64) | 64×32×32 | 2·64 | 128 | 129 |
| 8 | Conv 3×3, 64→64 | 64×32×32 | 3·3·64·64 | 36.864 | |
| 9 | BN(64) | 64×32×32 | 2·64 | 128 | 129 |
| 10 | MaxPool 2 | 64×16×16 | | 0 | |
| 11 | Conv 3×3, 64→128 | 128×16×16 | 3·3·64·128 | 73.728 | |
| 12 | BN(128) | 128×16×16 | 2·128 | 256 | 257 |
| 13 | Conv 3×3, 128→128 | 128×16×16 | 3·3·128·128 | 147.456 | |
| 14 | BN(128) | 128×16×16 | 2·128 | 256 | 257 |
| 15 | MaxPool 2 | 128×8×8 | | 0 | |
| 16 | Flatten, Linear 8192→256, Linear 256→52 | 52 | như A1 | 2.110.772 | |
| | **Tổng** | | 286.560 (conv) + 896 (BN) + 2.110.772 (FC) | **2.398.228** | **902** |

- **So với A1:** bỏ 448 bias (32 + 32 + 64 + 64 + 128 + 128) và thêm 896 tham số BN (2 × 448). Tổng chỉ tăng 448, tức 0,02%. Vì vậy, nếu A2 khác A1 thì là do cách chuẩn hóa, không phải do thêm tham số.
- **Buffer:** 896 (running mean và var) + 6 (bộ đếm, mỗi BN một số) = 902.

**Lúc train và lúc suy diễn khác nhau thế nào** (cách PyTorch làm, mặc định `momentum=0.1`, `eps=1e-5`):
- **Lúc train** (`model.train()`):
  - Với mỗi kênh, tính trung bình μ_B và phương sai σ²_B trên **cả batch và mọi vị trí**: 128 ảnh × H × W giá trị.
  - Chuẩn hóa x̂ = (x − μ_B) / √(σ²_B + ε), rồi ra y = γ·x̂ + β.
  - Đồng thời cập nhật running = 0,9·running + 0,1·giá trị của batch.
- **Lúc suy diễn** (`model.eval()`):
  - Dùng running mean và running var đã tích lũy, không dùng thống kê của batch.
  - Nhờ vậy kết quả của một ảnh không phụ thuộc các ảnh khác trong batch, và chạy được với batch 1.
- `src/evaluate.py` gọi `model.eval()` trước khi chấm, nên val và test dùng đúng chế độ suy diễn.

### A.4b. A3-d: A2 thêm Dropout

Chỉ chèn `Dropout(p=0,5)` giữa ReLU sau FC 8192→256 và FC 256→52 (`src/models/a3_dropout.py`). Phần conv giữ nguyên như bảng A2.

| # | Lớp | Đầu ra | Tham số |
|---|---|---|---:|
| 1–15 | Phần conv như A2 | 128×8×8 | 287.456 |
| 16 | Flatten | 8192 | 0 |
| 17 | Linear 8192→256 | 256 | 2.097.408 |
| 18 | ReLU | 256 | 0 |
| 19 | **Dropout(0,5)** | 256 | **0** |
| 20 | Linear 256→52 | 52 | 13.364 |
| | **Tổng** | | **2.398.228** (bằng A2), buffer 902 |

- **Dropout không có tham số, cũng không có buffer.** Nó chỉ là một phép nhân với mặt nạ ngẫu nhiên. Nếu A3-d khác A2 thì là do cách huấn luyện, không phải do thêm tham số.
- **Lúc train** (`model.train()`): mỗi lượt, mỗi phần tử trong vector 256 bị đặt về 0 với xác suất p = 0,5. Phần còn lại nhân 1/(1 − p) = 2, để kỳ vọng đầu ra không đổi. PyTorch làm kiểu này (inverted dropout).
- **Lúc suy diễn** (`model.eval()`): Dropout trả lại nguyên đầu vào. Nhờ đã nhân 2 lúc train, không cần nhân lại 0,5 lúc suy diễn.
- **Vì sao đặt ở đây:** FC 8192→256 chiếm 87,5% tham số (mục 3), là chỗ dễ học thuộc train nhất. Dropout làm FC cuối không dựa được vào một vài nơ-ron cố định (Srivastava và cộng sự 2014; giáo trình 4.7).
- **Hệ quả khi đọc log:** `train_acc` trong `log.csv` đo lúc dropout đang bật, nên thấp hơn độ chính xác thật trên train. Muốn so khoảng cách train và val thì chấm lại bằng `python -m src.evaluate --split train`.

### A.4c. A4: mạng trơn nông, trơn sâu, sâu có kết nối tắt

Code: `src/models/a4_resnet.py`. Mọi conv 3×3 có padding 1, `bias=False` (có BN ngay sau). Conv stride 2: đầu ra (N + 2 − 3)/2 + 1, lấy phần nguyên, ví dụ (64 − 1)/2 + 1 = 32,5 → 32.

**A4-plain-sâu (`a4ps`), 9 conv 3×3:**

| # | Lớp | Đầu ra | Cách tính | Tham số | RF | j |
|---|---|---|---|---:|---:|---:|
| 1 | Stem conv 3→32, s1 + BN | 32×64×64 | 3·3·3·32 + 2·32 | 864 + 64 | 3 | 1 |
| 2 | Tầng 1, conv 32→32, s1 + BN | 32×64×64 | 3·3·32·32 + 2·32 | 9.216 + 64 | 5 | 1 |
| 3 | Tầng 1, conv 32→32, s1 + BN | 32×64×64 | như trên | 9.216 + 64 | 7 | 1 |
| 4 | Tầng 2, conv 32→64, **s2** + BN | 64×32×32 | 3·3·32·64 + 2·64 | 18.432 + 128 | 9 | 2 |
| 5 | Tầng 2, conv 64→64, s1 + BN | 64×32×32 | 3·3·64·64 + 2·64 | 36.864 + 128 | 13 | 2 |
| 6 | Tầng 3, conv 64→128, **s2** + BN | 128×16×16 | 3·3·64·128 + 2·128 | 73.728 + 256 | 17 | 4 |
| 7 | Tầng 3, conv 128→128, s1 + BN | 128×16×16 | 3·3·128·128 + 2·128 | 147.456 + 256 | 25 | 4 |
| 8 | Tầng 4, conv 128→256, **s2** + BN | 256×8×8 | 3·3·128·256 + 2·256 | 294.912 + 512 | 33 | 8 |
| 9 | Tầng 4, conv 256→256, s1 + BN | 256×8×8 | 3·3·256·256 + 2·256 | 589.824 + 512 | 49 | 8 |
| 10 | Global average pooling | 256 | trung bình 8×8 giá trị mỗi kênh | 0 | | |
| 11 | FC 256→52 | 52 | (256 + 1)·52 | 13.364 | | |
| | **Tổng** | | 1.180.512 (conv) + 1.984 (BN) + 13.364 (FC) | **1.195.860** | | |

- RF tính bằng r_ra = r_vào + (k − 1)·j_vào, j_ra = j_vào·s (mục 1). Ví dụ lớp 4: 7 + 2·1 = 9, j = 1·2 = 2. Lớp 9: 33 + 2·8 = 49.
- **Global average pooling** lấy trung bình từng kênh trên 8×8 vị trí, không có tham số. Nhờ vậy FC cuối chỉ có 13.364 tham số, thay cho 2.110.772 ở A2. Ở A4, 98,7% tham số nằm ở các conv.
- Buffer: 1.984 (running mean, var của 9 BN) + 9 bộ đếm = 1.993.

**A4-plain-nông (`a4pn`), 5 conv 3×3:** mỗi tầng chỉ giữ conv đầu (lớp 1, 2, 4, 6, 8 ở bảng trên).

| Phần | Tham số |
|---|---:|
| Conv: 864 + 9.216 + 18.432 + 73.728 + 294.912 | 397.152 |
| BN: 2·(32 + 32 + 64 + 128 + 256) | 1.024 |
| FC 256→52 | 13.364 |
| **Tổng** | **411.540** |

- RF: 3 → 5 → 7 (j 2) → 11 (j 4) → 19 (j 8). Mỗi điểm của bản đồ 8×8 cuối chỉ nhìn vùng 19×19, so với 49×49 ở plain-sâu.
- Buffer: 1.024 + 5 = 1.029.

**A4-res-sâu (`a4rs`):** 9 conv 3×3 giống hệt plain-sâu, ghép thành 4 basic block (mỗi tầng 2 conv), thêm nhánh tắt.

| Tầng | Nhánh tắt | Vì sao | Tham số thêm |
|---|---|---|---:|
| 1 | giữ nguyên x | 32→32, stride 1, cùng kích thước | 0 |
| 2 | conv 1×1 32→64, s2 + BN | đổi số kênh và kích thước | 2.048 + 128 |
| 3 | conv 1×1 64→128, s2 + BN | như trên | 8.192 + 256 |
| 4 | conv 1×1 128→256, s2 + BN | như trên | 32.768 + 512 |
| | **Thêm** | | **43.904** |

- Tổng: 1.195.860 + 43.904 = **1.239.764**, hơn plain-sâu 3,7%.
- Mỗi block: y = ReLU(BN(conv(ReLU(BN(conv(x))))) + tắt(x)). Phép cộng không có tham số.
- Nếu hai conv của block chỉ cần học "gần như không làm gì", chúng chỉ cần ra gần 0, và y ≈ ReLU(x). Mạng trơn thì phải học cả hàm đồng nhất bằng conv, khó hơn. Đây là lập luận của bài ResNet (He và cộng sự 2016).
- RF đường dài nhất vẫn là 49. Đi qua nhánh tắt thì RF nhỏ hơn.
- Buffer: 1.993 + 896 + 3 bộ đếm = 2.892.

**Số phép nhân-cộng mỗi ảnh** (tham số conv × số vị trí đầu ra, bỏ qua BN và ReLU):

| Mạng | Tính | Tổng |
|---|---|---:|
| A2 | (864 + 9.216)·64² + (18.432 + 36.864)·32² + (73.728 + 147.456)·16² + FC 2.110.464 | ≈ 157 triệu |
| A4-plain-nông | 864·64² + 9.216·64² + 18.432·32² + 73.728·16² + 294.912·8² | ≈ 98 triệu |
| A4-plain-sâu | 864·64² + 2·9.216·64² + (18.432 + 36.864)·32² + (73.728 + 147.456)·16² + (294.912 + 589.824)·8² | ≈ 249 triệu |
| A4-res-sâu | plain-sâu + 2.048·32² + 8.192·16² + 32.768·8² | ≈ 255 triệu |

### A.5. Hai conv 3×3 so với một conv 5×5

Câu này cô hay hỏi về VGG. So trên khối đầu của A1 (32 kênh vào, 32 kênh ra, cùng kích thước đầu ra):

| | Receptive field | Tham số | Số lần phi tuyến (ReLU) |
|---|---:|---:|---:|
| Hai conv 3×3, 32→32 | 1 + 2 + 2 = 5 | 2·(3·3·32 + 1)·32 = 2·9.248 = **18.496** | 2 |
| Một conv 5×5, 32→32 | 1 + 4 = 5 | (5·5·32 + 1)·32 = **25.632** | 1 |

- **Receptive field như nhau:** cùng nhìn vùng 5×5.
- **Ít trọng số hơn:** không tính bias thì là 18C² so với 25C², tức ít hơn 28%.
- **Thêm một lần ReLU,** nên hàm biểu diễn được phức tạp hơn.
- **Tổng quát:** ba conv 3×3 có receptive field 7, bằng một conv 7×7, với 27C² so với 49C² trọng số. Đây là lập luận của VGG (Simonyan & Zisserman, 2014).

### A.6. Kiểm bằng code

```bash
python -m src.summary --model a0    # tổng 342,056
python -m src.summary --model a1    # tổng 2,397,780
python -m src.summary --model a2    # tổng 2,398,228, buffer 902
python -m src.summary --model a3d   # tổng 2,398,228, buffer 902, Dropout 0 tham số
python -m src.summary --model a4pn  # tổng 411,540, buffer 1,029
python -m src.summary --model a4ps  # tổng 1,195,860, buffer 1,993
python -m src.summary --model a4rs  # tổng 1,239,764, buffer 2,892
```

Lệnh A0, A1 đã chạy ngày 2026-11-19, lệnh A2 và A3-d chạy ngày 2026-11-20. Kích thước đầu ra và số tham số từng lớp khớp với các bảng trên.

---

## Phụ lục B. Danh sách file nộp

| Nội dung | Ở đâu |
|---|---|
| Mã nguồn, bảng kết quả, báo cáo, slide | Repo GitHub `ntdunggg/TrafficSignDetection`, nhánh `main` |
| Dataset đã sửa nhãn (ảnh YOLO, ảnh cắt, manifest) | Kaggle [`dngnguyntrng/vn-sign`](https://www.kaggle.com/datasets/dngnguyntrng/vn-sign) |
| Số liệu từng lần chạy | `ket_qua/ket_qua.csv` |
| Bảng tham số tính tay của mọi mạng | `ket_qua/bang_tham_so.md` (Phụ lục A) |
| Giao diện demo | `demo/app.py` (chương 10) |
| Slide thuyết trình | `bao_cao/slide.pptx` |
