# Nhận diện biển báo giao thông Việt Nam bằng mạng tích chập tự xây

**Báo cáo bài tập lớn môn Học sâu và ứng dụng, Đại học Bách khoa Hà Nội**

| | |
|---|---|
| Môn | Học sâu và ứng dụng |
| Mã học phần | IT4653 |
| Mã lớp | 172901 |
| Giảng viên hướng dẫn | Nguyễn Thị Kim Anh |
| Nhóm sinh viên thực hiện | Nhóm 15 |
| Mã nguồn | https://github.com/ntdunggg/TrafficSignDetection |

| STT | Họ và tên | MSSV |
|---|---|---|
| 1 | Nguyễn Trọng Dũng | 20235054 |
| 2 | Phan Anh Đức | 20235047 |
| 3 | Trần Minh Quân | 20235201 |
| 4 | Trần Sỹ Nguyên | 20235181 |

Mọi con số trong báo cáo lấy từ bảng `ket_qua/ket_qua.csv` của repo (mỗi lần chạy một dòng).

**Quy ước số liệu.**
- Mỗi cấu hình chạy 3 seed (0, 1, 2). Báo cáo trung bình ± độ lệch chuẩn.
- **Val có 35 lớp, test có 41 lớp** (mục 3.4). Mọi macro-F1 và mAP tính trên các lớp có mặt trong tập đó.
- Dấu thập phân là dấu phẩy.

---

## Tóm tắt

Nhóm xây dựng mạng tích chập nhận diện 52 loại biển báo giao thông Việt Nam trong ảnh camera hành trình (3191 ảnh, 8329 biển). Mọi mạng đều tự xây và train từ đầu, không dùng trọng số đã học trước. Ba kết quả chính:
1. **Cách chia dữ liệu quan trọng hơn kiến trúc.** Chia ngẫu nhiên từng ảnh cho test macro-F1 0,963; chia theo cảnh quay chỉ còn 0,467, cùng một mạng.
2. **Xây mạng từng bước giúp được, nhưng ít.** Test macro-F1 tăng từ 0,434 (LeNet) lên 0,497 (ResNet 9 conv) và 0,544 (ensemble 3 kiến trúc).
3. **Cái khó nằm ở dữ liệu.** Lớp chỉ có 1 cảnh quay ở test có recall trung bình 0,42, lớp có từ 2 cảnh trở lên đạt 0,82. YOLOv8s train từ đầu (test mAP50-95 0,343) kém ở đúng những lớp mà mạng phân loại kém.

### Phân công và mức đóng góp

Phân công công việc và đánh giá của nhóm về kết quả thực hiện của từng thành viên (tổng đóng góp 100%).

*Bảng 1. Phân công công việc và mức đóng góp.*

| Thành viên | Công việc chính | Đóng góp |
|---|---|---|
| Nguyễn Trọng Dũng | Làm sạch nhãn, chia tập theo nhóm frame, cắt ảnh; LeNet, VGG nhỏ, VGG + BatchNorm và bảng tham số; so sánh chia ngẫu nhiên với chia theo nhóm frame; báo cáo, slide | 28% |
| Phan Anh Đức | Dropout, tăng cường dữ liệu; optimizer, lịch learning rate; khởi tạo trọng số, hàm kích hoạt; chạy lại với hai cách chia tập khác | 24% |
| Trần Sỹ Nguyên | Mạng trơn và ResNet 9 conv, 33 conv; ensemble; thử mạng chốt trên vùng nền không có biển | 24% |
| Trần Minh Quân | YOLOv8s trên Kaggle; phân tích lỗi trên test, so sánh lớp khó giữa YOLO và mạng phân loại; giao diện demo | 24% |

---

## Mục lục

1. Giới thiệu đề tài
2. Mô tả bài toán
3. Tập dữ liệu
4. Kiến thức nền
5. Xây dựng mạng và thí nghiệm
6. Kết quả trên test và phân tích
7. Khó khăn và cách giải quyết
8. Kết luận và hướng phát triển

---

## 1. Giới thiệu đề tài

### 1.1. Bối cảnh thực tế

Biển báo giao thông cho người lái biết đoạn đường phía trước cấm gì, nguy hiểm gì và phải làm gì. Một hệ thống tự nhận ra biển báo từ camera trên xe có thể nhắc người lái khi họ không để ý, và là một phần của các hệ hỗ trợ lái xe.

Camera hành trình nay đã phổ biến, nên có sẵn nhiều video đường phố. Nhưng nhận biển báo Việt Nam từ ảnh camera hành trình khó vì ba lý do:
- Biển rất nhỏ trong khung hình.
- Nhiều loại biển gần giống nhau.
- Dữ liệu có ít cảnh quay khác nhau.

### 1.2. Mục tiêu của đề tài

1. Tự xây và tự train mạng tích chập phân loại 52 loại biển.
2. Xây mạng từng bước, từ mạng kiểu LeNet đến mạng có kết nối tắt và ensemble, mỗi bước đổi một yếu tố.
3. Đo mỗi thay đổi bằng số liệu: 3 seed, chọn trên val, test chỉ chấm một lần.
4. Kiểm tra cách chia dữ liệu và sửa lại nếu sai.
5. So với một bộ phát hiện chuẩn: YOLOv8s, cũng train từ đầu.

### 1.3. Phạm vi bài toán

*Bảng 2. Phạm vi bài toán.*

| Nội dung | Mô tả |
|---|---|
| Bài toán chính | Phân loại ảnh biển báo, 52 lớp |
| Bài toán so sánh | Phát hiện kèm phân loại biển trên cả khung hình |
| Đầu vào | Ảnh camera hành trình 960×540 hoặc 1920×1080 |
| Đầu ra | Loại biển (một trong 52 lớp); với bài toán phát hiện, thêm vị trí biển (box) |
| Mạng chính | ResNet 9 conv tự xây bằng PyTorch, 1.239.764 tham số |
| Dữ liệu | 3191 ảnh, 8329 box, chia theo nhóm frame: train 2138, val 474, test 579 ảnh |
| Ràng buộc | Không dùng mạng hay trọng số đã học trước; không lật ảnh |

---

## 2. Mô tả bài toán

### 2.1. Đầu vào và đầu ra

- **Đầu vào:** ảnh camera hành trình 960×540 hoặc 1920×1080, có thể chứa nhiều biển (trung bình 2,6 biển mỗi ảnh, nhiều nhất 12). Cạnh dài của box có trung vị chỉ 36 px.
- **Đầu ra:** loại biển, một trong 52 lớp theo QCVN 41:2019/BGTVT (biển cấm P, nguy hiểm W, hiệu lệnh R, chỉ dẫn I, biển phụ S).

### 2.2. Hai hướng làm

*Bảng 3. Hai hướng làm.*

| Hướng | Làm gì |
|---|---|
| **Phân loại (chính)** | Cắt vùng biển theo box có sẵn, đưa về 64×64. Tự viết mạng tích chập phân loại 52 lớp bằng PyTorch, xây từng bước |
| **Phát hiện (so sánh)** | YOLOv8s tạo từ file cấu hình `yolov8s.yaml` (khởi tạo ngẫu nhiên), train từ đầu, tìm và phân loại biển trên cả khung hình. Kiến trúc là của Ultralytics, không phải mạng tự xây |

*Bảng 4. Các mạng phân loại, theo thứ tự xây.*

| Mạng | Thay đổi so với mạng trước |
|---|---|
| LeNet | 2 conv 5×5, pooling, 3 lớp FC |
| VGG nhỏ | Các khối conv 3×3 chồng nhau, sâu hơn |
| VGG + BatchNorm | Thêm BatchNorm sau mỗi conv |
| VGG-BN + tăng cường dữ liệu | Thêm tăng cường dữ liệu (thử cả dropout) |
| ResNet 9 conv | Thêm kết nối tắt, thay lớp FC lớn bằng global average pooling |
| Ensemble | Lấy trung bình 3 mạng |

Mạng phân loại nhận ảnh cắt từ box thật, nên nó tương ứng với bước thứ hai của một hệ "tìm biển rồi phân loại" khi bước tìm biển làm hoàn hảo. Vì vậy macro-F1 của mạng phân loại và mAP của YOLO không cùng thước đo.

### 2.3. Các chỉ số đánh giá

*Bảng 5. Các chỉ số đánh giá.*

| Chỉ số | Ý nghĩa | Dùng ở đâu |
|---|---|---|
| **Macro-F1** | Trung bình F1 của từng lớp có trong tập; lớp nhỏ được tính ngang lớp lớn | Chỉ số chính để chọn cấu hình (val) và báo cáo (test) |
| Accuracy | Tỉ lệ ảnh được phân loại đúng | Kèm theo |
| Recall từng lớp, confusion matrix | Lớp nào hay sai, sai sang lớp nào | Phân tích lỗi (mục 6.4) |
| mAP50, mAP50-95 | Độ chính xác trung bình của bộ phát hiện (mục 4.8) | YOLOv8s |
| MSP, AUROC | Độ tự tin của mạng, và khả năng dùng nó để tách biển thật khỏi vùng nền | Ảnh không có biển (mục 6.5) |

Dùng macro-F1 vì các lớp lệch nhau rất nhiều (lớp ít nhất 5 box, lớp nhiều nhất hơn 600). Accuracy bị các lớp lớn chi phối.

---

## 3. Tập dữ liệu

### 3.1. Nguồn và quy mô

- Bộ `archive` định dạng YOLO, 52 lớp, ảnh camera hành trình ở TP.HCM.
- Sau khi làm sạch: **3191 ảnh, 8329 box**. Bản gốc giữ nguyên; mọi sửa đổi làm trên bản copy.
- Hình 1 là hai khung hình trong bộ dữ liệu. Biển ở gần dễ nhìn, nhưng biển ở xa chỉ rộng hơn chục đến vài chục pixel, và một khung có thể chứa nhiều loại biển.

![Hình 1](hinh_v2/h17_khung_mau.png)

*Hình 1. Hai khung hình camera hành trình (960×540) và các box theo nhãn. Số cạnh box là id lớp ở Bảng 6.*

### 3.2. Danh sách biển báo

52 lớp, số box ở từng tập sau khi chia (mục 3.4). Mã theo QCVN 41:2019/BGTVT; lớp 31 (camera giám sát) không có mã. Cột "Ảnh" là một biển thật của lớp đó lấy từ bộ dữ liệu: trong 10 box lớn nhất của lớp, chọn box nét nhất, xem lại bằng mắt và chọn tay 7 lớp (script `bao_cao/chon_anh_bien.py`). Vài lớp chỉ có box nhỏ nên ảnh mờ (24, 28, 51).

*Bảng 6. Danh sách 52 biển báo và số box ở từng tập.*

| Id | Ảnh | Mã | Tên biển | Train | Val | Test |
|---:|:---:|---|---|---:|---:|---:|
| 0 | <img src="hinh_v2/bien/00.png" width="48"> | W.224 | Đường người đi bộ cắt ngang | 236 | 48 | 28 |
| 1 | <img src="hinh_v2/bien/01.png" width="48"> | W.205c | Đường giao nhau (ngã ba bên phải) | 17 | 3 | 2 |
| 2 | <img src="hinh_v2/bien/02.png" width="48"> | P.102 | Cấm đi ngược chiều | 338 | 75 | 57 |
| 3 | <img src="hinh_v2/bien/03.png" width="48"> | R.302a | Phải đi vòng sang bên phải | 340 | 58 | 56 |
| 4 | <img src="hinh_v2/bien/04.png" width="48"> | W.205a | Giao nhau với đường đồng cấp | 12 | 12 | 9 |
| 5 | <img src="hinh_v2/bien/05.png" width="48"> | W.207 | Giao nhau với đường không ưu tiên | 191 | 33 | 32 |
| 6 | <img src="hinh_v2/bien/06.png" width="48"> | W.201a | Chỗ ngoặt nguy hiểm vòng bên trái | 41 | 41 | 100 |
| 7 | <img src="hinh_v2/bien/07.png" width="48"> | P.123a | Cấm rẽ trái | 195 | 37 | 15 |
| 8 | <img src="hinh_v2/bien/08.png" width="48"> | I.434a | Bến xe buýt | 176 | 26 | 11 |
| 9 | <img src="hinh_v2/bien/09.png" width="48"> | R.303 | Nơi giao nhau chạy theo vòng xuyến | 29 | 1 | 13 |
| 10 | <img src="hinh_v2/bien/10.png" width="48"> | P.130 | Cấm dừng và đỗ xe | 661 | 117 | 293 |
| 11 | <img src="hinh_v2/bien/11.png" width="48"> | I.409 | Chỗ quay xe | 21 | 0 | 5 |
| 12 | <img src="hinh_v2/bien/12.png" width="48"> | R.415a | Biển gộp làn đường theo phương tiện | 188 | 42 | 50 |
| 13 | <img src="hinh_v2/bien/13.png" width="48"> | W.245a | Đi chậm | 227 | 52 | 93 |
| 14 | <img src="hinh_v2/bien/14.png" width="48"> | P.106a | Cấm xe tải | 71 | 10 | 3 |
| 15 | <img src="hinh_v2/bien/15.png" width="48"> | W.203c | Đường bị thu hẹp về phía phải | 29 | 0 | 0 |
| 16 | <img src="hinh_v2/bien/16.png" width="48"> | P.117 | Giới hạn chiều cao | 18 | 9 | 43 |
| 17 | <img src="hinh_v2/bien/17.png" width="48"> | P.124a | Cấm quay đầu | 50 | 45 | 10 |
| 18 | <img src="hinh_v2/bien/18.png" width="48"> | P.107 | Cấm ô tô khách và ô tô tải | 121 | 10 | 83 |
| 19 | <img src="hinh_v2/bien/19.png" width="48"> | P.124d | Cấm rẽ phải và quay đầu | 6 | 10 | 13 |
| 20 | <img src="hinh_v2/bien/20.png" width="48"> | P.103a | Cấm ô tô | 30 | 0 | 22 |
| 21 | <img src="hinh_v2/bien/21.png" width="48"> | W.203b | Đường bị thu hẹp về phía trái | 11 | 0 | 0 |
| 22 | <img src="hinh_v2/bien/22.png" width="48"> | W.221b | Gồ giảm tốc phía trước | 100 | 11 | 20 |
| 23 | <img src="hinh_v2/bien/23.png" width="48"> | P.111 | Cấm xe hai và ba bánh | 344 | 66 | 55 |
| 24 | <img src="hinh_v2/bien/24.png" width="48"> | P.129 | Kiểm tra | 56 | 0 | 0 |
| 25 | <img src="hinh_v2/bien/25.png" width="48"> | S.505a | Biển phụ: chỉ dành cho xe máy | 8 | 14 | 3 |
| 26 | <img src="hinh_v2/bien/26.png" width="48"> | W.246a | Chú ý chướng ngại vật, vòng tránh hai bên | 61 | 1 | 18 |
| 27 | <img src="hinh_v2/bien/27.png" width="48"> | W.225 | Trẻ em | 36 | 0 | 0 |
| 28 | <img src="hinh_v2/bien/28.png" width="48"> | S.505a | Biển phụ: xe tải và xe công | 26 | 0 | 0 |
| 29 | <img src="hinh_v2/bien/29.png" width="48"> | P.104 | Cấm mô tô và xe máy | 45 | 0 | 0 |
| 30 | <img src="hinh_v2/bien/30.png" width="48"> | S.505a | Biển phụ: chỉ dành cho xe tải | 68 | 19 | 52 |
| 31 | <img src="hinh_v2/bien/31.png" width="48"> | Camera | Đường có camera giám sát | 24 | 4 | 10 |
| 32 | <img src="hinh_v2/bien/32.png" width="48"> | P.123b | Cấm rẽ phải | 112 | 22 | 52 |
| 33 | <img src="hinh_v2/bien/33.png" width="48"> | W.202b | Nhiều chỗ ngoặt nguy hiểm liên tiếp, chỗ đầu tiên sang phải | 11 | 0 | 8 |
| 34 | <img src="hinh_v2/bien/34.png" width="48"> | B.8a | Cấm xe sơ-mi rơ-moóc | 58 | 21 | 2 |
| 35 | <img src="hinh_v2/bien/35.png" width="48"> | P.137 | Cấm rẽ trái và phải | 56 | 27 | 4 |
| 36 | <img src="hinh_v2/bien/36.png" width="48"> | P.139 | Cấm đi thẳng và rẽ phải | 68 | 1 | 6 |
| 37 | <img src="hinh_v2/bien/37.png" width="48"> | W.205b | Đường giao nhau (ngã ba bên trái) | 41 | 1 | 5 |
| 38 | <img src="hinh_v2/bien/38.png" width="48"> | P.127 | Giới hạn tốc độ 50 km/h | 100 | 0 | 89 |
| 39 | <img src="hinh_v2/bien/39.png" width="48"> | P.127 | Giới hạn tốc độ 60 km/h | 342 | 73 | 44 |
| 40 | <img src="hinh_v2/bien/40.png" width="48"> | P.127 | Giới hạn tốc độ 80 km/h | 162 | 19 | 29 |
| 41 | <img src="hinh_v2/bien/41.png" width="48"> | P.127 | Giới hạn tốc độ 40 km/h | 152 | 36 | 87 |
| 42 | <img src="hinh_v2/bien/42.png" width="48"> | R.301e | Các xe chỉ được rẽ trái | 21 | 0 | 0 |
| 43 | <img src="hinh_v2/bien/43.png" width="48"> | W.239b | Chiều cao tĩnh không thực tế | 5 | 0 | 22 |
| 44 | <img src="hinh_v2/bien/44.png" width="48"> | W.233 | Nguy hiểm khác | 3 | 0 | 0 |
| 45 | <img src="hinh_v2/bien/45.png" width="48"> | I.407a | Đường một chiều | 98 | 22 | 75 |
| 46 | <img src="hinh_v2/bien/46.png" width="48"> | P.131a | Cấm đỗ xe | 318 | 80 | 37 |
| 47 | <img src="hinh_v2/bien/47.png" width="48"> | P.124b1 | Cấm ô tô quay đầu xe (được rẽ trái) | 16 | 0 | 0 |
| 48 | <img src="hinh_v2/bien/48.png" width="48"> | W.210 | Giao nhau với đường sắt có rào chắn | 41 | 0 | 0 |
| 49 | <img src="hinh_v2/bien/49.png" width="48"> | P.124c | Cấm rẽ trái và quay đầu xe | 151 | 32 | 38 |
| 50 | <img src="hinh_v2/bien/50.png" width="48"> | W.201b | Chỗ ngoặt nguy hiểm vòng bên phải | 85 | 0 | 36 |
| 51 | <img src="hinh_v2/bien/51.png" width="48"> | W.246c | Chú ý chướng ngại vật – vòng tránh sang bên phải | 5 | 0 | 0 |

### 3.3. Làm sạch nhãn

*Bảng 7. Các việc đã làm khi sửa nhãn.*

| Việc | Chi tiết |
|---|---|
| Loại 25 ảnh nhãn rỗng | Một số ảnh có biển nhỏ chưa gán nhãn, nên không dùng làm ảnh nền |
| Xoá 2 box chồng khít khác lớp | Cùng một biển gán hai lớp |
| Sửa 1 box vượt khung ảnh | |
| Xoay lại 39 ảnh | Ảnh dọc bị xoay 90° cả khung; xoay ảnh và đổi toạ độ box theo |
| Xem bằng mắt 683 box nghi ngờ | 599 đúng, 80 không rõ (giữ nhãn), 4 sai (xoá hoặc đổi lớp) |

### 3.4. Chia theo nhóm frame

**Vấn đề.** Ảnh đánh số liền nhau là các frame của video, hai frame liền nhau gần như giống hệt. Cách chia gốc của bộ dữ liệu chia ngẫu nhiên từng ảnh, nên 612/639 ảnh test có ảnh train liền số. Điểm test khi đó đo khả năng nhớ cảnh, không đo khả năng nhận biển ở cảnh mới. GTSRB cũng chia theo chuỗi ảnh của cùng một biển vì lý do này (Stallkamp và cộng sự 2011); Barz và Denzler (2020) cho thấy ảnh gần trùng giữa train và test làm điểm test bị thổi phồng.

**Cách làm.**
1. Tính độ giống nhau giữa các ảnh (tương quan của ảnh xám thu nhỏ).
2. Cắt nhóm khi hai ảnh liền số khác nhau rõ; gộp hai nhóm nếu có cặp ảnh gần trùng (cùng cảnh quay lại).
3. Gán **nguyên nhóm** vào một tập, sao cho mọi lớp có ở train và tỉ lệ gần 70/15/15.

*Bảng 8. Số ảnh, số box và số lớp ở ba tập.*

| | Số ảnh | Box | Số lớp có mặt |
|---|---:|---:|---:|
| train | 2138 | 5621 | 52 |
| val | 474 | 1078 | **35** |
| test | 579 | 1630 | **41** |

**Cái giá:**
- **11 lớp chỉ có ở train** (15, 21, 24, 27, 28, 29, 42, 44, 47, 48, 51): mỗi lớp chỉ xuất hiện trong đúng một nhóm frame, nên toàn bộ box của lớp đó phải nằm ở train.
- **6 lớp có ở test nhưng không có ở val** (11, 20, 33, 38, 43, 50).

---

## 4. Kiến thức nền

Chương này tóm tắt các khái niệm dùng ở chương 5 và 6.

### 4.1. Lớp tích chập và pooling

Lớp tích chập trượt một bộ lọc F×F trên ảnh đầu vào; cùng một bộ lọc dùng chung ở mọi vị trí, nên số tham số không phụ thuộc cỡ ảnh (LeCun và cộng sự 1998). Max pooling lấy giá trị lớn nhất trong mỗi ô 2×2, giảm cạnh đi một nửa, không có tham số. Các công thức dùng cho mọi bảng ở chương 5 (N: cạnh ảnh, F: cỡ bộ lọc, S: stride, P: padding, C: số kênh):

Kích thước đầu ra của conv hoặc pooling:

$$N_{\text{ra}} = \frac{N_{\text{vào}} + 2P - F}{S} + 1$$

Số tham số của lớp conv (bỏ số 1 nếu conv không có bias) và của lớp Linear:

$$\text{Tham số}_{\text{conv}} = (F \cdot F \cdot C_{\text{vào}} + 1) \cdot C_{\text{ra}}, \qquad \text{Tham số}_{\text{Linear}} = (n_{\text{vào}} + 1) \cdot n_{\text{ra}}$$

Receptive field, tính lần lượt qua từng lớp, bắt đầu với $r = 1$, $j = 1$ ($j$ là khoảng cách giữa hai điểm liền nhau của đầu ra, đo bằng pixel ảnh gốc):

$$r_{\text{ra}} = r_{\text{vào}} + (F - 1) \cdot j_{\text{vào}}, \qquad j_{\text{ra}} = j_{\text{vào}} \cdot S$$

Receptive field (RF) là vùng ảnh gốc mà một điểm đầu ra "nhìn thấy". Hai conv 3×3 liền nhau có cùng RF 5 như một conv 5×5 nhưng ít trọng số hơn và có thêm một lần phi tuyến; đây là lập luận của VGG (Simonyan và Zisserman 2014).

### 4.2. Hàm kích hoạt, lớp FC, global average pooling

- **ReLU** $f(x) = \max(0, x)$ không bão hoà ở vùng dương, nên gradient không bị triệt tiêu như sigmoid hay tanh (Nair và Hinton 2010). **LeakyReLU** cho phần âm một độ dốc nhỏ (Maas và cộng sự 2013); **Swish/SiLU** $f(x) = x \cdot \text{sigmoid}(x)$ là hàm trơn (Ramachandran và cộng sự 2017).
- **Lớp FC (Linear)** nối mọi đầu vào với mọi đầu ra, nên thường chiếm phần lớn tham số.
- **Global average pooling (GAP)** lấy trung bình mỗi kênh trên toàn bản đồ đặc trưng, không có tham số; dùng thay cho lớp FC lớn (Lin, Chen và Yan 2014).
- **Softmax và cross-entropy:** lớp cuối cho 52 điểm (logit); softmax đổi thành xác suất, cross-entropy là −log xác suất của lớp đúng.

### 4.3. BatchNorm

BatchNorm chuẩn hoá đầu ra mỗi kênh về trung bình 0, phương sai 1 theo batch, rồi co giãn và dịch bằng hai tham số học được γ, β (Ioffe và Szegedy 2015). BatchNorm2d(C) có 2C tham số và lưu thêm running mean, running var.
- **Lúc train:** dùng trung bình và phương sai của batch hiện tại, đồng thời cập nhật running mean, running var.
- **Lúc suy diễn:** dùng running mean, running var, nên kết quả một ảnh không phụ thuộc các ảnh khác.
- Conv đặt ngay trước BN không cần bias, vì BN trừ trung bình làm mất bias.

### 4.4. Overfitting, dropout, tăng cường dữ liệu

Overfitting là khi mạng khớp train rất tốt nhưng kém trên dữ liệu chưa thấy: train loss tiếp tục giảm trong khi val loss tăng.
- **Dropout** đặt ngẫu nhiên một phần nơ-ron về 0 lúc train (xác suất p) và nhân phần còn lại với $1/(1 - p)$; lúc suy diễn không làm gì (Srivastava và cộng sự 2014).
- **Tăng cường dữ liệu** biến đổi ngẫu nhiên ảnh train (xoay nhẹ, dịch, co giãn, đổi độ sáng) để mạng thấy nhiều biến thể hơn. Ở đây **không lật ảnh**, vì nhiều cặp biển chỉ khác nhau ở chiều trái/phải.

### 4.5. Kết nối tắt và hiện tượng suy biến

Mạng trơn càng sâu có thể càng khó tối ưu: mạng sâu hơn cho lỗi **trên train** cao hơn mạng nông, gọi là suy biến (degradation). Đây là vấn đề tối ưu, khác overfitting. Kết nối tắt cho mỗi khối học phần dư: $y = F(x) + x$. Muốn khối "không làm gì" thì chỉ cần F về 0, dễ hơn học ánh xạ đồng nhất qua nhiều lớp (He và cộng sự 2016). Khi số kênh hoặc kích thước đổi, nhánh tắt dùng conv 1×1.

### 4.6. Khởi tạo trọng số

Trọng số ban đầu quá nhỏ làm tín hiệu nhỏ dần qua từng lớp, quá lớn làm tín hiệu tăng vọt. Dưới đây $n_{\text{vào}}$, $n_{\text{ra}}$ là số đầu vào, đầu ra của một nơ-ron; với conv, $n_{\text{vào}} = F \cdot F \cdot C_{\text{vào}}$.
- **Xavier:** phương sai $2/(n_{\text{vào}} + n_{\text{ra}})$, giữ phương sai tín hiệu ổn định cho hàm kích hoạt đối xứng (Glorot và Bengio 2010).
- **He:** phương sai $2/n_{\text{vào}}$, bù cho việc ReLU cắt mất nửa âm (He và cộng sự 2015).
- PyTorch mặc định dùng phân phối đều với phương sai $1/(3 n_{\text{vào}})$.

### 4.7. Thuật toán tối ưu và lịch learning rate

- **SGD với momentum** cộng dồn hướng của các bước trước để đi nhanh và ổn định hơn (Sutskever và cộng sự 2013).
- **Adam** tự điều chỉnh bước cho từng tham số theo trung bình động của gradient và bình phương gradient (Kingma và Ba 2015).
- **AdamW** tách weight decay ra khỏi bước cập nhật gradient của Adam (Loshchilov và Hutter 2019).
- **Lịch lr:** giữ nguyên, giảm theo bậc (step), giảm theo hàm cosine (Loshchilov và Hutter 2017) hoặc giảm tuyến tính. lr lớn học nhanh nhưng dao động; lr nhỏ ổn định nhưng chậm.

### 4.8. Ensemble và phát hiện vật thể

- **Ensemble** lấy trung bình xác suất của nhiều mạng; các mạng sai ở chỗ khác nhau nên trung bình thường tốt hơn từng mạng (Dietterich 2000).
- **YOLO** là bộ phát hiện một giai đoạn: một mạng dự đoán cùng lúc vị trí box và lớp trên lưới các ô (Redmon và cộng sự 2016). YOLOv8 gồm backbone trích đặc trưng, neck trộn đặc trưng nhiều tỉ lệ, và head dự đoán box, lớp ở 3 tỉ lệ (Jocher và cộng sự 2023).
- **IoU** là diện tích phần giao chia diện tích phần hợp của box dự đoán và box thật. Một dự đoán đúng khi đúng lớp và IoU vượt ngưỡng. **AP** là diện tích dưới đường precision–recall của một lớp; **mAP50** lấy trung bình AP các lớp ở ngưỡng IoU 0,5; **mAP50-95** lấy trung bình thêm trên các ngưỡng 0,5 đến 0,95 (Lin và cộng sự 2014).
- **MSP** (xác suất softmax lớn nhất) là cách đơn giản để đo mạng tự tin đến đâu; dùng ngưỡng MSP để loại ảnh lạ là cách làm cơ bản (Hendrycks và Gimpel 2017).

---

## 5. Xây dựng mạng và thí nghiệm

### 5.1. Cách làm

**Đầu vào của mạng phân loại.** Mỗi box được cắt thành ảnh vuông, tâm là tâm box, cạnh bằng 1,2 lần cạnh dài box (để biển không bị méo), rồi đưa về 64×64. Có 5621 ảnh cắt train, 1078 val, 1630 test. Ảnh được chuẩn hoá bằng mean và std tính trên train. Cách này chỉ dùng cho mạng phân loại; YOLO nhận nguyên khung hình.

**Vì sao 64×64.** Cạnh dài của box có trung vị 36 px, nên ảnh cắt (cạnh bằng 1,2 lần cạnh dài box) có cạnh ≤ 64 px ở 71,4% số biển. Đưa về 64×64 thì chỉ 28,6% số ảnh cắt bị thu nhỏ (mất chi tiết); phần còn lại được giữ nguyên hoặc phóng to. Nếu dùng 32×32 như LeNet-5 gốc thì 67,9% số ảnh cắt bị thu nhỏ. Ảnh lớn hơn 64×64 thì với phần lớn biển chỉ là phóng to thêm, tốn tính toán mà không thêm thông tin.

**Các quy ước dùng chung cho các mạng từ VGG trở đi** (LeNet giữ cấu trúc gốc: conv 5×5 không padding, 6 và 16 kênh):
- Conv 3×3, padding 1: giữ nguyên cạnh ảnh. Chỉ max pooling (VGG) hoặc conv stride 2 (mạng trơn, ResNet) mới làm cạnh giảm một nửa.
- Mỗi lần cạnh giảm một nửa thì số kênh tăng gấp đôi (32 → 64 → 128 → 256), theo VGG và ResNet. Lý do: giữ số phép tính của mỗi tầng gần như nhau (He và cộng sự 2016, mục 3.3). Đo trên mạng trơn 9 conv: tầng 2, 3, 4 đều tốn 56,6 triệu phép nhân-cộng mỗi ảnh.
- Số kênh khởi đầu 32 được giữ cố định ở các mạng này; nhóm không thử độ rộng khác.
- Conv đặt ngay trước BatchNorm thì bỏ bias (mục 4.3).

**Cấu hình chung:** Adam, lr 1e-3, batch 128, 30 epoch, cross-entropy, train trên GPU của MacBook M2. Chọn epoch có val macro-F1 cao nhất.

**Quy tắc thí nghiệm, đặt trước khi chạy:**
- Mỗi bước đổi một yếu tố; mỗi cấu hình chạy 3 seed.
- Chọn cấu hình theo val macro-F1 trung bình cao nhất. Chênh lệch nhỏ hơn độ lệch chuẩn thì coi là hoà, chọn bản có độ lệch chuẩn nhỏ hơn.
- Test chỉ chấm một lần, cho danh sách cấu hình đã chốt trước.

Mọi số tham số dưới đây được tính tay theo công thức ở mục 4.1, rồi kiểm lại bằng PyTorch, khớp hết.

### 5.2. LeNet

*Bảng 9. LeNet: đầu ra, số tham số và receptive field (RF) từng lớp.*

| # | Lớp | Đầu ra | Tham số | RF |
|---|---|---|---:|---:|
| 0 | Đầu vào | 3×64×64 | | 1 |
| 1 | Conv 5×5, 3→6 + ReLU | 6×60×60 | (5·5·3 + 1)·6 = 456 | 5 |
| 2 | MaxPool 2 | 6×30×30 | 0 | 6 |
| 3 | Conv 5×5, 6→16 + ReLU | 16×26×26 | (5·5·6 + 1)·16 = 2.416 | 14 |
| 4 | MaxPool 2 | 16×13×13 | 0 | 16 |
| 5 | Flatten | 2704 | 0 | |
| 6 | Linear 2704→120 + ReLU | 120 | 2705·120 = **324.600** | |
| 7 | Linear 120→84 + ReLU | 84 | 121·84 = 10.164 | |
| 8 | Linear 84→52 | 52 | 85·52 = 4.420 | |
| | **Tổng** | | **342.056** | |

- Phần conv chỉ có 2.872 tham số; riêng Linear 2704→120 chiếm 94,9%.
- RF cuối phần conv là 16, mỗi đặc trưng chỉ nhìn một phần tư cạnh ảnh.
- So với LeNet-5 gốc (LeCun và cộng sự 1998): nhận ảnh màu 64×64 thay vì ảnh xám 32×32, dùng ReLU thay tanh, max pool thay cho lấy mẫu trung bình, ra 52 lớp.

**Kết quả** (val): macro-F1 **0,6087 ± 0,0310**.

### 5.3. VGG nhỏ

3 khối [conv 3×3 → ReLU → conv 3×3 → ReLU → max pool 2] với 32, 64, 128 kênh, rồi FC 256 → FC 52.

*Bảng 10. VGG nhỏ: đầu ra, số tham số và receptive field từng lớp.*

| # | Lớp | Đầu ra | Tham số | RF |
|---|---|---|---:|---:|
| 1 | Conv 3×3, 3→32 | 32×64×64 | 896 | 3 |
| 2 | Conv 3×3, 32→32 | 32×64×64 | 9.248 | 5 |
| 3 | MaxPool 2 | 32×32×32 | 0 | 6 |
| 4 | Conv 3×3, 32→64 | 64×32×32 | 18.496 | 10 |
| 5 | Conv 3×3, 64→64 | 64×32×32 | 36.928 | 14 |
| 6 | MaxPool 2 | 64×16×16 | 0 | 16 |
| 7 | Conv 3×3, 64→128 | 128×16×16 | 73.856 | 24 |
| 8 | Conv 3×3, 128→128 | 128×16×16 | 147.584 | 32 |
| 9 | MaxPool 2 | 128×8×8 | 0 | 36 |
| 10 | Linear 8192→256 | 256 | **2.097.408** | |
| 11 | Linear 256→52 | 52 | 13.364 | |
| | **Tổng** | | **2.397.780** | |

- Hai conv 3×3 (32→32 kênh) có 18.496 tham số, một conv 5×5 cùng RF có 25.632: ít hơn 28%.
- Linear 8192→256 vẫn chiếm 87,5% tham số.

**Kết quả** (val): **0,5799 ± 0,0263**, không hơn LeNet dù gấp 7 lần tham số. Mạng **overfitting nặng**: train acc khoảng 0,998 trong khi val acc 0,77; val loss thấp nhất ở epoch 2–4 rồi tăng lại (Hình 2).

![Hình 2](hinh_v2/h1_a0_a1_a2.png)

*Hình 2. Đường liền là trung bình 3 seed, dải mờ là khoảng từ seed thấp nhất đến cao nhất. Train loss về gần 0, val loss không giảm theo.*

### 5.4. VGG + BatchNorm

Chỉ đổi một yếu tố so với VGG nhỏ: mỗi conv thành [conv 3×3 không bias → BatchNorm → ReLU]. Kích thước đầu ra, receptive field và phần FC giữ nguyên.

*Bảng 11. VGG + BatchNorm: đầu ra và số tham số từng khối.*

| Phần | Đầu ra | Conv (không bias) | BN (γ, β) |
|---|---|---:|---:|
| Khối 1: 2 × [conv 3×3 → BN → ReLU], 3→32→32, rồi MaxPool 2 | 32×32×32 | 864 + 9.216 | 64 + 64 |
| Khối 2: như trên, 32→64→64 | 64×16×16 | 18.432 + 36.864 | 128 + 128 |
| Khối 3: như trên, 64→128→128 | 128×8×8 | 73.728 + 147.456 | 256 + 256 |
| Flatten, FC 8192→256, FC 256→52 (như VGG nhỏ) | 52 | FC: 2.110.772 | |
| **Tổng 2.398.228** | | 286.560 | 896 |

- So với VGG nhỏ: bỏ 448 bias, thêm 896 tham số γ, β; tổng chỉ tăng 448 (0,02%). Nếu kết quả khác thì là do cách chuẩn hoá, không phải do thêm tham số.
- Mỗi BN còn lưu running mean, running var (896 số, không học bằng gradient), dùng lúc suy diễn (mục 4.3).

**Kết quả** (val): **0,6044 ± 0,0141**. Độ lệch chuẩn giảm gần một nửa so với VGG nhỏ, và mạng hội tụ nhanh hơn: val macro-F1 sau epoch đầu là 0,306, so với 0,184. Overfitting vẫn còn: khoảng cách train acc − val acc là 0,227.

### 5.5. Dropout và tăng cường dữ liệu

Xuất phát từ VGG + BatchNorm, thử ba bản: thêm dropout (p = 0,5, trước lớp FC cuối); thêm tăng cường dữ liệu (xoay ±10°, dịch 10%, co giãn 0,9–1,1, đổi độ sáng và tương phản, không lật); và cả hai.

*Bảng 12. Dropout và tăng cường dữ liệu trên VGG + BN (val, 35 lớp).*

| Bản | Val macro-F1 | Train acc − val acc (đo sạch) |
|---|---|---|
| VGG + BN | 0,6044 ± 0,0141 | 0,228 |
| + dropout | 0,6513 ± 0,0075 | 0,213 |
| **+ tăng cường** | **0,6825 ± 0,0360** | 0,205 |
| + cả hai | 0,6429 ± 0,0385 | 0,185 |

"Đo sạch" là chấm lại train ở chế độ suy diễn, không tăng cường.

![Hình 3](hinh_v2/h2_a3.png)

*Hình 3. Dropout và tăng cường dữ liệu. Bản dùng cả hai (vàng) có train loss cao nhất, chưa học xong ở epoch 30.*

- Cả ba bản đều hơn VGG + BN; tăng cường hơn 0,078.
- Khoảng cách train và val chỉ giảm từ 0,228 xuống 0,185: overfitting giảm nhưng chưa hết.
- Theo quy tắc, "+ tăng cường" và "+ dropout" hoà; nhóm chọn **tăng cường** vì nó hơn ở cả 3 seed và áp dụng được cho mọi mạng sau, còn dropout gắn với lớp FC lớn mà bước sau bỏ đi.

### 5.6. Mạng trơn và ResNet 9 conv

**Câu hỏi của bước này:** mạng trơn sâu hơn có tệ hơn ngay trên train không (suy biến, mục 4.5), và kết nối tắt có sửa được không? Để trả lời, nhóm xây ba mạng cùng khung, mỗi cặp chỉ khác một yếu tố:
- Mạng trơn 5 conv và mạng trơn 9 conv chỉ khác độ sâu.
- Mạng trơn 9 conv và ResNet 9 conv chỉ khác kết nối tắt.

**Khung chung:** conv đầu 3→32; bốn tầng 32, 64, 128, 256 kênh; tầng 2–4 giảm cạnh bằng conv stride 2 (64 → 32 → 16 → 8); global average pooling → FC 256→52.
- **Conv stride 2 thay cho max pooling:** như ResNet (He và cộng sự 2016, mục 3.3), mạng tự học cách thu nhỏ thay vì luôn lấy giá trị lớn nhất.
- **Bốn tầng:** cạnh cuối là 8, và receptive field cuối của mạng 9 conv là 49 px, phủ phần lớn ảnh 64×64.
- **GAP thay cho FC 8192→256:** bỏ 2,1 triệu tham số FC, để số tham số nằm ở phần conv, là phần bước này muốn so.
- So với VGG, khung này đổi nhiều thứ cùng lúc (stride 2, GAP, bốn tầng). Vì vậy so sánh sạch là giữa ba mạng cùng khung, không phải giữa VGG và ResNet.

*Bảng 13. Ba mạng cùng khung: cấu trúc, số tham số và kết quả trên val.*

| Mạng | Mỗi tầng | Số conv | Tham số | Val macro-F1 |
|---|---|---:|---:|---|
| Mạng trơn 5 conv | 1 conv + BN + ReLU | 5 | 411.540 | 0,5175 ± 0,0182 |
| Mạng trơn 9 conv | 2 conv + BN + ReLU | 9 | 1.195.860 | 0,6605 ± 0,0244 |
| **ResNet 9 conv** | 1 khối 2 conv + kết nối tắt | 9 | 1.239.764 | **0,6517 ± 0,0139** |

*Bảng 14. Mạng trơn 9 conv từng lớp (mọi conv 3×3, padding 1, có BN ngay sau).*

| # | Lớp | Đầu ra | Tham số (conv + BN) | RF |
|---|---|---|---:|---:|
| 1 | Conv 3→32, stride 1 | 32×64×64 | 864 + 64 | 3 |
| 2–3 | Tầng 1: 2 conv 32→32 | 32×64×64 | 2 × (9.216 + 64) | 7 |
| 4–5 | Tầng 2: conv 32→64 stride 2, conv 64→64 | 64×32×32 | 18.560 + 36.992 | 13 |
| 6–7 | Tầng 3: conv 64→128 stride 2, conv 128→128 | 128×16×16 | 73.984 + 147.712 | 25 |
| 8–9 | Tầng 4: conv 128→256 stride 2, conv 256→256 | 256×8×8 | 295.424 + 590.336 | 49 |
| 10 | Global average pooling | 256 | 0 | |
| 11 | FC 256→52 | 52 | 13.364 | |
| | **Tổng** | | **1.195.860** | |

- Nhờ GAP, lớp FC cuối chỉ còn 13.364 tham số, thay cho 2,1 triệu ở VGG; 98,7% tham số nằm ở conv.
- **Mạng trơn 5 conv** chỉ giữ conv đầu của mỗi tầng (lớp 1, 2, 4, 6, 8 ở Bảng 14): conv 397.152 + BN 1.024 + FC 13.364 = **411.540** tham số. Receptive field cuối chỉ 19 px, so với 49 px của mạng 9 conv.

**ResNet 9 conv (mạng chốt).** Giữ nguyên 9 conv của mạng trơn 9 conv, ghép hai conv của mỗi tầng thành một **khối dư** và thêm nhánh tắt (Bảng 15, Hình 4):

*Bảng 15. ResNet 9 conv: nhánh chính, nhánh tắt và số tham số từng tầng.*

| Phần | Nhánh chính: conv + BN | Nhánh tắt | Đầu ra | Tham số |
|---|---|---|---|---:|
| Conv đầu 3→32 + BN + ReLU | 864 + 64 | | 32×64×64 | 928 |
| Tầng 1: khối dư, 32→32 | (9.216 + 64) + (9.216 + 64) | x, giữ nguyên (0) | 32×64×64 | 18.560 |
| Tầng 2: khối dư, 32→64, stride 2 | (18.432 + 128) + (36.864 + 128) | conv 1×1 s2 + BN: 2.048 + 128 | 64×32×32 | 57.728 |
| Tầng 3: khối dư, 64→128, stride 2 | (73.728 + 256) + (147.456 + 256) | 8.192 + 256 | 128×16×16 | 230.144 |
| Tầng 4: khối dư, 128→256, stride 2 | (294.912 + 512) + (589.824 + 512) | 32.768 + 512 | 256×8×8 | 919.040 |
| GAP → FC 256→52 | | | 52 | 13.364 |
| **Tổng** | | **43.904** | | **1.239.764** |

- **Mỗi khối dư** tính $y = \text{ReLU}(F(x) + \text{tắt}(x))$, trong đó $F$ là conv 3×3 → BN → ReLU → conv 3×3 → BN. ReLU cuối đặt sau phép cộng, như bài báo ResNet. Phép cộng không có tham số.
- **Nhánh tắt:** tầng 1 không đổi số kênh và cạnh, nên cộng thẳng x. Tầng 2–4 đổi cả hai, nên x phải qua conv 1×1 stride 2 + BN để cùng kích thước (He và cộng sự 2016 gọi là phương án B).
- Nhánh tắt thêm 43.904 tham số, tức 3,7% so với mạng trơn 9 conv. Đây là khác biệt thứ hai, nhỏ, giữa hai mạng.
- **Mỗi tầng một khối dư** để có đúng 9 conv như mạng trơn 9 conv.
- Một ảnh tốn khoảng 255 triệu phép nhân-cộng, so với 249 triệu của mạng trơn 9 conv.

![Hình 4](hinh_v2/h16_resnet9.png)

*Hình 4. (a) Toàn mạng ResNet 9 conv, kích thước đầu ra và số tham số từng phần. (b) và (c) Tầng 2 của mạng trơn 9 conv và của ResNet 9 conv: cùng hai conv 3×3, ResNet thêm nhánh tắt conv 1×1.*

**Kết quả:**
- **Ở 9 conv chưa có suy biến:** mạng trơn 9 conv có train loss thấp hơn mạng trơn 5 conv ở mọi epoch (0,029 so với 0,174 ở epoch 30). Kết nối tắt chỉ giúp hội tụ nhanh hơn ở vài epoch đầu.
- **Chọn ResNet 9 conv làm mạng chốt:** VGG-BN + tăng cường, mạng trơn 9 conv và ResNet 9 conv hoà trên val; ResNet 9 conv có độ lệch chuẩn nhỏ nhất và chỉ có một nửa số tham số của VGG.

### 5.7. Optimizer và lịch learning rate

Trên ResNet 9 conv, đổi optimizer trước, rồi đổi lịch lr cho optimizer thắng.

*Bảng 16. So sánh optimizer và lịch learning rate trên ResNet 9 conv (val, 35 lớp).*

| Optimizer | Val macro-F1 | | Lịch lr (Adam 1e-3) | Val macro-F1 |
|---|---|---|---|---|
| **Adam 1e-3** | **0,6517 ± 0,0139** | | **không đổi** | **0,6517 ± 0,0139** |
| SGD 0,01, momentum 0,9 | 0,5675 ± 0,0134 | | step | 0,6089 ± 0,0158 |
| Adam 5e-4 | 0,6489 ± 0,0159 | | cosine | 0,6316 ± 0,0232 |
| AdamW 1e-3, wd 0,01 | 0,6568 ± 0,0430 | | linear | 0,6444 ± 0,0215 |

- Adam 1e-3 với lr không đổi thắng theo quy tắc. SGD 0,01 học chậm hơn hẳn và chưa xong ở 30 epoch.
- Giảm lr (cosine, linear) làm val dao động ít hơn 2–3 lần, nhưng điểm cao nhất không hơn.
- **Mức nhiễu:** AdamW với wd 0,01 cho train loss gần như giống hệt Adam, vậy mà val macro-F1 từng seed lệch tới ±0,04. Các mức chênh dưới khoảng 0,04 phần lớn là nhiễu.

### 5.8. Ensemble

Lấy trung bình xác suất softmax của 3 mạng. Thành viên chốt trước khi chạy.

*Bảng 17. Hai cách ghép ensemble (val, 35 lớp).*

| Ensemble | Val macro-F1 | Tham số |
|---|---|---:|
| 3 seed của ResNet 9 conv | 0,6734 | 3.719.292 |
| 3 kiến trúc (VGG-BN + tăng cường, mạng trơn 9 conv, ResNet 9 conv) | **0,6954 ± 0,0287** | 4.833.852 |

Ensemble hơn trung bình các thành viên 0,018–0,039, đổi lại phải train và chạy 3 mạng.

### 5.9. Thử thêm sau khi chấm test

Phần này làm sau khi đã chấm test, nên **chỉ báo val** và không đổi mạng chốt (Hình 5).

- **Khởi tạo** (mục 4.6): He 0,6305, Xavier 0,6643, so với mặc định 0,6517: hoà. Khởi tạo chuẩn N(0; 0,01) kém 0,047 và học chậm hơn. Trên VGG không có BatchNorm, khởi tạo này làm gradient ở conv đầu chỉ còn khoảng 6·10⁻⁶; BatchNorm làm cách khởi tạo bớt quan trọng.
- **Hàm kích hoạt:** LeakyReLU 0,6683 hoà với ReLU; Swish 0,6970, hơn 0,045 nhưng chưa chắc với 3 seed.
- **Mạng 33 conv:** ở 9 conv chưa thấy suy biến, nên nhóm thử mạng sâu hơn hẳn. Cùng khung bốn tầng 32–256 kênh, nhưng số khối mỗi tầng là 3, 4, 6, 3 như ResNet-34 (He và cộng sự 2016, Bảng 1): 1 + 2·16 = 33 conv 3×3. Khối đầu của tầng 2–4 có stride 2. Nhánh tắt conv 1×1 chỉ có ở ba khối đó, nên vẫn chỉ thêm 43.904 tham số.

  *Bảng 18. Hai mạng 33 conv.*

  | Mạng | Tham số | Phép nhân-cộng mỗi ảnh | Train loss sạch | Val macro-F1 |
  |---|---:|---:|---:|---|
  | Mạng trơn 33 conv | 5.293.396 | 1,15 tỉ | 0,094 | 0,7272 ± 0,1011 |
  | ResNet 33 conv | 5.337.300 | 1,16 tỉ | 0,037 | 0,7367 ± 0,0384 |

  Mạng trơn 33 conv **có suy biến**: train loss sạch 0,094, cao hơn 0,015 của mạng trơn 9 conv. ResNet 33 conv thì không. Mạng trơn 33 conv còn dao động rất mạnh giữa các seed (độ lệch chuẩn 0,10). Trên val, ResNet 33 conv đạt 0,737, cao hơn mạng chốt (Hình 6).
- **Đổi cách chia tập** (chạy lại thuật toán chia với 2 seed khác): test macro-F1 0,497 / 0,522 / 0,516, chênh nhau không hơn chênh giữa các seed.

![Hình 5](hinh_v2/h14_lam_them.png)

*Hình 5. Trái: các bản thử thêm trên ResNet 9 conv (val, 35 lớp). Phải: ba cách chia tập.*

![Hình 6](hinh_v2/h9_a4_rat_sau.png)

*Hình 6. Mạng trơn 33 conv (cam) có train loss cao hơn hẳn mạng trơn 9 conv ở mọi epoch; ResNet 33 conv (vàng) thì không.*

### 5.10. YOLOv8s

*Bảng 19. Cấu hình train YOLOv8s.*

| Phần | Giá trị |
|---|---|
| Mạng | YOLOv8s tạo từ `yolov8s.yaml`, khởi tạo ngẫu nhiên; 11.155.724 tham số |
| Ảnh | Cỡ 960, không lật |
| Huấn luyện | SGD lr 0,01, momentum 0,937, batch 16, 100 epoch, 3 seed, GPU Tesla T4 trên Kaggle |

**Kiến trúc.** YOLOv8s là bản "s" của cấu hình `yolov8.yaml` (độ sâu 0,33 và độ rộng 0,50 so với cấu hình gốc, tức bản "l"). Mạng gồm ba phần:

*Bảng 20. Kiến trúc YOLOv8s: ba phần và số tham số.*

| Phần | Làm gì | Gồm | Tham số |
|---|---|---|---:|
| Backbone | Trích đặc trưng, thu nhỏ ảnh 5 lần stride 2 (960 → 30) | Conv 3×3 stride 2 xen kẽ khối C2f; SPPF ở cuối | 5.079.712 |
| Neck | Trộn đặc trưng ở 3 tỉ lệ: phóng to rồi ghép với đặc trưng nông hơn, sau đó thu nhỏ rồi ghép lại | Upsample, Concat, C2f, conv stride 2 | 3.939.840 |
| Head (Detect) | Mỗi ô của 3 lưới dự đoán box và điểm của 52 lớp, bằng hai nhánh riêng | Ở mỗi tỉ lệ một nhánh box và một nhánh lớp; cộng cả 3 tỉ lệ: box 639.936, lớp 1.496.220, và 16 trọng số cố định của DFL | 2.136.172 |
| **Tổng** | | | **11.155.724** |

- **C2f:** chia kênh làm hai, cho một nửa qua một hay hai khối bottleneck (ở backbone có kết nối tắt), rồi nối mọi đầu ra lại. **SPPF:** max pool 5×5 ba lần liên tiếp rồi nối lại, để mỗi điểm nhìn được vùng rộng hơn.
- **Ba lưới đầu ra** ở cỡ 960: 120×120 (bước 8 px), 60×60 (16 px) và 30×30 (32 px), tổng 18.900 ô. Lưới bước 8 lo biển nhỏ, lưới bước 32 lo biển lớn.
- **Không dùng anchor:** mỗi ô dự đoán khoảng cách từ tâm ô tới 4 cạnh box. Mỗi khoảng cách được dự đoán dưới dạng phân phối trên 16 giá trị (DFL), nên nhánh box ra 64 kênh; nhánh lớp ra 52 kênh.
- Các con số trên lấy bằng cách dựng mạng từ `yolov8s.yaml` với 52 lớp trong Ultralytics 8.4.191, không tải trọng số.

**Ghi chú về cách train:**
- Chọn cỡ ảnh 960 vì ở 640, gần 10% box có cạnh ngắn dưới 8 px, nhỏ hơn một ô của lưới nhỏ nhất (bước 8 px).
- Ultralytics tự tải một bộ trọng số đã học trước để kiểm tra chế độ fp16; nhóm tắt bước này để không dùng trọng số nào có sẵn.

---

## 6. Kết quả trên test và phân tích

### 6.1. Mạng phân loại

Test chấm một lần, macro-F1 trên 41 lớp.

*Bảng 21. Kết quả các mạng phân loại trên val và test (macro-F1).*

| Mạng | Tham số | Val (35 lớp) | **Test (41 lớp)** |
|---|---:|---|---|
| LeNet | 342.056 | 0,6087 ± 0,0310 | 0,4341 ± 0,0094 |
| VGG nhỏ | 2.397.780 | 0,5799 ± 0,0263 | 0,4429 ± 0,0061 |
| VGG + BN | 2.398.228 | 0,6044 ± 0,0141 | 0,4667 ± 0,0408 |
| VGG-BN + tăng cường | 2.398.228 | 0,6825 ± 0,0360 | 0,4972 ± 0,0505 |
| **ResNet 9 conv** (mạng chốt) | 1.239.764 | 0,6517 ± 0,0139 | **0,4969 ± 0,0306** |
| Ensemble 3 seed | 3.719.292 | 0,6734 | 0,5190 |
| **Ensemble 3 kiến trúc** | 4.833.852 | 0,6954 ± 0,0287 | **0,5439 ± 0,0437** |

![Hình 7](hinh_v2/h5_val_test.png)

*Hình 7. Val (35 lớp) và test (41 lớp) macro-F1. Thanh sai số là ± một độ lệch chuẩn qua 3 seed.*

- Test tăng gần như theo thứ tự xây mạng, nhưng mỗi bước liền kề chỉ hơn nhau cỡ một độ lệch chuẩn.
- **Test thấp hơn val 0,14–0,19 ở mọi mạng:** 6 lớp có ở test mà không có ở val; test là các cảnh khác val; và val được chọn ở điểm cao nhất của một đường dao động nên lạc quan.

### 6.2. YOLOv8s

*Bảng 22. Kết quả YOLOv8s trên val và test, từng seed.*

| Seed | Val mAP50-95 (35 lớp) | Test mAP50 | **Test mAP50-95 (41 lớp)** | Test precision | Test recall |
|---|---|---|---|---|---|
| 0 | 0,4772 | 0,5027 | 0,3813 | 0,768 | 0,399 |
| 1 | 0,4502 | 0,4391 | 0,3186 | 0,730 | 0,381 |
| 2 | 0,4706 | 0,4628 | 0,3284 | 0,599 | 0,422 |
| **TB ± std** | 0,466 ± 0,014 | 0,468 ± 0,032 | **0,343 ± 0,034** | 0,699 ± 0,089 | 0,401 ± 0,020 |

![Hình 8](hinh_v2/h8_b0.png)

*Hình 8. YOLOv8s: val mAP50-95 theo epoch (trái) và loss phân loại của train và val (phải), 3 seed.*

- Recall test chỉ 0,40: YOLOv8s bỏ sót khoảng 60% biển; biển nó báo thì phần lớn đúng (precision 0,70).
- Seed 0 cao hơn trung bình 0,038: nếu chỉ chạy một seed thì đã báo cao.
- **Hai mạng khó ở cùng những lớp:** tương quan giữa AP từng lớp của YOLOv8s và recall từng lớp của ResNet 9 conv là 0,80 (Hình 9).

![Hình 9](hinh_v2/h13_b0_vs_a4.png)

*Hình 9. Mỗi điểm là một lớp có ở test. Trục ngang: recall của ResNet 9 conv; trục dọc: AP50-95 của YOLOv8s. Số cạnh điểm là id lớp ở Bảng 6.*

### 6.3. Chia theo nhóm frame so với chia ngẫu nhiên

Train cùng mạng VGG + BN trên hai cách chia, cùng ảnh, cùng nhãn.

*Bảng 23. Cùng mạng VGG + BN trên hai cách chia dữ liệu.*

| | Chia theo nhóm frame | Chia ngẫu nhiên từng ảnh |
|---|---|---|
| Ảnh test có ảnh train liền số | 4,0% | 89,0% |
| Val macro-F1 (35 lớp chung) | 0,6044 ± 0,0141 | 0,9503 ± 0,0162 |
| **Test macro-F1 (41 lớp chung)** | **0,4667 ± 0,0408** | **0,9628 ± 0,0056** |

![Hình 10](hinh_v2/h6_tn5.png)

*Hình 10. Cùng mạng, cùng nhãn, cùng cách train, chỉ khác cách chia.*

Chia ngẫu nhiên thổi phồng điểm test thêm khoảng 0,50: mạng không nhận biển tốt hơn, nó chỉ nhớ cảnh. Khi chia ngẫu nhiên, khoảng cách train và val chỉ 0,025, nên cũng không thấy được overfitting.

### 6.4. Mạng nhầm ở đâu, vì sao

Số đứng trước tên lớp trong mục này là id lớp ở Bảng 6 (mục 3.2).

*Bảng 24. Các cặp nhầm nhiều ảnh nhất, trong số các cặp chiếm từ 40% ảnh của lớp thật (ResNet 9 conv, test, trung bình 3 seed).*

| Lớp thật → dự đoán | % ảnh của lớp thật |
|---|---|
| 13 Đi chậm → 48 Đường sắt có rào chắn | 77% |
| 18 Cấm ô tô khách và tải → 34 Cấm sơ-mi rơ-moóc | 53% |
| 30 Biển phụ xe tải → 24 Kiểm tra | 49% |
| 32 Cấm rẽ phải → 18 Cấm ô tô khách và tải | 40% |

![Hình 11](hinh_v2/h7_cm_test.png)

*Hình 11. Confusion matrix trên test của ResNet 9 conv, cộng 3 seed, chuẩn hoá theo hàng. Số đỏ ở trục ngang là lớp không có ở test.*

- Ở các nhóm biển khung tròn đỏ (cấm rẽ, cấm xe, giới hạn tốc độ), một nửa đến ba phần tư số lỗi là nhầm sang lớp cùng nhóm.
- **Cỡ ảnh không giải thích được lỗi:** box nhỏ nhất (≤ 12 px) có accuracy 0,700, box lớn nhất (> 48 px) 0,633.
- **Lỗi bám theo cảnh quay** (Hình 12): 25 lớp chỉ có 1 cảnh ở test có recall trung bình 0,42; 16 lớp có từ 2 cảnh trở lên đạt 0,82. Lớp chỉ có 1 cảnh thường đúng hết hoặc sai hết. Số mẫu thật sự của một lớp gần với số cảnh quay hơn là số ảnh.

![Hình 12](hinh_v2/h12_recall_tung_lop.png)

*Hình 12. Recall từng lớp trên test (trung bình 3 seed). Màu cam: lớp chỉ có 1 cảnh quay ở test. Trục ngang là id lớp ở Bảng 6.*

### 6.5. Ảnh không có biển

Cắt ngẫu nhiên 500 vùng nền không chạm box nào từ ảnh test, đưa qua ResNet 9 conv.
- **23–32% vùng nền bị gán một loại biển với xác suất trên 0,9** (tuỳ seed): mạng 52 lớp không có lớp "không phải biển".
- Dùng ngưỡng MSP để lọc không đủ: AUROC chỉ 0,73–0,76.

![Hình 13](hinh_v2/h15_ood_msp.png)

*Hình 13. Phân bố MSP của biển thật và vùng nền trên test, gộp 3 seed. Đường nét đứt là ngưỡng 0,9.*

### 6.6. Giao diện demo

Nhóm làm một giao diện bằng Streamlit (`demo/app.py`) để chạy thử cả hệ trên ảnh, video hoặc camera. Hệ gồm hai giai đoạn: YOLOv8s tìm vị trí biển, rồi mỗi box được cắt vuông 1,2 lần cạnh dài, đưa về 64×64 và cho ResNet 9 conv phân loại. Giao diện hiện box, loại biển và xác suất; với ảnh lấy từ tập test thì kèm nhãn thật để đối chiếu.

![Hình 14](hinh_v2/h18_demo.png)

*Hình 14. Giao diện demo trên một ảnh của tập test.*

Trong ảnh ở Hình 14, nhãn có 4 biển: hệ tìm và phân loại đúng 3 biển, bỏ sót biển phụ hình xe tải. Box R.302a ở xa bên trái không có trong nhãn. Đây là một ảnh được chọn để minh hoạ, không phải kết quả đánh giá: hệ hai giai đoạn chưa được chấm trên test (mục 8.2), và trên toàn tập test YOLOv8s bỏ sót khoảng 60% biển (mục 6.2).

---

## 7. Khó khăn và cách giải quyết

*Bảng 25. Khó khăn và cách giải quyết.*

| Khó khăn | Cách giải quyết |
|---|---|
| Ảnh test gần trùng ảnh train (frame liền nhau) | Chia lại theo nhóm frame; đo được chia ngẫu nhiên thổi phồng điểm thêm 0,50 (mục 6.3) |
| Nhãn sai, ảnh bị xoay | Sửa trên bản copy, xem bằng mắt 683 box; mỗi lần chạy ghi phiên bản nhãn |
| Nhiều lớp không có ở val hoặc test | Ghi rõ số lớp ở mọi con số; macro-F1 chỉ tính trên lớp có mặt |
| Không được dùng mạng đã học trước | Mọi mạng khởi tạo ngẫu nhiên; YOLO tạo từ file cấu hình, tắt bước tự tải trọng số |
| Nhiều lớp chỉ khác nhau ở chiều trái và phải | Không lật ảnh ở mọi mạng |
| Overfitting nặng | Tăng cường dữ liệu, dropout; đo khoảng cách train và val ở chế độ suy diễn |
| Kết quả dao động khoảng ±0,04 giữa các seed | 3 seed mỗi cấu hình, quy tắc chọn đặt trước, test chấm một lần |

---

## 8. Kết luận và hướng phát triển

### 8.1. Kết luận

1. Nhóm tự xây và train từ đầu một chuỗi mạng từ LeNet, VGG, BatchNorm đến ResNet và ensemble. Test macro-F1 (41 lớp) tăng từ 0,434 lên 0,497 với ResNet 9 conv và 0,544 với ensemble 3 kiến trúc.
2. Cách chia dữ liệu quan trọng hơn kiến trúc: chia ngẫu nhiên từng ảnh thổi phồng điểm test thêm khoảng 0,50.
3. Suy biến không xuất hiện ở 9 conv nhưng có ở mạng trơn 33 conv, và kết nối tắt sửa được.
4. Cái khó nằm ở dữ liệu: nhiều lớp chỉ có 1–4 cảnh quay, và mạng không biết từ chối ảnh không phải biển.

### 8.2. Hạn chế

- Nhóm frame được suy từ độ giống ảnh, không có video gốc, nên có thể còn một ít rò rỉ.
- 11/52 lớp không đánh giá được; nhiều lớp ở test chỉ có một cảnh, nên điểm từng lớp dao động mạnh.
- 3 seed là ít: nhiều mức chênh giữa các cấu hình nằm trong mức nhiễu khoảng ±0,04. Chọn epoch theo F1 cao nhất trên val làm số val lạc quan.
- 30 epoch cố định: một số bản (dropout cùng tăng cường, SGD, mạng trơn 33 conv) chưa học xong.
- Mạng chốt không phải bản tốt nhất trên val trong mọi bản đã thử: ResNet 33 conv (0,737) và Swish (0,697) cao hơn, nhưng chỉ được thử sau khi đã chấm test nên không đổi.
- Chưa đánh giá hệ "YOLO tìm biển rồi mạng phân loại", và chưa thử ảnh thật ngoài phân phối (ban đêm, thành phố khác).

### 8.3. Hướng phát triển

- Thu thêm cảnh quay cho các lớp chỉ có 1–4 cảnh, thêm ảnh ban đêm và trời mưa.
- Thêm lớp "không phải biển" hoặc một cách phát hiện ảnh lạ riêng.
- Đánh giá đầy đủ hệ hai bước: YOLO tìm biển, mạng phân loại gán nhãn.
- Chọn lại cấu hình (ResNet 33 conv, Swish) trên một bộ test mới, train lâu hơn 30 epoch.

---

## Tài liệu tham khảo

- Barz, Denzler (2020). Do We Train on Test Data? Purging CIFAR of Near-Duplicates. *Journal of Imaging*.
- Dietterich (2000). Ensemble Methods in Machine Learning. *Multiple Classifier Systems*, LNCS 1857.
- Glorot, Bengio (2010). Understanding the Difficulty of Training Deep Feedforward Neural Networks. *AISTATS*.
- He, Zhang, Ren, Sun (2015). Delving Deep into Rectifiers. *ICCV*.
- He, Zhang, Ren, Sun (2016). Deep Residual Learning for Image Recognition. *CVPR*.
- Hendrycks, Gimpel (2017). A Baseline for Detecting Misclassified and Out-of-Distribution Examples in Neural Networks. *ICLR*.
- Ioffe, Szegedy (2015). Batch Normalization: Accelerating Deep Network Training by Reducing Internal Covariate Shift. *ICML*.
- Jocher, Chaurasia, Qiu (2023). Ultralytics YOLOv8. https://github.com/ultralytics/ultralytics
- Kingma, Ba (2015). Adam: A Method for Stochastic Optimization. *ICLR*.
- LeCun, Bottou, Bengio, Haffner (1998). Gradient-Based Learning Applied to Document Recognition. *Proceedings of the IEEE*.
- Lin, Chen, Yan (2014). Network In Network. *ICLR*.
- Lin và cộng sự (2014). Microsoft COCO: Common Objects in Context. *ECCV*.
- Loshchilov, Hutter (2017). SGDR: Stochastic Gradient Descent with Warm Restarts. *ICLR*.
- Loshchilov, Hutter (2019). Decoupled Weight Decay Regularization. *ICLR*.
- Maas, Hannun, Ng (2013). Rectifier Nonlinearities Improve Neural Network Acoustic Models. *ICML Workshop*.
- Nair, Hinton (2010). Rectified Linear Units Improve Restricted Boltzmann Machines. *ICML*.
- Ramachandran, Zoph, Le (2017). Searching for Activation Functions. arXiv:1710.05941.
- Redmon, Divvala, Girshick, Farhadi (2016). You Only Look Once: Unified, Real-Time Object Detection. *CVPR*.
- Simonyan, Zisserman (2014). Very Deep Convolutional Networks for Large-Scale Image Recognition. arXiv:1409.1556.
- Srivastava và cộng sự (2014). Dropout: A Simple Way to Prevent Neural Networks from Overfitting. *JMLR* 15.
- Stallkamp, Schlipsing, Salmen, Igel (2011). The German Traffic Sign Recognition Benchmark. *IJCNN*.
- Sutskever, Martens, Dahl, Hinton (2013). On the Importance of Initialization and Momentum in Deep Learning. *ICML*.
- Bộ Giao thông vận tải (2019). QCVN 41:2019/BGTVT, Quy chuẩn kỹ thuật quốc gia về báo hiệu đường bộ.
