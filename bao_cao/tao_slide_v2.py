"""Dựng slide thuyết trình v2 (bao_cao/slide_v2.pptx), đi cùng báo cáo v2 (bao_cao/bao_cao_v2.md).
Các mạng gọi bằng tên mô tả (LeNet, VGG nhỏ, ResNet 9 conv...), không dùng tên A0–A7; không có slide H1–H4.
Bản slide cũ (bao_cao/slide.pptx) dựng bằng bao_cao/tao_slide.py, giữ nguyên.

Gốc: theo phong cách slide mẫu của môn học cùng giảng viên:
nền xanh navy, tiêu đề dạng "01 | ...", số liệu lớn nổi bật. Hình là các biểu đồ trong bao_cao/hinh/ (vẽ bằng
src/ve_hinh_bao_cao.py từ số liệu gốc). Mọi con số lấy từ bao_cao.md / ket_qua.csv, không có số mới.
Slide không chứa ảnh của dataset.

Dùng (từ gốc repo): python bao_cao/tao_slide_v2.py
"""
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.util import Inches, Pt

GOC = os.path.dirname(os.path.abspath(__file__))
HINH = os.path.join(GOC, "hinh_v2")
RA = os.path.join(GOC, "slide_v2.pptx")

NAVY, THE, CAM, XANH_NHAT, TRANG, MO = "0B1F3A", "15325A", "F5A623", "9CC9F0", "FFFFFF", "A9B8CC"
NEN_HINH = "FCFCFB"
TIEU_DE, THAN = "Cambria", "Calibri"
W, H = 13.333, 7.5


def bang_md(khoi):
    hang = [[c.strip() for c in d.strip().strip("|").split("|")] for d in khoi.strip().split("\n") if d.strip().startswith("|")]
    return [h for h in hang if not all(re.fullmatch(r":?-{2,}:?", c) for c in h if c)]


# thông tin lớp, thành viên và phân công lấy từ bao_cao_v2.md (nguồn duy nhất, sửa ở đó)
MD = open(os.path.join(GOC, "bao_cao_v2.md"), encoding="utf-8").read()
_dau = re.findall(r"(?:^\|.*\|\n)+", MD[:MD.index("## Tóm tắt")], flags=re.M)
THONG_TIN = {h[0]: h[1] for h in bang_md(_dau[0]) if h[0]}
THANH_VIEN = bang_md(_dau[1])[1:]  # (STT, Họ và tên, MSSV)
_pc = MD[MD.index("### Phân công và mức đóng góp"):]
PHAN_CONG = {h[0]: h[1:] for h in bang_md(re.search(r"(?:^\|.*\|\n)+", _pc, flags=re.M).group(0))[1:]}


def rgb(h):
    return RGBColor.from_string(h)


prs = Presentation()
prs.slide_width, prs.slide_height = Inches(W), Inches(H)
TRONG = prs.slide_layouts[6]
so_slide = [0]


def nen(s, mau=NAVY):
    f = s.background.fill
    f.solid()
    f.fore_color.rgb = rgb(mau)


def chu(s, x, y, w, h, doan, co=16, mau=TRANG, dam=False, font=THAN, can=PP_ALIGN.LEFT, doc=MSO_ANCHOR.TOP,
        cach=6, nghieng=False):
    """doan: chuỗi, hoặc list các đoạn; mỗi đoạn là chuỗi hoặc list (chữ, {tuỳ chọn}) để tô một phần."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = doc
    for k in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, k, 0)
    for i, d in enumerate(doan if isinstance(doan, list) else [doan]):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = can
        p.space_after = Pt(cach)
        phan = d if isinstance(d, list) else [(d, {})]
        for text, o in phan:
            r = p.add_run()
            r.text = text
            r.font.name = o.get("font", font)
            r.font.size = Pt(o.get("co", co))
            r.font.bold = o.get("dam", dam)
            r.font.italic = o.get("nghieng", nghieng)
            r.font.color.rgb = rgb(o.get("mau", mau))
    return tb


def gach(s, x, y, w, h, muc, co=15, mau=TRANG, cach=8):
    """Danh sách gạch đầu dòng; mỗi mục là chuỗi hoặc list (chữ, {tuỳ chọn})."""
    tb = s.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    for k in ("margin_left", "margin_right", "margin_top", "margin_bottom"):
        setattr(tf, k, 0)
    for i, m in enumerate(muc):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(cach)
        phan = [("▸  ", {"mau": CAM, "dam": True})] + (m if isinstance(m, list) else [(m, {})])
        for text, o in phan:
            r = p.add_run()
            r.text = text
            r.font.name = THAN
            r.font.size = Pt(o.get("co", co))
            r.font.bold = o.get("dam", False)
            r.font.color.rgb = rgb(o.get("mau", mau))
    return tb


def hop(s, x, y, w, h, mau=THE, vien=None):
    sh = s.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y), Inches(w), Inches(h))
    sh.adjustments[0] = 0.06
    sh.fill.solid()
    sh.fill.fore_color.rgb = rgb(mau)
    if vien:
        sh.line.color.rgb = rgb(vien)
        sh.line.width = Pt(1.25)
    else:
        sh.line.fill.background()
    sh.shadow.inherit = False
    return sh


def hinh(s, ten, x, y, w=None, h=None):
    """Ảnh trên thẻ nền sáng, giữ tỉ lệ, căn giữa trong khung (x, y, w, h)."""
    from PIL import Image
    p = os.path.join(HINH, ten)
    iw, ih = Image.open(p).size
    k = min(w / iw, h / ih)
    ww, hh = iw * k, ih * k
    xx, yy = x + (w - ww) / 2, y + (h - hh) / 2
    hop(s, xx - 0.12, yy - 0.12, ww + 0.24, hh + 0.24, NEN_HINH)
    s.shapes.add_picture(p, Inches(xx), Inches(yy), Inches(ww), Inches(hh))


def so_lon(s, x, y, w, so, nhan, mau=CAM, co=38):
    hop(s, x, y, w, 1.55)
    chu(s, x + 0.25, y + 0.18, w - 0.5, 0.75, so, co=co, mau=mau, dam=True, font=TIEU_DE)
    chu(s, x + 0.25, y + 0.98, w - 0.5, 0.5, nhan, co=13, mau=XANH_NHAT)


def slide(so, tieu_de, ghi_chu=""):
    s = prs.slides.add_slide(TRONG)
    nen(s)
    so_slide[0] += 1
    chu(s, 0.6, 0.38, 12.1, 0.8, [[(f"{so:02d}  |  ", {"mau": CAM}), (tieu_de, {})]], co=30, dam=True, font=TIEU_DE)
    chu(s, 0.6, 7.02, 8, 0.3, "IT4653 Học sâu  ·  Nhận diện biển báo giao thông Việt Nam", co=10, mau=MO)
    chu(s, 11.9, 7.02, 0.85, 0.3, str(so_slide[0]), co=10, mau=MO, can=PP_ALIGN.RIGHT)
    if ghi_chu:
        s.notes_slide.notes_text_frame.text = ghi_chu
    return s


# ------------------------------------------------------------------ 1. phân công (yêu cầu của cô: slide đầu)
s = prs.slides.add_slide(TRONG)
nen(s)
so_slide[0] += 1
chu(s, 0.6, 0.35, 12.1, 0.4, f"{THONG_TIN['Môn'].upper()} ({THONG_TIN['Mã học phần']})  ·  MÃ LỚP {THONG_TIN['Mã lớp']}",
    co=13, mau=XANH_NHAT, dam=True)
chu(s, 0.6, 0.75, 12.1, 1.1, ["Nhận diện biển báo giao thông Việt Nam", "bằng mạng tích chập tự xây"], co=28, dam=True,
    font=TIEU_DE, cach=0)
chu(s, 0.6, 1.95, 12.1, 0.4, f"{THONG_TIN['Nhóm sinh viên thực hiện']}  ·  Giảng viên hướng dẫn: "
    f"{THONG_TIN['Giảng viên hướng dẫn']}", co=16, mau=CAM)
chu(s, 0.6, 2.6, 12.1, 0.45, "Phân công công việc và đánh giá của nhóm về kết quả thực hiện", co=19, dam=True)
cot = [("STT", 0.6), ("Họ và tên", 2.25), ("MSSV", 1.25), ("Vai trò", 2.3), ("Công việc chính", 4.6), ("Đóng góp", 1.1)]
tb = s.shapes.add_table(len(THANH_VIEN) + 1, len(cot), Inches(0.6), Inches(3.15), Inches(sum(w for _, w in cot)),
                        Inches(0.58 * (len(THANH_VIEN) + 1))).table
for j, (ten, w) in enumerate(cot):
    tb.columns[j].width = Inches(w)
for i, hang in enumerate([[c for c, _ in cot]] + [[stt, ten, mssv, *PHAN_CONG.get(ten, ["", "", ""])]
                                                    for stt, ten, mssv in THANH_VIEN]):
    for j, v in enumerate(hang):
        c = tb.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = rgb("24558F" if i == 0 else THE)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.text = v
        p.alignment = PP_ALIGN.CENTER if j in (0, 2, 5) else PP_ALIGN.LEFT
        for run in p.runs:
            run.font.size, run.font.name, run.font.bold = Pt(14 if i == 0 else 13), THAN, i == 0
            run.font.color.rgb = rgb(TRANG)
chu(s, 0.6, 6.75, 12.1, 0.35, "Đại học Bách khoa Hà Nội  ·  Tháng 12/2026", co=12, mau=MO)
s.notes_slide.notes_text_frame.text = "Theo yêu cầu của cô, slide đầu là bảng phân công và đánh giá của nhóm."

# ------------------------------------------------------------------ 2. bài toán
s = slide(1, "Bài toán", "Đầu vào là ảnh camera hành trình, đầu ra là loại biển. Ba khó khăn chính nằm ở dữ liệu.")
hop(s, 0.6, 1.45, 6.2, 3.35)
chu(s, 0.9, 1.65, 5.7, 0.4, "Nhận diện biển báo từ camera hành trình", co=18, dam=True, mau=CAM)
gach(s, 0.9, 2.2, 5.7, 2.6, [
    [("Đầu vào: ", {"dam": True}), ("ảnh 960×540 hoặc 1920×1080, trung bình 2,6 biển mỗi ảnh", {})],
    [("Đầu ra: ", {"dam": True}), ("loại biển, 1 trong 52 lớp theo QCVN (cấm, nguy hiểm, hiệu lệnh, chỉ dẫn, phụ)", {})],
    [("Phân loại (chính): ", {"dam": True}), ("tự xây CNN phân loại ảnh cắt 64×64, xây từng bước", {})],
    [("Phát hiện (so sánh): ", {"dam": True}), ("YOLOv8s phát hiện trên cả khung hình, train từ đầu", {})]], co=15)
for i, (so, nhan) in enumerate((("36 px", "trung vị cạnh dài của box"), ("52 lớp", "nhiều lớp chỉ khác biểu tượng bên trong"),
                                ("1–4", "cảnh quay của nhiều lớp ở train"))):
    so_lon(s, 7.2 + (i % 2) * 2.85, 1.45 + (i // 2) * 1.8, 2.65, so, nhan)
chu(s, 10.05, 3.45, 2.65, 1.4, "Biển nhỏ, lớp giống nhau, ít cảnh: ba khó khăn chính", co=14, mau=XANH_NHAT, nghieng=True,
    doc=MSO_ANCHOR.MIDDLE)
chu(s, 0.6, 5.15, 12, 0.4, "Quy tắc đặt trước khi chạy", co=17, dam=True, mau=CAM)
for i, t in enumerate(("Không dùng mạng, trọng số đã học trước", "Không lật ảnh (nhiều lớp trái/phải)",
                       "Chọn trên val, test chấm một lần", "Mỗi cấu hình 3 seed, đổi một yếu tố")):
    hop(s, 0.6 + i * 3.05, 5.65, 2.85, 1.0, THE, vien="24558F")
    chu(s, 0.8 + i * 3.05, 5.7, 2.45, 0.9, t, co=14, doc=MSO_ANCHOR.MIDDLE, can=PP_ALIGN.CENTER)

# ------------------------------------------------------------------ 3. dữ liệu và rò rỉ
s = slide(2, "Dữ liệu: phát hiện rò rỉ giữa train và test",
          "Split gốc chia ngẫu nhiên từng ảnh. Vì ảnh là frame liền nhau của video nên test gần như trùng train.")
so_lon(s, 0.6, 1.45, 2.8, "3191", "ảnh, 8329 box sau khi làm sạch", co=34)
so_lon(s, 3.6, 1.45, 2.8, "612/639", "ảnh test của split gốc có frame liền kề trong train", co=34)
gach(s, 0.6, 3.3, 5.8, 3.6, [
    [("Chia lại theo nhóm frame: ", {"dam": True}), ("nhóm các frame giống nhau, gán nguyên nhóm vào một tập (70/15/15)", {})],
    [("Cùng mạng VGG + BN, chỉ đổi cách chia: ", {"dam": True}),
     ("test macro-F1 0,963 → 0,467. Con số 0,96 đo việc nhớ cảnh", {"mau": CAM, "dam": True})],
    [("Cái giá: ", {"dam": True}), ("11 lớp chỉ có ở train; val còn 35 lớp, test 41 lớp", {})],
    "Đổi seed chia (2 cách chia khác): test 0,497 / 0,522 / 0,516, ổn định"], co=15)
hinh(s, "h6_tn5.png", 6.9, 1.5, 5.8, 5.2)

# ------------------------------------------------------------------ 4. luồng xử lý
s = slide(3, "Luồng xử lý", "Hai hướng dùng chung một cách chia. Demo ghép YOLOv8s (tìm biển) với ResNet 9 conv (phân loại).")
hinh(s, "h10_luong_xu_ly.png", 0.8, 1.45, 11.7, 5.3)

# ------------------------------------------------------------------ 5. bậc thang A0 → A7
s = slide(4, "Tự xây mạng từng bước: LeNet → ResNet → ensemble",
          "Mỗi bước đổi một yếu tố. Số liệu: trung bình ± độ lệch chuẩn 3 seed.")
bac = [("Mạng", "Đổi gì so với mạng trước", "Tham số", "Val (35 lớp)", "Test (41 lớp)"),
       ("LeNet", "2 conv 5×5, 3 FC", "342.056", "0,609 ± 0,031", "0,434 ± 0,009"),
       ("VGG nhỏ", "Khối conv 3×3 chồng nhau", "2.397.780", "0,580 ± 0,026", "0,443 ± 0,006"),
       ("VGG + BN", "Thêm BatchNorm", "2.398.228", "0,604 ± 0,014", "0,467 ± 0,041"),
       ("+ tăng cường", "Tăng cường dữ liệu (không lật)", "2.398.228", "0,683 ± 0,036", "0,497 ± 0,051"),
       ("ResNet 9 conv", "Kết nối tắt, GAP thay FC lớn (mạng chốt)", "1.239.764", "0,652 ± 0,014", "0,497 ± 0,031"),
       ("Optimizer, lịch lr", "Adam 1e-3, lr không đổi thắng", "1.239.764", "= ResNet 9 conv", ""),
       ("Ensemble", "3 kiến trúc", "4.833.852", "0,695 ± 0,029", "0,544 ± 0,044")]
cot = [1.45, 4.95, 1.6, 2.0, 2.0]
tb = s.shapes.add_table(len(bac), 5, Inches(0.6), Inches(1.5), Inches(sum(cot)), Inches(0.55 * len(bac))).table
for j, w in enumerate(cot):
    tb.columns[j].width = Inches(w)
for i, r in enumerate(bac):
    for j, v in enumerate(r):
        c = tb.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = rgb("24558F" if i == 0 else ("1B4170" if r[0] == "ResNet 9 conv" else THE))
        tf = c.text_frame
        tf.paragraphs[0].text = v
        p = tf.paragraphs[0]
        p.alignment = PP_ALIGN.RIGHT if j >= 2 and i else PP_ALIGN.LEFT
        for run in p.runs:
            run.font.size, run.font.name = Pt(14), THAN
            run.font.bold = i == 0 or r[0] in ("ResNet 9 conv", "Ensemble")
            run.font.color.rgb = rgb(CAM if (i and j == 4 and r[0] in ("ResNet 9 conv", "Ensemble")) else TRANG)
chu(s, 0.6, 6.15, 12, 0.7, [[("Test tăng gần như theo thứ tự xây mạng ", {"dam": True}),
                             ("(0,434 → 0,544), nhưng mỗi bước liền kề chỉ hơn nhau cỡ một độ lệch chuẩn.", {})]],
    co=15, mau=XANH_NHAT)

# ------------------------------------------------------------------ 6. đếm tham số
s = slide(5, "Đếm tham số: lớp nào tốn nhất, vì sao",
          "Mọi số tham số tính tay trước, rồi kiểm bằng python -m src.summary, khớp hết.")
the = [("324.600", "Linear 2704→120 của LeNet", "94,9% tham số của LeNet. FC có một trọng số riêng cho mỗi cặp vào–ra; conv dùng chung bộ lọc ở mọi vị trí."),
       ("18.496 so với 25.632", "Hai conv 3×3 so với một conv 5×5", "Cùng receptive field 5, ít hơn 28% trọng số, thêm một lần ReLU (lập luận của VGG)."),
       ("13.364", "FC cuối của ResNet sau GAP", "GAP lấy trung bình 8×8 mỗi kênh, 0 tham số. Thay cho 2.110.772 ở VGG; 98,7% tham số nằm ở conv.")]
for i, (so, ten, giai) in enumerate(the):
    x = 0.6 + i * 4.1
    hop(s, x, 1.5, 3.9, 3.0)
    chu(s, x + 0.3, 1.7, 3.3, 0.8, so, co=28 if len(so) < 10 else 22, dam=True, mau=CAM, font=TIEU_DE)
    chu(s, x + 0.3, 2.55, 3.3, 0.5, ten, co=15, dam=True)
    chu(s, x + 0.3, 3.15, 3.3, 1.3, giai, co=15, mau=XANH_NHAT)
hop(s, 0.6, 4.9, 12.1, 1.1, "0F2747", vien="24558F")
chu(s, 0.9, 5.1, 11.6, 1.2, ["Kích thước:  N_ra = (N_vào + 2P − F) / S + 1          Tham số conv:  (F·F·C_vào + 1)·C_ra",
                             "Tham số Linear:  (số_vào + 1)·số_ra          BatchNorm2d(C): 2C tham số (γ, β) và 2C + 1 buffer"],
    co=15, font="Consolas", cach=6)

# ------------------------------------------------------------------ 7. overfitting
s = slide(6, "Overfitting: BatchNorm, dropout, tăng cường dữ liệu",
          "Train acc sạch là chấm lại train ở chế độ eval, không tăng cường.")
hinh(s, "h2_a3.png", 0.75, 1.5, 11.8, 3.6)
gach(s, 0.6, 5.35, 7.6, 1.6, [
    [("LeNet, VGG: ", {"dam": True}), ("train acc ≈ 0,999, val acc ≈ 0,77. Val loss chạm đáy ở epoch 2–7", {})],
    [("BatchNorm: ", {"dam": True}), ("hội tụ nhanh hơn ở các epoch đầu (val F1 epoch 1: 0,306 so với 0,184)", {})],
    [("Tăng cường: ", {"dam": True}), ("+0,078 val macro-F1 so với VGG + BN", {"mau": CAM, "dam": True})],
    [("Khoảng cách train–val đo sạch ", {"dam": True}), ("chỉ giảm 0,228 → 0,185, ít hơn log cho thấy", {})]], co=14, cach=4)
chu(s, 8.6, 5.35, 4.1, 1.6, [[("Đọc kết quả: ", {"dam": True, "mau": CAM}),
                              ("dropout và tăng cường giảm overfitting nhưng chưa hết; mạng vẫn gần như thuộc lòng train "
                               "(train acc sạch ≥ 0,978).", {})]], co=15, mau=TRANG)

# ------------------------------------------------------------------ 8. độ sâu
s = slide(7, "Mạng sâu hơn: suy biến và kết nối tắt",
          "Suy biến là mạng sâu hơn mà kém hơn ngay trên train, khác overfitting.")
hinh(s, "h9_a4_rat_sau.png", 0.6, 1.45, 12.1, 3.55)
so_lon(s, 0.6, 5.2, 3.9, "0,094 so với 0,015", "train loss sạch: trơn 33 conv so với trơn 9 conv", co=24)
so_lon(s, 4.7, 5.2, 3.9, "0,037", "ResNet 33 conv: kết nối tắt bỏ được suy biến", co=24)
so_lon(s, 8.8, 5.2, 3.9, "0,737 so với 0,652", "val: ResNet 33 conv so với mạng chốt (chỉ báo val)", co=24, mau=XANH_NHAT)

# ------------------------------------------------------------------ 9. A5 và làm thêm
s = slide(8, "Optimizer, khởi tạo, hàm kích hoạt", "Phần khởi tạo và hàm kích hoạt làm sau khi chấm test, nên chỉ báo val.")
hinh(s, "h14_lam_them.png", 0.6, 1.5, 8.4, 4.1)
gach(s, 9.3, 1.5, 3.5, 5.3, [
    [("Adam 1e-3, lr không đổi ", {"dam": True}), ("thắng theo quy tắc chọn; SGD 0,01 kém 0,084", {})],
    [("Có BN: ", {"dam": True}), ("He, Xavier hoà mặc định; N(0; 0,01) vẫn train được nhưng kém 0,047", {})],
    [("Không BN (VGG nhỏ): ", {"dam": True}), ("N(0; 0,01) làm gradient ở conv đầu chỉ còn 5,7·10⁻⁶", {})],
    [("Swish ", {"dam": True}), ("+0,045 trên val, chưa chắc với 3 seed", {})]], co=14)
chu(s, 0.6, 5.95, 8.4, 1.0, [[("Mức nhiễu: ", {"dam": True, "mau": CAM}),
                             ("AdamW wd 0,01 cho train loss giống Adam đến 3 chữ số mà val F1 từng seed lệch +0,044 / −0,023 / −0,005. "
                              "Các mức chênh dưới khoảng 0,04 phần lớn là nhiễu.", {})]], co=15)

# ------------------------------------------------------------------ 10. test
s = slide(9, "Kết quả trên test (chấm một lần)", "Danh sách chấm test chốt trước khi chấm, ngày 2026-11-23.")
hinh(s, "h5_val_test.png", 0.6, 1.5, 8.4, 4.25)
so_lon(s, 9.3, 1.45, 3.4, "0,497 ± 0,031", "ResNet 9 conv, test macro-F1 (41 lớp)", co=26)
so_lon(s, 9.3, 3.2, 3.4, "0,544 ± 0,044", "Ensemble 3 kiến trúc", co=26)
gach(s, 0.6, 6.1, 12.1, 0.8, [
    [("Test thấp hơn val 0,14–0,19 ở mọi mạng: ", {"dam": True}),
     ("6 lớp có ở test mà không có ở val; test là cảnh khác val; val chọn ở đỉnh của đường dao động", {})]], co=15)
chu(s, 9.3, 4.95, 3.4, 0.6, "Đổi lại: chạy 3 mạng, 4,8 triệu tham số (gấp 3,9 lần ResNet 9 conv)", co=13, mau=XANH_NHAT, nghieng=True)

# ------------------------------------------------------------------ 11. phân tích lỗi
s = slide(10, "Mạng nhầm ở đâu, vì sao", "Số mẫu thật sự của một lớp gần với số cảnh quay hơn là số ảnh cắt.")
hinh(s, "h12_recall_tung_lop.png", 0.6, 1.45, 12.1, 3.5)
so_lon(s, 0.6, 5.2, 3.9, "0,42 so với 0,82", "recall: lớp 1 cảnh ở test so với lớp ≥ 2 cảnh", co=26)
so_lon(s, 4.7, 5.2, 3.9, "77%", "ảnh lớp 13 (Đi chậm) bị đoán thành lớp 48", co=26)
so_lon(s, 8.8, 5.2, 3.9, "Không", "cỡ box không giải thích lỗi (≤ 12 px: acc 0,700)", co=26, mau=XANH_NHAT)

# ------------------------------------------------------------------ 12. B0
s = slide(11, "YOLOv8s train từ đầu", "Kiến trúc của Ultralytics, tạo từ yolov8s.yaml, khởi tạo ngẫu nhiên, Kaggle T4, 100 epoch.")
so_lon(s, 0.6, 1.45, 3.3, "0,343 ± 0,034", "test mAP50-95 (41 lớp, 3 seed)", co=26)
so_lon(s, 0.6, 3.15, 3.3, "0,40", "recall trên test: sót khoảng 60% biển", co=30)
gach(s, 0.6, 4.95, 3.3, 2.0, ["Seed 0 cao hơn trung bình 0,038: một seed là không đủ",
                              "imgsz 960, fliplr = 0, không tải yolo26n.pt"], co=13)
hinh(s, "h13_b0_vs_a4.png", 4.4, 1.45, 5.0, 5.4)
chu(s, 9.75, 1.7, 3.0, 4.8, [[("Hai mạng khác hẳn nhau ", {"dam": True, "mau": CAM}),
                              ("(phát hiện trên ảnh gốc so với phân loại ảnh cắt) mà kém ở cùng những lớp: tương quan 0,80.", {})],
                             "", [("→ Cái khó nằm ở dữ liệu, ", {"dam": True}), ("không ở kiến trúc.", {})]], co=16)

# ------------------------------------------------------------------ 13. OOD
s = slide(12, "Ảnh không có biển: mạng vẫn tự tin", "Mạng 52 lớp không có lớp 'không phải biển'.")
hinh(s, "h15_ood_msp.png", 0.6, 1.5, 7.7, 5.2)
so_lon(s, 8.6, 1.45, 4.1, "23–32%", "vùng nền được gán một loại biển với xác suất > 0,9", co=32)
so_lon(s, 8.6, 3.2, 4.1, "0,73–0,76", "AUROC của MSP: tách biển thật khỏi nền kém", co=32, mau=XANH_NHAT)
chu(s, 8.6, 5.1, 4.1, 1.6, "Cần thêm lớp nền khi train, hoặc một cách phát hiện ảnh ngoài phân phối riêng.", co=15)

# ------------------------------------------------------------------ 14. H1–H4
s = slide(13, "Trả lời các câu hỏi H1–H4", "Chi tiết ở chương 8 của báo cáo.")
hq = [("H1", "Lưu ý gì về tập nhãn?", "Điểm chỉ đo các lớp có trong tập: test 41/52, val 35. Ghi md5 nhãn mọi lần chạy; đổi nhãn thì không so trực tiếp."),
      ("H2", "Phân đoạn rồi phân loại, hay ngược lại?", "Box thật cho trần 0,497–0,544. Ghép hai giai đoạn cần lớp nền; B0 một giai đoạn khó ở cùng lớp (r = 0,80)."),
      ("H3", "Gặp ảnh ngoài phân phối?", "23–32% vùng nền bị gán biển với xác suất > 0,9; cảnh mới làm recall rơi về gần 0 ở một số lớp."),
      ("H4", "Ảnh mới không giống train?", "Chia ngẫu nhiên 0,963 so với chia theo cảnh 0,467. Overfitting và lệch phân phối chồng lên nhau.")]
for i, (ma, cau, tl) in enumerate(hq):
    x, y = 0.6 + (i % 2) * 6.15, 1.45 + (i // 2) * 2.75
    hop(s, x, y, 5.95, 2.55)
    chu(s, x + 0.3, y + 0.2, 1.0, 0.6, ma, co=28, dam=True, mau=CAM, font=TIEU_DE)
    chu(s, x + 1.25, y + 0.3, 4.5, 0.5, cau, co=16, dam=True)
    chu(s, x + 0.3, y + 0.95, 5.4, 1.5, tl, co=16, mau=XANH_NHAT)

# ------------------------------------------------------------------ 15. demo
s = slide(14, "Giao diện demo", "Chạy: streamlit run demo/app.py. Demo chỉ minh hoạ, hệ ghép chưa được chấm trên test.")
buoc = [("1", "Ảnh, video hoặc camera", "khung hình đầu vào"), ("2", "YOLOv8s tìm biển", "box và độ tin cậy"),
        ("3", "Cắt vuông 1,2×", "đúng hàm crop_box() lúc tạo dữ liệu"), ("4", "ResNet 9 conv phân loại", "top-5 xác suất, 52 lớp")]
for i, (so, ten, giai) in enumerate(buoc):
    x = 0.6 + i * 3.1
    hop(s, x, 1.55, 2.8, 2.0)
    c = s.shapes.add_shape(MSO_SHAPE.OVAL, Inches(x + 0.25), Inches(1.75), Inches(0.6), Inches(0.6))
    c.fill.solid()
    c.fill.fore_color.rgb = rgb(CAM)
    c.line.fill.background()
    chu(s, x + 0.25, 1.75, 0.6, 0.6, so, co=18, dam=True, mau=NAVY, can=PP_ALIGN.CENTER, doc=MSO_ANCHOR.MIDDLE)
    chu(s, x + 0.25, 2.5, 2.4, 0.5, ten, co=16, dam=True)
    chu(s, x + 0.25, 2.95, 2.4, 0.6, giai, co=13, mau=XANH_NHAT)
    if i < 3:
        chu(s, x + 2.83, 2.25, 0.3, 0.5, "→", co=22, mau=CAM, dam=True)
gach(s, 0.6, 4.0, 7.2, 2.8, [
    [("Tab Ảnh: ", {"dam": True}), ("chọn ảnh test, chạy trên box thật và so với nhãn thật (box đỏ là đoán sai)", {})],
    [("Tab Video, Camera realtime: ", {"dam": True}), ("hai giai đoạn trên từng khung, hiện số khung mỗi giây", {})],
    [("Tab Kết quả: ", {"dam": True}), ("bảng kết quả các mạng đọc thẳng từ ket_qua.csv và các hình chính", {})]], co=15)
hop(s, 8.2, 4.0, 4.5, 2.4, "0F2747", vien="24558F")
chu(s, 8.5, 4.2, 3.9, 2.4, [[("Đã kiểm: ", {"dam": True, "mau": CAM}),
                             ("phần phân loại của demo trên 1630 ảnh cắt test cho acc 0,5933, trùng src.evaluate.", {})],
                            [("Giới hạn: ", {"dam": True, "mau": CAM}), ("YOLOv8s sót khoảng 60% biển trên test; cảnh khác hẳn train thì sót nhiều hơn.", {})]],
    co=14, cach=10)

# ------------------------------------------------------------------ 16. khó khăn
s = slide(15, "Khó khăn và cách giải quyết", "Chi tiết ở chương 7 của báo cáo.")
kk = [("Test gần trùng train (frame liền nhau)", "Chia theo nhóm frame; đo được mức thổi phồng 0,50"),
      ("Không được dùng mạng đã học trước", "Khởi tạo ngẫu nhiên; YOLO từ yolov8s.yaml, chặn tải yolo26n.pt"),
      ("Lớp trái/phải dễ thành sai nhãn khi lật", "Không lật ảnh, fliplr = 0"),
      ("Kết quả dao động ±0,04 giữa các seed", "3 seed, quy tắc chọn đặt trước, test chấm một lần"),
      ("Không có GPU NVIDIA", "CNN train trên M2 (MPS); YOLOv8s trên Kaggle T4, chép dữ liệu sang /tmp: khoảng 60 giây mỗi epoch (đo thử khi đọc thẳng: 214 giây)")]
for i, (van_de, cach) in enumerate(kk):
    y = 1.45 + i * 1.07
    hop(s, 0.6, y, 5.4, 0.9)
    chu(s, 0.85, y, 5.0, 0.9, van_de, co=15, dam=True, doc=MSO_ANCHOR.MIDDLE)
    chu(s, 6.1, y, 0.5, 0.9, "→", co=22, mau=CAM, dam=True, doc=MSO_ANCHOR.MIDDLE, can=PP_ALIGN.CENTER)
    hop(s, 6.7, y, 6.0, 0.9, "0F2747", vien="24558F")
    chu(s, 6.95, y, 5.6, 0.9, cach, co=15, mau=XANH_NHAT, doc=MSO_ANCHOR.MIDDLE)

# ------------------------------------------------------------------ 17. kết luận
s = slide(16, "Kết luận và hướng phát triển")
hop(s, 0.6, 1.45, 6.9, 4.1)
chu(s, 0.9, 1.6, 6.3, 0.5, "Kết luận", co=20, dam=True, mau=CAM)
gach(s, 0.9, 2.2, 6.3, 4.5, [
    "Tự xây và train từ đầu chuỗi mạng LeNet → VGG → BN → ResNet → ensemble; test macro-F1 0,434 → 0,544",
    "Cách chia dữ liệu quan trọng hơn kiến trúc: chia sai thổi phồng 0,50",
    "Suy biến xuất hiện ở 33 conv và kết nối tắt sửa được",
    "Cái khó nằm ở dữ liệu: lớp ít cảnh, mạng không biết từ chối ảnh không phải biển"], co=18, cach=16)
hop(s, 7.8, 1.45, 4.9, 4.1, "0F2747", vien="24558F")
chu(s, 8.1, 1.6, 4.3, 0.5, "Hướng phát triển", co=20, dam=True, mau=CAM)
gach(s, 8.1, 2.2, 4.3, 4.5, ["Thu thêm cảnh cho lớp chỉ có 1–4 cảnh, ảnh ban đêm",
                             "Thêm lớp nền / phát hiện ảnh ngoài phân phối",
                             "Đánh giá đầy đủ hệ YOLO tìm biển + mạng phân loại",
                             "Chọn lại cấu hình (33 conv, Swish) trên một test mới"], co=18, cach=16)

# ------------------------------------------------------------------ 18. cảm ơn
s = prs.slides.add_slide(TRONG)
nen(s)
so_slide[0] += 1
chu(s, 0, 2.7, W, 1.2, "Cảm ơn cô và các bạn đã lắng nghe", co=40, dam=True, font=TIEU_DE, can=PP_ALIGN.CENTER)
chu(s, 0, 3.9, W, 0.6, "Mã nguồn, số liệu từng lần chạy, báo cáo và slide: repo GitHub ntdunggg/TrafficSignDetection", co=16,
    mau=XANH_NHAT, can=PP_ALIGN.CENTER)

# ------------------------------------------------------------------ sắp lại cho 10 phút
# thứ tự tạo ở trên: 0 phân công, 1 bài toán, 2 dữ liệu, 3 luồng xử lý, 4 A0→A7, 5 đếm tham số, 6 overfitting,
# 7 độ sâu, 8 optimizer/khởi tạo, 9 test, 10 phân tích lỗi, 11 B0, 12 OOD, 13 H1–H4, 14 demo, 15 khó khăn,
# 16 kết luận, 17 cảm ơn. Slide dự phòng đặt sau trang cảm ơn, dùng khi cô hỏi.
CHINH = [0, 1, 2, 4, 6, 7, 9, 10, 11, 14, 16, 17]  # bỏ slide 13 (H1–H4)
DU_PHONG = [3, 5, 8, 12, 15]
s = prs.slides.add_slide(TRONG)  # trang mở đầu phần dự phòng
nen(s)
chu(s, 0, 2.9, W, 1.0, "Slide dự phòng", co=36, dam=True, font=TIEU_DE, can=PP_ALIGN.CENTER)
chu(s, 0, 3.9, W, 0.6, "Dùng khi trả lời câu hỏi; chi tiết đầy đủ ở báo cáo", co=16, mau=XANH_NHAT, can=PP_ALIGN.CENTER)
lst = prs.slides._sldIdLst
ids = list(lst)
for e in ids:
    lst.remove(e)
for k in CHINH + [len(ids) - 1] + DU_PHONG:
    lst.append(ids[k])
for k in set(range(len(ids))) - set(CHINH + [len(ids) - 1] + DU_PHONG):  # xoá hẳn slide không dùng (H1–H4)
    prs.part.drop_rel(ids[k].rId)
for vi_tri, sl in enumerate(prs.slides, start=1):  # số trang ở góc dưới bên phải
    for sh in sl.shapes:
        if sh.has_text_frame and re.fullmatch(r"\d+", sh.text_frame.text) and sh.left > Inches(11.5) \
                and sh.top > Inches(6.9):
            sh.text_frame.paragraphs[0].runs[0].text = str(vi_tri)
# đánh số tiêu đề: 01, 02... cho slide chính; PL1, PL2... cho slide dự phòng
dem_chinh, dem_pl = 0, 0
for vi_tri, sl in enumerate(prs.slides, start=1):
    for sh in sl.shapes:
        if sh.has_text_frame and sh.text_frame.paragraphs[0].runs and \
                re.fullmatch(r"\d{2}  \|  ", sh.text_frame.paragraphs[0].runs[0].text):
            if vi_tri <= len(CHINH):
                dem_chinh += 1
                sh.text_frame.paragraphs[0].runs[0].text = f"{dem_chinh:02d}  |  "
            else:
                dem_pl += 1
                sh.text_frame.paragraphs[0].runs[0].text = f"PL{dem_pl}  |  "

prs.core_properties.title = "Nhận diện biển báo giao thông Việt Nam bằng mạng tích chập tự xây"
prs.core_properties.author = "Nhóm 15"
prs.core_properties.last_modified_by = "Nhóm 15"
prs.save(RA)
print("Đã ghi", RA, "-", len(prs.slides), "slide")
