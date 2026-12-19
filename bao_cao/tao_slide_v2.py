"""Dựng slide thuyết trình v2 (bao_cao/slide_v2.pptx), đi cùng báo cáo v2 (bao_cao/bao_cao_v2.md).
Các mạng gọi bằng tên mô tả (LeNet, VGG nhỏ, ResNet 9 conv...), không dùng tên A0–A7; không có slide H1–H4.

Gốc: theo phong cách slide mẫu của môn học cùng giảng viên:
nền xanh navy, tiêu đề dạng "01 | ...", số liệu lớn nổi bật. Hình là các biểu đồ trong bao_cao/hinh_v2/ (vẽ bằng
src/ve_hinh_bao_cao.py từ số liệu gốc). Mọi con số lấy từ bao_cao_v2.md / ket_qua.csv, không có số mới.
Slide không chứa ảnh của dataset.

Dùng (từ gốc repo): python bao_cao/tao_slide_v2.py
"""
import os
import re

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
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
            if o.get("duoi"):  # chỉ số dưới
                r._r.get_or_add_rPr().set("baseline", "-25000")
    return tb


def cong_thuc(chuoi, mau=TRANG):
    """'N_{ra} = …' → các phần cho chu(), trong đó _{…} thành chỉ số dưới."""
    return [(t, {"duoi": i % 2 == 1, "mau": mau}) for i, t in enumerate(re.split(r"_\{([^}]*)\}", chuoi)) if t]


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


def duong(s, *diem, mau=MO, day=1.75):
    """Đường gấp khúc qua các điểm (x, y), mũi tên ở điểm cuối."""
    for i, ((x0, y0), (x1, y1)) in enumerate(zip(diem, diem[1:])):
        c = s.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x0), Inches(y0), Inches(x1), Inches(y1))
        c.line.color.rgb = rgb(mau)
        c.line.width = Pt(day)
        if i == len(diem) - 2:
            c.line._get_or_add_ln().append(parse_xml(f'<a:tailEnd {nsdecls("a")} type="triangle"/>'))


def o(s, x, y, w, h, dong, mau=THE, vien="24558F", co=14):
    """Hộp có chữ căn giữa; dòng đầu đậm, các dòng sau nhạt hơn."""
    hop(s, x, y, w, h, mau, vien=vien)
    chu(s, x + 0.05, y, w - 0.1, h, [[(d, {"dam": i == 0, "mau": TRANG if i == 0 else XANH_NHAT, "co": co - (i > 0)})]
                                     for i, d in enumerate(dong)], can=PP_ALIGN.CENTER, doc=MSO_ANCHOR.MIDDLE, cach=0)


def bang_slide(s, x, y, cot, hang, cao=0.55, co=14, dam=(), phai=()):
    """Bảng: hàng đầu là tiêu đề; dam: chỉ số hàng in đậm; phai: chỉ số cột căn phải."""
    tb = s.shapes.add_table(len(hang), len(cot), Inches(x), Inches(y), Inches(sum(cot)), Inches(cao * len(hang))).table
    for j, w in enumerate(cot):
        tb.columns[j].width = Inches(w)
    for i, r in enumerate(hang):
        for j, v in enumerate(r):
            c = tb.cell(i, j)
            c.fill.solid()
            c.fill.fore_color.rgb = rgb("24558F" if i == 0 else ("1B4170" if i in dam else THE))
            c.vertical_anchor = MSO_ANCHOR.MIDDLE
            q = c.text_frame.paragraphs[0]
            q.text = v
            q.alignment = PP_ALIGN.RIGHT if i and j in phai else PP_ALIGN.LEFT
            for run in q.runs:
                run.font.size, run.font.name, run.font.bold = Pt(co), THAN, i == 0 or i in dam
                run.font.color.rgb = rgb(TRANG)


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
cot = [("STT", 0.6), ("Họ và tên", 2.25), ("MSSV", 1.25), ("Công việc chính", 6.9), ("Đóng góp", 1.1)]
tb = s.shapes.add_table(len(THANH_VIEN) + 1, len(cot), Inches(0.6), Inches(3.15), Inches(sum(w for _, w in cot)),
                        Inches(0.58 * (len(THANH_VIEN) + 1))).table
for j, (ten, w) in enumerate(cot):
    tb.columns[j].width = Inches(w)
for i, hang in enumerate([[c for c, _ in cot]] + [[stt, ten, mssv, *PHAN_CONG.get(ten, ["", ""])]
                                                    for stt, ten, mssv in THANH_VIEN]):
    for j, v in enumerate(hang):
        c = tb.cell(i, j)
        c.fill.solid()
        c.fill.fore_color.rgb = rgb("24558F" if i == 0 else THE)
        c.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = c.text_frame.paragraphs[0]
        p.text = v
        p.alignment = PP_ALIGN.CENTER if j in (0, 2, 4) else PP_ALIGN.LEFT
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
for i, (so, nhan) in enumerate((("36 px", "trung vị cạnh dài của box"), ("52 lớp", "nhiều lớp gần giống nhau"),
                                ("1–4 cảnh", "quay ở train cho nhiều lớp"))):
    so_lon(s, 7.1 + i * 1.9, 1.45, 1.8, so, nhan, co=22)
s.shapes.add_picture(os.path.join(HINH, "h17_khung_mau.png"), Inches(7.1), Inches(3.15), Inches(5.6))
chu(s, 7.1, 4.76, 5.6, 0.3, "Hai khung hình trong bộ dữ liệu, box theo nhãn. Số là id lớp (Bảng 6 của báo cáo).", co=11, mau=MO)
chu(s, 0.6, 5.15, 12, 0.4, "Quy tắc đặt trước khi chạy", co=17, dam=True, mau=CAM)
for i, t in enumerate(("Không dùng mạng, trọng số đã học trước", "Không lật ảnh (nhiều lớp trái/phải)",
                       "Chọn trên val, test chấm một lần", "Mỗi cấu hình 3 seed, đổi một yếu tố")):
    hop(s, 0.6 + i * 3.05, 5.65, 2.85, 1.0, THE, vien="24558F")
    chu(s, 0.8 + i * 3.05, 5.7, 2.45, 0.9, t, co=14, doc=MSO_ANCHOR.MIDDLE, can=PP_ALIGN.CENTER)

# ------------------------------------------------------------------ 3. dữ liệu và rò rỉ
s = slide(2, "Dữ liệu: làm sạch nhãn và chia theo nhóm frame",
          "Split gốc chia ngẫu nhiên từng ảnh. Vì ảnh là frame liền nhau của video nên test gần như trùng train.")
so_lon(s, 0.6, 1.45, 2.8, "3191", "ảnh, 8329 box sau khi làm sạch", co=34)
so_lon(s, 3.6, 1.45, 2.8, "612/639", "ảnh test của split gốc có frame liền kề trong train", co=34)
gach(s, 0.6, 3.3, 5.8, 3.6, [
    [("Làm sạch nhãn: ", {"dam": True}), ("loại 25 ảnh nhãn rỗng, xoá 2 box trùng, xoay lại 39 ảnh, xem bằng mắt 683 box", {})],
    [("Chia theo nhóm frame: ", {"dam": True}),
     ("tương quan ảnh xám 64×36; cắt nhóm khi < 0,5, gộp nhóm khi > 0,95; gán nguyên nhóm vào một tập", {})],
    [("Cái giá: ", {"dam": True}), ("11 lớp chỉ có ở train; val còn 35 lớp, test 41 lớp", {})]], co=15)
so_lon(s, 6.9, 1.45, 5.8, "2138 / 474 / 579", "ảnh train / val / test, từ 171 nhóm frame (gần 70/15/15)", co=32)
so_lon(s, 6.9, 3.2, 5.8, "30,7% → 0%", "ảnh test gần trùng một ảnh train (tương quan > 0,95): split gốc → chia theo nhóm",
       co=32, mau=XANH_NHAT)
chu(s, 6.9, 5.0, 5.8, 1.6, "Cơ sở: GTSRB chia theo chuỗi ảnh của cùng một biển (Stallkamp và cộng sự 2011).",
    co=14, mau=XANH_NHAT, nghieng=True)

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
       ("+ tăng cường", "Tăng cường dữ liệu (không lật)", "2.398.228", "0,682 ± 0,036", "0,497 ± 0,051"),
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
chu(s, 0.9, 5.1, 11.6, 1.2, [cong_thuc("Kích thước:  N_{ra} = (N_{vào} + 2P − F) / S + 1        "
                                       "Tham số conv:  (F · F · C_{vào} + 1) · C_{ra}"),
                             cong_thuc("Tham số Linear:  (n_{vào} + 1) · n_{ra}        "
                                       "BatchNorm2d(C):  2C tham số (γ, β) và 2C + 1 buffer")],
    co=16, cach=6)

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
so_lon(s, 4.7, 5.2, 3.9, "77%", "biển Đi chậm bị đoán thành Đường sắt có rào chắn", co=26)
so_lon(s, 8.8, 5.2, 3.9, "Không", "cỡ box không giải thích lỗi (≤ 12 px: acc 0,700)", co=26, mau=XANH_NHAT)
chu(s, 0.6, 6.78, 12.1, 0.25, "Trục ngang của biểu đồ là id lớp, tên lớp ở Bảng 6 của báo cáo.", co=11, mau=MO)

# ------------------------------------------------------------------ 12. B0
s = slide(11, "YOLOv8s train từ đầu", "Kiến trúc của Ultralytics, tạo từ yolov8s.yaml, khởi tạo ngẫu nhiên, Kaggle T4, 100 epoch.")
so_lon(s, 0.6, 1.45, 3.3, "0,343 ± 0,034", "test mAP50-95 (41 lớp, 3 seed)", co=26)
so_lon(s, 0.6, 3.15, 3.3, "0,40", "recall trên test: sót khoảng 60% biển", co=30)
gach(s, 0.6, 4.95, 3.3, 2.0, ["Backbone, neck, head: 11,2 triệu tham số",
                              "Seed 0 cao hơn trung bình 0,038: một seed là không đủ",
                              "imgsz 960, fliplr = 0, không tải yolo26n.pt"], co=13)
hinh(s, "h13_b0_vs_a4.png", 4.4, 1.45, 5.0, 5.4)
chu(s, 9.75, 1.7, 3.0, 4.8, [[("Hai mạng khác hẳn nhau ", {"dam": True, "mau": CAM}),
                              ("(phát hiện trên ảnh gốc so với phân loại ảnh cắt) mà kém ở cùng những lớp: tương quan 0,80.", {})],
                             "", [("→ Cái khó nằm ở dữ liệu, ", {"dam": True}), ("không ở kiến trúc.", {})]], co=16)
chu(s, 9.75, 6.2, 3.0, 0.6, "Số cạnh mỗi điểm là id lớp, tên lớp ở Bảng 6 của báo cáo.", co=11, mau=MO)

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
buoc = [("Ảnh, video, camera", "khung hình đầu vào"), ("YOLOv8s tìm biển", "box và độ tin cậy"),
        ("Cắt vuông 1,2×", "đưa về 64×64 như lúc train"), ("ResNet 9 conv", "loại biển và xác suất")]
for i, (ten, giai) in enumerate(buoc):
    x = 0.6 + i * 3.1
    o(s, x, 1.35, 2.8, 0.85, [ten, giai], co=16)
    if i < 3:
        duong(s, (x + 2.83, 1.775), (x + 3.07, 1.775), mau=CAM, day=2.25)
# ảnh chụp giao diện: bỏ cột cấu hình bên trái và phần tiêu đề để thấy rõ ảnh kết quả
from PIL import Image  # noqa: E402
_iw, _ih = Image.open(os.path.join(HINH, "h18_demo.png")).size
TRAI, PHAI, TREN, RONG_ANH = 0.285, 0.05, 0.40, 6.3
pic = s.shapes.add_picture(os.path.join(HINH, "h18_demo.png"), Inches(0.6), Inches(2.55), Inches(RONG_ANH),
                           Inches(RONG_ANH * _ih * (1 - TREN) / (_iw * (1 - TRAI - PHAI))))
pic.crop_left, pic.crop_right, pic.crop_top = TRAI, PHAI, TREN
gach(s, 7.3, 2.6, 5.4, 2.0, [
    [("Tab Ảnh: ", {"dam": True}), ("chạy trên ảnh tải lên hoặc ảnh test, so với nhãn thật", {})],
    [("Tab Video, Camera: ", {"dam": True}), ("hai giai đoạn trên từng khung hình", {})],
    [("Tab Kết quả: ", {"dam": True}), ("bảng và hình kết quả của các mạng", {})]], co=15)
hop(s, 7.3, 4.65, 5.4, 2.1, "0F2747", vien="24558F")
chu(s, 7.55, 4.85, 4.95, 1.8, [[("Ảnh bên trái: ", {"dam": True, "mau": CAM}),
                                ("nhãn có 4 biển, hệ đúng 3, sót biển phụ hình xe tải. Ảnh chọn để minh hoạ.", {})],
                               [("Giới hạn: ", {"dam": True, "mau": CAM}),
                                ("YOLOv8s sót khoảng 60% biển trên test; cả hệ chưa được chấm trên test.", {})]], co=15, cach=10)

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

# ------------------------------------------------------------------ 17. mạng chốt (số liệu: bao_cao_v2.md, mục 5.1 và 5.6)
s = slide(16, "Mạng chốt: ResNet 9 conv, 1.239.764 tham số",
          "Đi từ trái sang phải: cạnh ảnh giảm 64 → 8, số kênh tăng 32 → 256. Mỗi tầng là một khối dư. Nhánh tắt ở tầng 2–4 "
          "phải có conv 1×1 vì số kênh và cạnh đều đổi; tầng 1 cộng thẳng x. Số kênh khởi đầu 32 nhóm không thử giá trị khác.")
mang = [("Ảnh vào", "", "3×64×64", ""), ("Conv đầu", "3×3, 3→32", "32×64×64", "928"),
        ("Tầng 1", "khối dư", "32×64×64", "18.560"), ("Tầng 2", "khối dư, s2", "64×32×32", "57.728"),
        ("Tầng 3", "khối dư, s2", "128×16×16", "230.144"), ("Tầng 4", "khối dư, s2", "256×8×8", "919.040"),
        ("GAP", "trung bình 8×8", "256", "0"), ("FC", "256→52", "52 lớp", "13.364")]
for i, (ten, phu, ra, ts) in enumerate(mang):
    x = 0.6 + i * 1.545
    o(s, x, 1.35, 1.285, 0.85, [ten, phu] if phu else [ten], mau="24558F" if ten.startswith("Tầng") else THE)
    chu(s, x - 0.1, 2.27, 1.485, 0.3, ra, co=13, dam=True, mau=CAM, can=PP_ALIGN.CENTER)
    chu(s, x - 0.1, 2.55, 1.485, 0.3, ts, co=13, mau=XANH_NHAT, can=PP_ALIGN.CENTER)
    if i < len(mang) - 1:
        duong(s, (x + 1.3, 1.775), (x + 1.53, 1.775))
chu(s, 0.6, 2.9, 12.1, 0.3, "Cam: kích thước đầu ra (kênh × cao × rộng). Xanh: số tham số, gồm cả BN. s2: stride 2, cạnh giảm một nửa.",
    co=12, mau=MO)
hop(s, 0.6, 3.4, 7.55, 3.4, "0F2747", vien="24558F")
chu(s, 0.85, 3.52, 7.0, 0.4, "Khối dư ở tầng 2", co=17, dam=True, mau=CAM)
o(s, 0.8, 4.2, 1.05, 0.8, ["x", "32×64×64"])
o(s, 2.2, 4.2, 1.55, 0.8, ["Conv 3×3, s2", "32→64, BN"])
o(s, 4.05, 4.2, 0.7, 0.8, ["ReLU"])
o(s, 5.05, 4.2, 1.3, 0.8, ["Conv 3×3", "64→64, BN"])
o(s, 6.65, 4.37, 0.45, 0.45, ["+"], mau=CAM, vien=CAM, co=18)
o(s, 7.35, 4.2, 0.7, 0.8, ["ReLU"])
for x0, x1 in ((1.85, 2.2), (3.75, 4.05), (4.75, 5.05), (6.35, 6.65), (7.1, 7.35)):
    duong(s, (x0, 4.6), (x1, 4.6))
o(s, 3.15, 5.35, 2.2, 0.75, ["Nhánh tắt: conv 1×1, s2", "32→64, BN"], mau="5A3A12", vien=CAM)
duong(s, (1.325, 5.0), (1.325, 5.725), (3.15, 5.725), mau=CAM)
duong(s, (5.35, 5.725), (6.875, 5.725), (6.875, 4.82), mau=CAM)
chu(s, 0.85, 6.3, 7.1, 0.4, [[("y = ReLU(F(x) + tắt(x)). ", {"dam": True}),
                              ("Không cần đổi gì thì F chỉ cần về gần 0.", {"mau": XANH_NHAT})]], co=15)
chu(s, 8.5, 3.45, 4.2, 0.4, "Vì sao thiết kế như vậy", co=17, dam=True, mau=CAM)
gach(s, 8.5, 4.0, 4.2, 2.9, [
    [("Ảnh 64×64: ", {"dam": True}), ("chỉ 28,6% ảnh cắt bị thu nhỏ; với 32×32 là 67,9%", {})],
    [("Cạnh giảm nửa, kênh gấp đôi: ", {"dam": True}), ("tầng 2, 3, 4 tốn phép tính bằng nhau (He và cộng sự 2016)", {})],
    [("GAP thay FC lớn: ", {"dam": True}), ("FC cuối còn 13.364 tham số, ở VGG là 2,1 triệu", {})]], co=15, cach=10)

# ------------------------------------------------------------------ 18. cảm ơn
s = prs.slides.add_slide(TRONG)
nen(s)
so_slide[0] += 1
chu(s, 0, 2.7, W, 1.2, "Cảm ơn cô và các bạn đã lắng nghe", co=40, dam=True, font=TIEU_DE, can=PP_ALIGN.CENTER)
chu(s, 0, 3.9, W, 0.6, "Mã nguồn, số liệu từng lần chạy, báo cáo và slide: repo GitHub ntdunggg/TrafficSignDetection", co=16,
    mau=XANH_NHAT, can=PP_ALIGN.CENTER)

# ------------------------------------------------------------------ 19. thí nghiệm: cách chia dữ liệu
s = slide(17, "Thí nghiệm: cách chia dữ liệu", "Cùng mạng, cùng nhãn, cùng cách train; chỉ khác cách chia.")
hinh(s, "h6_tn5.png", 0.6, 1.5, 6.4, 5.2)
so_lon(s, 7.3, 1.45, 5.4, "0,467 → 0,963", "test macro-F1 của VGG + BN: chia theo nhóm frame → chia ngẫu nhiên", co=32)
so_lon(s, 7.3, 3.2, 5.4, "4,0% → 89,0%", "ảnh test có ảnh train liền số", co=32, mau=XANH_NHAT)
gach(s, 7.3, 5.0, 5.4, 1.9, [
    [("Chia ngẫu nhiên thổi phồng 0,50: ", {"dam": True}), ("mạng nhớ cảnh, khoảng cách train–val chỉ 0,025", {})],
    [("Chạy lại thuật toán chia với 2 seed khác: ", {"dam": True}), ("test 0,497 / 0,522 / 0,516, ổn định", {})]], co=14)

# ------------------------------------------------------------------ 20. kết luận, hạn chế và hướng giải quyết
s = slide(18, "Kết luận, hạn chế và hướng giải quyết", "Chi tiết ở chương 8 của báo cáo. Nói kỹ 3 kết luận, lướt phần hạn chế.")
kl = [("0,434 → 0,544", "test macro-F1 từ LeNet đến ensemble: xây từng bước giúp được, nhưng ít"),
      ("Thổi phồng 0,50", "nếu chia ngẫu nhiên: cách chia quan trọng hơn kiến trúc"),
      ("0,42 so với 0,82", "recall lớp 1 cảnh và lớp từ 2 cảnh ở test: cái khó nằm ở dữ liệu")]
for i, (so, giai) in enumerate(kl):
    x = 0.6 + i * 4.1
    hop(s, x, 1.35, 3.9, 1.45)
    chu(s, x + 0.25, 1.45, 3.4, 0.55, so, co=24, dam=True, mau=CAM, font=TIEU_DE)
    chu(s, x + 0.25, 2.03, 3.45, 0.7, giai, co=14, mau=XANH_NHAT)
chu(s, 0.6, 3.0, 5.4, 0.4, "Hạn chế", co=17, dam=True, mau=CAM)
chu(s, 6.7, 3.0, 6.0, 0.4, "Hướng giải quyết", co=17, dam=True, mau=CAM)
hc = [("Nhiều lớp chỉ có 1–4 cảnh quay; 11/52 lớp không đánh giá được", "Thu thêm cảnh quay cho các lớp ít cảnh, thêm ảnh ban đêm, trời mưa"),
      ("Mạng không biết từ chối ảnh không phải biển (23–32% vùng nền)", "Thêm lớp \"không phải biển\" hoặc một cách phát hiện ảnh lạ riêng"),
      ("Chưa chấm hệ YOLO tìm biển rồi mạng phân loại; YOLO sót khoảng 60% biển", "Đánh giá đầy đủ hệ hai bước trên test"),
      ("3 seed, 30 epoch: chênh dưới 0,04 phần lớn là nhiễu; vài bản chưa học xong", "Chạy thêm seed, train lâu hơn 30 epoch"),
      ("ResNet 33 conv (val 0,737), Swish (0,697) chỉ thử sau khi chấm test", "Chọn lại cấu hình trên một bộ test mới")]
for i, (van_de, cach) in enumerate(hc):
    y = 3.45 + i * 0.7
    hop(s, 0.6, y, 5.4, 0.6)
    chu(s, 0.8, y, 5.1, 0.6, van_de, co=13, dam=True, doc=MSO_ANCHOR.MIDDLE, cach=0)
    chu(s, 6.1, y, 0.5, 0.6, "→", co=20, mau=CAM, dam=True, doc=MSO_ANCHOR.MIDDLE, can=PP_ALIGN.CENTER, cach=0)
    hop(s, 6.7, y, 6.0, 0.6, "0F2747", vien="24558F")
    chu(s, 6.95, y, 5.6, 0.6, cach, co=14, mau=XANH_NHAT, doc=MSO_ANCHOR.MIDDLE, cach=0)

# ------------------------------------------------------------------ 21. dự phòng: cấu trúc các mạng
s = slide(19, "Cấu trúc các mạng tự xây",
          "Bảng từng lớp ở mục 5.2–5.6 và 5.9 của báo cáo. Receptive field tính theo công thức ở mục 4.1, tới conv hoặc pooling cuối.")
bang_slide(s, 0.6, 1.4, [2.0, 5.9, 1.0, 1.6, 1.6], [
    ("Mạng", "Cấu trúc", "Số conv", "Tham số", "RF cuối (px)"),
    ("LeNet", "2 × [conv 5×5, max pool], 6 và 16 kênh → FC 120 → 84 → 52", "2", "342.056", "16"),
    ("VGG nhỏ", "3 khối [2 conv 3×3, max pool], 32–64–128 kênh → FC 256 → 52", "6", "2.397.780", "36"),
    ("VGG + BN", "Như VGG nhỏ, thêm BN sau mỗi conv, conv bỏ bias", "6", "2.398.228", "36"),
    ("Mạng trơn 5 conv", "Conv đầu + 4 tầng × 1 conv, 32–64–128–256 kênh → GAP → FC 52", "5", "411.540", "19"),
    ("Mạng trơn 9 conv", "Như trên, mỗi tầng 2 conv", "9", "1.195.860", "49"),
    ("ResNet 9 conv", "Như mạng trơn 9 conv, mỗi tầng thêm nhánh tắt", "9", "1.239.764", "49"),
    ("Mạng trơn 33 conv", "4 tầng có 3, 4, 6, 3 khối, mỗi khối 2 conv", "33", "5.293.396", "225"),
    ("ResNet 33 conv", "Như mạng trơn 33 conv, mỗi khối thêm nhánh tắt", "33", "5.337.300", "225")],
    cao=0.5, dam=(6,), phai=(2, 3, 4))
gach(s, 0.6, 6.1, 12.1, 0.9, [
    [("Nhánh tắt chỉ thêm 43.904 tham số ", {"dam": True}), ("(conv 1×1 ở khối đầu của tầng 2–4), giống nhau ở bản 9 và 33 conv", {})],
    [("So sánh sạch ", {"dam": True}), ("là giữa các mạng cùng khung GAP; từ VGG sang khung này đổi nhiều thứ cùng lúc", {})]], co=14, cach=4)

# ------------------------------------------------------------------ 22. dự phòng: kiến trúc YOLOv8s
s = slide(20, "Kiến trúc YOLOv8s: 11.155.724 tham số",
          "Số liệu lấy bằng cách dựng yolov8s.yaml với 52 lớp trong Ultralytics 8.4.191, không tải trọng số. Mục 5.10 của báo cáo.")
yl = [("Backbone", "5.079.712", "Trích đặc trưng, cạnh 960 → 30 qua 5 conv stride 2, xen kẽ khối C2f; SPPF ở cuối"),
      ("Neck", "3.939.840", "Trộn đặc trưng 3 tỉ lệ: phóng to rồi ghép với tầng nông, sau đó thu nhỏ rồi ghép lại"),
      ("Head", "2.136.172", "Mỗi tỉ lệ có một nhánh đoán box và một nhánh đoán điểm của 52 lớp; không dùng anchor")]
for i, (ten, ts, giai) in enumerate(yl):
    x = 0.6 + i * 4.2
    hop(s, x, 1.45, 3.7, 2.45)
    chu(s, x + 0.25, 1.6, 3.2, 0.5, ten, co=20, dam=True)
    chu(s, x + 0.25, 2.05, 3.2, 0.5, ts + " tham số", co=17, dam=True, mau=CAM)
    chu(s, x + 0.25, 2.6, 3.25, 1.25, giai, co=15, mau=XANH_NHAT)
    if i < 2:
        duong(s, (x + 3.75, 2.67), (x + 4.15, 2.67), mau=CAM, day=2.25)
chu(s, 0.6, 4.2, 12.1, 0.4, "Ba lưới đầu ra ở cỡ ảnh 960, tổng 18.900 ô", co=17, dam=True, mau=CAM)
for i, (so, nhan) in enumerate((("120×120", "bước 8 px: biển nhỏ"), ("60×60", "bước 16 px"), ("30×30", "bước 32 px: biển lớn"))):
    so_lon(s, 0.6 + i * 4.2, 4.7, 3.7, so, nhan, co=30)
chu(s, 0.6, 6.45, 12.1, 0.5, [[("Vì sao cỡ 960: ", {"dam": True, "mau": CAM}),
                              ("ở 640, gần 10% box có cạnh ngắn dưới 8 px, nhỏ hơn một ô của lưới mịn nhất.", {})]], co=15)

# ------------------------------------------------------------------ sắp lại cho 10 phút
# thứ tự tạo ở trên: 0 phân công, 1 bài toán, 2 dữ liệu, 3 luồng xử lý, 4 A0→A7, 5 đếm tham số, 6 overfitting,
# 7 độ sâu, 8 optimizer/khởi tạo, 9 test, 10 phân tích lỗi, 11 B0, 12 OOD, 13 H1–H4, 14 demo, 15 khó khăn,
# 16 mạng chốt, 17 cảm ơn, 18 thí nghiệm chia dữ liệu, 19 kết luận và hạn chế, 20 cấu trúc các mạng, 21 kiến trúc YOLOv8s.
# Luồng: dữ liệu → các mạng, mạng chốt và kết quả → YOLO → các thí nghiệm → demo → kết luận, hạn chế.
# Slide dự phòng đặt sau trang cảm ơn, dùng khi cô hỏi.
CHINH = [0, 1, 2, 4, 16, 6, 7, 9, 11, 18, 10, 12, 14, 19, 17]  # bỏ slide 13 (H1–H4)
DU_PHONG = [3, 5, 20, 21, 8, 15]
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
