"""Dựng bản Word của báo cáo từ bao_cao/bao_cao_v2.md (nguồn duy nhất). Không sửa file Markdown.

Bố cục theo báo cáo mẫu của môn học cùng giảng viên: bìa có logo ĐHBK, mục lục tự sinh, mỗi chương một trang mới,
hình và bảng có chú thích, số trang ở chân trang. Phần chữ giữ nguyên như bản Markdown.

Mục lục là trường TOC của Word. Mở file lần đầu, Word hỏi "cập nhật các trường": chọn Có (hoặc chuột phải vào
mục lục → Update Field → Update entire table) để ra số trang.

Dùng (từ gốc repo): python bao_cao/tao_word.py   → bao_cao/bao_cao_v2.docx
"""
import os
import re

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_CELL_VERTICAL_ALIGNMENT, WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

GOC = os.path.dirname(os.path.abspath(__file__))
NGUON = os.path.join(GOC, "bao_cao_v2.md")
RA = os.path.join(GOC, "bao_cao_v2.docx")
LOGO = os.path.join(GOC, "hinh_v2", "logo_hust.png")
FONT, CO, CO_BANG, CO_CODE = "Times New Roman", 13, 11, 9
RONG = 16.0  # bề rộng phần chữ (cm): A4 21 cm trừ lề trái 3, phải 2
DO = RGBColor(0xC0, 0x00, 0x00)
XAM = "D9E2F3"


# ------------------------------------------------------------------ tiện ích XML
def dat_font(run, ten=FONT, co=None):
    run.font.name = ten
    rpr = run._element.get_or_add_rPr()
    rf = rpr.find(qn("w:rFonts"))
    if rf is None:
        rf = OxmlElement("w:rFonts")
        rpr.append(rf)
    for k in ("w:ascii", "w:hAnsi", "w:cs", "w:eastAsia"):
        rf.set(qn(k), ten)
    if co:
        run.font.size = Pt(co)


def to_nen(cell, mau):
    tcpr = cell._element.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), mau)
    tcpr.append(shd)


def truong(paragraph, lenh):
    """Chèn một trường Word (PAGE, TOC...)."""
    r = paragraph.add_run()
    for loai, chu in (("begin", None), (None, lenh), ("separate", None), (None, None), ("end", None)):
        if loai:
            e = OxmlElement("w:fldChar")
            e.set(qn("w:fldCharType"), loai)
            r._element.append(e)
        elif chu:
            e = OxmlElement("w:instrText")
            e.set(qn("xml:space"), "preserve")
            e.text = chu
            r._element.append(e)
        else:
            t = OxmlElement("w:t")
            t.text = "Chuột phải → Update Field để cập nhật mục lục."
            r._element.append(t)
    return r


def lien_ket(paragraph, url, co=CO):
    """Chèn địa chỉ web bấm được (chữ xanh, gạch chân)."""
    rid = paragraph.part.relate_to(url, RT.HYPERLINK, is_external=True)
    h = OxmlElement("w:hyperlink")
    h.set(qn("r:id"), rid)
    r = paragraph.add_run(url)
    dat_font(r, co=co)
    r.font.color.rgb, r.font.underline = RGBColor(0x05, 0x63, 0xC1), True
    h.append(r._element)
    paragraph._element.append(h)


def ke_duoi(paragraph):
    ppr = paragraph._element.get_or_add_pPr()
    b = OxmlElement("w:pBdr")
    e = OxmlElement("w:bottom")
    for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "1"), ("w:color", "808080")):
        e.set(qn(k), v)
    b.append(e)
    ppr.append(b)


# ------------------------------------------------------------------ công thức: LaTeX → phương trình Word (OMML)
# Chỉ hiểu một phần nhỏ của LaTeX, đủ cho các công thức trong báo cáo: \frac{}{}, x_{}, x^{}, \text{},
# \cdot, \times, \quad, \qquad, \max, \log, \sigma, nhóm {}. Phương trình Word sửa được trong Word như gõ tay.
KY_HIEU = {"cdot": "·", "times": "×", "quad": " ", "qquad": "  ", "sigma": "σ", "gamma": "γ",
           "beta": "β", "le": "≤", "ge": "≥", ",": " "}
HAM = {"max", "min", "log", "exp"}


def _m(tag, *con):
    e = OxmlElement("m:" + tag)
    for c in con:
        e.append(c)
    return e


def _m_run(chu, co, dung=False):
    """Một run trong phương trình. dung=True: chữ thường (không nghiêng), font của thân bài."""
    r = _m("r")
    if dung:
        r.append(_m("rPr", OxmlElement("m:nor")))
    rpr = OxmlElement("w:rPr")
    rf = OxmlElement("w:rFonts")
    for k in ("w:ascii", "w:hAnsi", "w:cs"):
        rf.set(qn(k), FONT if dung else "Cambria Math")
    rpr.append(rf)
    sz = OxmlElement("w:sz")
    sz.set(qn("w:val"), str(int(co * 2)))
    rpr.append(sz)
    r.append(rpr)
    t = OxmlElement("m:t")
    t.set(qn("xml:space"), "preserve")
    t.text = chu
    r.append(t)
    return r


def tex_omml(tex, co=CO):
    """Chuỗi LaTeX → phần tử m:oMath."""
    def nhom(i):
        # một nhóm {…} hoặc một ký tự / một lệnh
        while tex[i] == " ":
            i += 1
        if tex[i] == "{":
            e, i = day(i + 1)
            return e, i + 1
        return day(i, mot=True)

    def day(i, mot=False):
        ra = []
        while i < len(tex) and tex[i] != "}":
            c = tex[i]
            if c == " ":
                i += 1
                continue
            if c in "_^":
                coso = ra.pop() if ra else _m_run("", co)
                chi, i = nhom(i + 1)
                ten = "sSub" if c == "_" else "sSup"
                ra.append(_m(ten, _m("e", coso), _m("sub" if c == "_" else "sup", *chi)))
            elif c == "\\":
                m = re.match(r"\\([A-Za-z]+|.)", tex[i:])
                lenh, i = m.group(1), i + len(m.group(0))
                if lenh == "frac":
                    tu, i = nhom(i)
                    mau, i = nhom(i)
                    ra.append(_m("f", _m("num", *tu), _m("den", *mau)))
                elif lenh == "text":
                    j = tex.index("}", i)
                    ra.append(_m_run(tex[tex.index("{", i) + 1:j], co, dung=True))
                    i = j + 1
                elif lenh in HAM:
                    ra.append(_m_run(lenh, co, dung=True))
                elif lenh in ("left", "right"):
                    pass
                else:
                    ra.append(_m_run(KY_HIEU.get(lenh, lenh), co))
            elif c == "{":
                e, i = day(i + 1)
                ra.extend(e)
                i += 1
            else:
                ra.append(_m_run({"-": "−"}.get(c, c), co))
                i += 1
            if mot and ra:
                return ra, i
        return ra, i

    e, _ = day(0)
    return _m("oMath", *e)


def cong_thuc(doc, tex):
    """Phương trình đứng riêng một dòng, căn giữa."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(6)
    p._element.append(_m("oMathPara", tex_omml(tex)))
    return p


# ------------------------------------------------------------------ chữ trong dòng
INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*\s][^*]*\*|`[^`]+`|\[[^\]]+\]\([^)]+\)|\$[^$]+\$|<img [^>]+>)")


def them_chu(p, text, co=CO, dam=False, nghieng=False):
    for phan in INLINE.split(text):
        if not phan:
            continue
        d, n, code = dam, nghieng, False
        if phan.startswith("$") and phan.endswith("$") and len(phan) > 2:
            p._element.append(tex_omml(phan[1:-1], co))
            continue
        if phan.startswith("<img "):
            anh = re.search(r'src="([^"]+)"', phan).group(1)
            p.add_run().add_picture(os.path.join(GOC, anh), height=Cm(1.1))
            continue
        if phan.startswith("**") and phan.endswith("**") and len(phan) > 4:
            phan, d = phan[2:-2], True
        elif phan.startswith("`") and phan.endswith("`"):
            phan, code = phan[1:-1], True
        elif phan.startswith("[") and "](" in phan:
            chu, url = re.match(r"\[([^\]]+)\]\(([^)]+)\)", phan).groups()
            phan = chu if not url.startswith("http") else f"{chu} ({url})"
            phan = phan.replace("`", "")
        elif phan.startswith("*") and phan.endswith("*") and len(phan) > 2:
            phan, n = phan[1:-1], True
        if not phan:
            continue
        # trong chữ đậm có thể còn `code`
        for k, mau in enumerate(re.split(r"(`[^`]+`)", phan) if d else [phan]):
            if not mau:
                continue
            c2 = code or (mau.startswith("`") and mau.endswith("`"))
            r = p.add_run(mau.strip("`") if c2 else mau)
            r.bold, r.italic = d, n
            dat_font(r, "Consolas" if c2 else FONT, (co - 1.5) if c2 else co)


# ------------------------------------------------------------------ khối
def doan(doc, text, kieu=None, thut=0.0, co=CO, can=None, dam=False, nghieng=False, sau=4):
    p = doc.add_paragraph(style=kieu) if kieu else doc.add_paragraph()
    them_chu(p, text, co, dam, nghieng)
    pf = p.paragraph_format
    if thut:
        pf.left_indent = Cm(thut)
    pf.space_after = Pt(sau)
    if can:
        p.alignment = can
    return p


def muc_danh_sach(doc, text, cap, so=None):
    """Gạch đầu dòng (so=None) hoặc mục đánh số, cap 0/1/2. Viết tay số và dấu để không phụ thuộc numbering.xml."""
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.left_indent = Cm(0.9 + 0.8 * cap)
    pf.first_line_indent = Cm(-0.55)
    pf.space_after = Pt(2)
    dau = f"{so}." if so is not None else ("•", "–", "◦")[min(cap, 2)]
    r = p.add_run(dau + "\t")
    dat_font(r, co=CO)
    pf.tab_stops.add_tab_stop(Cm(0.9 + 0.8 * cap))
    them_chu(p, text)
    return p


def bang(doc, dong):
    rows = [[c.strip() for c in re.split(r"(?<!\\)\|", d.strip().strip("|"))] for d in dong]
    rows = [r for r in rows if not all(re.fullmatch(r":?-{2,}:?", c) for c in r if c)]
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    if doc.paragraphs:  # đoạn dẫn ngay trước bảng đi cùng trang với bảng
        doc.paragraphs[-1].paragraph_format.keep_with_next = True
    t = doc.add_table(rows=len(rows), cols=n)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    # cột rộng theo độ dài chữ dài nhất (có trần và sàn), cộng lại bằng bề rộng phần chữ
    sach = [[re.sub(r"[*`]", "", re.sub(r"<img [^>]+>", "xxxx", c)) for c in r] for r in rows]
    # sàn: đủ chỗ cho từ dài nhất của cột (không bẻ "342.056" hay "Bậc"); phần còn lại chia theo độ dài chữ
    tu = [max(len(w) for r in sach for w in (r[j].split() or [""])) for j in range(n)]
    san = [0.22 * max(3, t) + 0.35 for t in tu]
    dai = [max(1, min(40, max(len(r[j]) for r in sach)) - t) for j, t in enumerate(tu)]
    du = RONG - sum(san)
    rong = [a + du * d / sum(dai) for a, d in zip(san, dai)] if du > 0 else [RONG * a / sum(san) for a in san]
    for j, w in enumerate(rong):
        t.columns[j].width = Cm(w)
        for c in t.columns[j].cells:
            c.width = Cm(w)
    # dòng tiêu đề lặp lại khi bảng sang trang
    trpr = t.rows[0]._tr.get_or_add_trPr()
    th = OxmlElement("w:tblHeader")
    th.set(qn("w:val"), "true")
    trpr.append(th)
    for hang in t.rows:  # không cắt một hàng qua hai trang
        cs = OxmlElement("w:cantSplit")
        cs.set(qn("w:val"), "true")
        hang._tr.get_or_add_trPr().insert(0, cs)
    can_phai = [all(re.fullmatch(r"[\d.,%\s−+–-]*", r[j]) and r[j] for r in rows[1:] if r[j]) for j in range(n)]
    for i, r in enumerate(rows):
        for j, c in enumerate(r):
            cell = t.cell(i, j)
            p = cell.paragraphs[0]
            them_chu(p, c, CO_BANG, dam=(i == 0))
            p.paragraph_format.space_after = Pt(0)
            if i and can_phai[j]:
                p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
            if c.startswith("<img "):
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            if any(x.startswith("<img ") for x in r):  # hàng có ảnh: mọi ô căn giữa theo chiều dọc
                cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            if i == 0:
                to_nen(cell, XAM)
            if len(rows) <= 15 and i < len(rows) - 1:  # bảng ngắn: không cắt đôi qua hai trang
                p.paragraph_format.keep_with_next = True
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def khoi_code(doc, dong):
    for d in dong:
        p = doc.add_paragraph()
        # w:shd phải đứng trước w:spacing, w:ind trong w:pPr (thứ tự của schema), nên thêm trước khi đặt giãn dòng
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), "F2F2F2")
        p._element.get_or_add_pPr().append(shd)
        r = p.add_run(d.rstrip() or " ")
        dat_font(r, "Consolas", CO_CODE)
        pf = p.paragraph_format
        pf.space_after = Pt(0)
        pf.left_indent = Cm(0.5)
    doc.add_paragraph().paragraph_format.space_after = Pt(2)


def hinh(doc, duong):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.keep_with_next = True
    from PIL import Image
    w, h = Image.open(os.path.join(GOC, duong)).size
    rong = min(16.0, 14.0 * w / h)  # hình gần vuông thì giới hạn chiều cao khoảng 14 cm
    p.add_run().add_picture(os.path.join(GOC, duong), width=Cm(rong))


# ------------------------------------------------------------------ bìa
def bang_md(khoi):
    """Các dòng của một bảng Markdown → list các hàng (bỏ dòng kẻ ---)."""
    hang = [[c.strip() for c in d.strip().strip("|").split("|")] for d in khoi.strip().split("\n") if d.strip().startswith("|")]
    return [h for h in hang if not all(re.fullmatch(r":?-{2,}:?", c) for c in h if c)]


def bia(doc, ten_de_tai, thong_tin, thanh_vien):
    """Bìa theo mẫu báo cáo bài tập lớn của trường (bố cục theo bìa mẫu của lớp).

    thong_tin: dict Môn, Mã học phần, Mã lớp, Giảng viên hướng dẫn, Nhóm sinh viên thực hiện (đọc từ bao_cao_v2.md).
    thanh_vien: list (STT, Họ và tên, MSSV).
    """
    for chu in ("ĐẠI HỌC BÁCH KHOA HÀ NỘI", "TRƯỜNG CÔNG NGHỆ THÔNG TIN VÀ TRUYỀN THÔNG"):
        doan(doc, chu, co=14, can=WD_ALIGN_PARAGRAPH.CENTER, dam=True, sau=0)
    doan(doc, "———————— * ————————", co=11, can=WD_ALIGN_PARAGRAPH.CENTER, sau=12)
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.add_run().add_picture(LOGO, width=Cm(3.2))
    p.paragraph_format.space_after = Pt(20)
    doan(doc, "BÁO CÁO BÀI TẬP LỚN", co=20, can=WD_ALIGN_PARAGRAPH.CENTER, dam=True, sau=4)
    doan(doc, "Môn: " + thong_tin["Môn"], co=17, can=WD_ALIGN_PARAGRAPH.CENTER, dam=True, sau=12)
    doan(doc, "Đề tài: " + ten_de_tai, co=17, can=WD_ALIGN_PARAGRAPH.CENTER, dam=True, sau=16)
    for nhan in ("Giảng viên hướng dẫn", "Mã học phần", "Mã lớp", "Nhóm sinh viên thực hiện"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.5)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run(nhan + ": ")
        dat_font(r, co=CO)
        r.bold = True
        dat_font(p.add_run(thong_tin.get(nhan, "")), co=CO)
    if thong_tin.get("Mã nguồn"):
        p = doc.add_paragraph()
        p.paragraph_format.left_indent = Cm(1.5)
        p.paragraph_format.space_after = Pt(3)
        r = p.add_run("Mã nguồn: ")
        dat_font(r, co=CO)
        r.bold = True
        lien_ket(p, thong_tin["Mã nguồn"])
    t = doc.add_table(rows=len(thanh_vien), cols=3)
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for i, hang in enumerate(thanh_vien):
        for j, (v, w) in enumerate(zip(hang, (2.4, 6.4, 4.2))):
            c = t.cell(i, j)
            c.width = Cm(w)
            p = c.paragraphs[0]
            p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            p.paragraph_format.space_after = Pt(0)
            them_chu(p, v, CO, dam=(i == 0))
    # khung ngoài và một đường dưới dòng tiêu đề, như bìa mẫu
    tblpr = t._tbl.tblPr
    bd = OxmlElement("w:tblBorders")
    for canh in ("top", "left", "bottom", "right"):
        e = OxmlElement(f"w:{canh}")
        for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "0"), ("w:color", "000000")):
            e.set(qn(k), v)
        bd.append(e)
    tblpr.append(bd)
    for c in t.rows[0].cells:
        tcpr = c._element.get_or_add_tcPr()
        b = OxmlElement("w:tcBorders")
        e = OxmlElement("w:bottom")
        for k, v in (("w:val", "single"), ("w:sz", "6"), ("w:space", "0"), ("w:color", "000000")):
            e.set(qn(k), v)
        b.append(e)
        tcpr.append(b)
    p = doan(doc, "Hà Nội – 12/2026", co=14, can=WD_ALIGN_PARAGRAPH.CENTER, dam=True, nghieng=True)
    p.paragraph_format.space_before = Pt(36)


# ------------------------------------------------------------------ chính
def main():
    import argparse
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--nguon", default=NGUON, help="file Markdown nguồn (mặc định bao_cao/bao_cao_v2.md)")
    ap.add_argument("--ra", default=RA, help="file Word ra (mặc định bao_cao/bao_cao_v2.docx)")
    args = ap.parse_args()
    md = open(args.nguon, encoding="utf-8").read()
    ten = re.search(r"^# (.+)$", md, flags=re.M).group(1)
    # bỏ phần đầu của bản Markdown (tiêu đề, bảng mã nguồn, mục lục Markdown): bản Word có bìa và mục lục riêng
    quy_uoc = md[md.index("**Quy ước số liệu.**"):md.index("---", md.index("**Quy ước số liệu.**"))]
    bang_dau = re.findall(r"(?:^\|.*\|\n)+", md[:md.index("## Tóm tắt")], flags=re.M)
    thong_tin = {h[0]: h[1] for h in bang_md(bang_dau[0]) if h[0]}
    thanh_vien = bang_md(bang_dau[1])
    than = md[md.index("## Tóm tắt"):]
    ml0 = than.index("## Mục lục")
    ml1 = than.index("\n## ", ml0 + 5)
    than = than[:ml0] + than[ml1 + 1:]

    doc = Document()
    sec = doc.sections[0]
    sec.page_height, sec.page_width = Cm(29.7), Cm(21.0)
    sec.left_margin, sec.right_margin, sec.top_margin, sec.bottom_margin = Cm(3), Cm(2), Cm(2), Cm(2)
    st = doc.styles["Normal"]
    st.font.name, st.font.size = FONT, Pt(CO)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    st.paragraph_format.line_spacing = 1.25
    st.paragraph_format.space_after = Pt(4)
    for ten_kieu, co, truoc, sau in (("Heading 1", 16, 0, 12), ("Heading 2", 14, 12, 6), ("Heading 3", 13, 8, 4)):
        k = doc.styles[ten_kieu]
        k.font.name, k.font.size, k.font.bold = FONT, Pt(co), True
        k.font.color.rgb = RGBColor(0x1F, 0x3A, 0x68)
        k.element.rPr.rFonts.set(qn("w:ascii"), FONT)
        k.element.rPr.rFonts.set(qn("w:hAnsi"), FONT)
        k.paragraph_format.space_before, k.paragraph_format.space_after = Pt(truoc), Pt(sau)
        k.paragraph_format.keep_with_next = True

    bia(doc, ten, thong_tin, thanh_vien)
    # các trang sau bìa có số trang
    sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
    sec2.footer.is_linked_to_previous = False
    fp = sec2.footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    truong(fp, "PAGE")
    doc.add_heading("Mục lục", level=1)
    truong(doc.add_paragraph(), 'TOC \\o "1-2" \\h \\z \\u')
    doc.add_paragraph().add_run().add_break(WD_BREAK.PAGE)

    dong = than.split("\n")
    i, chuong_dau = 0, True
    while i < len(dong):
        d = dong[i]
        s = d.strip()
        if not s or s == "---":
            i += 1
            continue
        if s.startswith("```"):
            j = i + 1
            while not dong[j].strip().startswith("```"):
                j += 1
            khoi_code(doc, dong[i + 1:j])
            i = j + 1
            continue
        if d.startswith("    ") and not re.match(r"\s*([-*]|\d+\.) ", d) and not s.startswith("|"):
            j = i
            while j < len(dong) and dong[j].startswith("    "):
                j += 1
            khoi_code(doc, [x[4:] for x in dong[i:j]])
            i = j
            continue
        m = re.match(r"^(#{2,4}) (.+)$", d)
        if m:
            cap = len(m.group(1)) - 1
            if cap == 1:
                # bỏ các đoạn trống (khoảng cách sau bảng) ở cuối chương trước: chúng có thể tràn sang một trang trắng
                while doc.paragraphs and not doc.paragraphs[-1].text.strip() and \
                        not doc.paragraphs[-1]._element.xpath(".//w:drawing|.//w:br|.//w:fldChar"):
                    e = doc.paragraphs[-1]._element
                    e.getparent().remove(e)
                h = doc.add_heading(m.group(2), level=1)
                # mỗi chương sang trang mới bằng thuộc tính của tiêu đề, không dùng đoạn ngắt trang riêng
                # (đoạn ngắt trang rơi đúng đầu trang sẽ để lại một trang trắng)
                h.paragraph_format.page_break_before = not chuong_dau
                chuong_dau = False
            else:
                h = doc.add_heading(m.group(2), level=cap)
            for r in h.runs:
                dat_font(r, co=None)
            if m.group(2) == "Tóm tắt":
                # chép "Quy ước số liệu" của bản Markdown vào đầu phần tóm tắt
                for x in quy_uoc.strip().split("\n"):
                    x = x.strip()
                    if x.startswith("- "):
                        muc_danh_sach(doc, x[2:], 0)
                    elif x:
                        doan(doc, x)
            i += 1
            continue
        if s.startswith("$$") and s.endswith("$$") and len(s) > 4:
            cong_thuc(doc, s[2:-2].strip())
            i += 1
            continue
        if s.startswith("|"):
            j = i
            while j < len(dong) and dong[j].strip().startswith("|"):
                j += 1
            bang(doc, dong[i:j])
            i = j
            continue
        mh = re.match(r"!\[[^\]]*\]\(([^)]+)\)", s)
        if mh:
            hinh(doc, mh.group(1))
            i += 1
            continue
        if re.match(r"^\*Hình \d+\.", s):
            doan(doc, s.strip("*"), co=11, can=WD_ALIGN_PARAGRAPH.CENTER, nghieng=True, sau=10)
            i += 1
            continue
        if re.match(r"^\*Bảng \d+\.", s):  # tên bảng đặt trên bảng, đi cùng trang với bảng
            if doc.paragraphs[-1].text.strip():  # câu dẫn đi cùng trang với tên bảng
                doc.paragraphs[-1].paragraph_format.keep_with_next = True
            p = doan(doc, s.strip("*"), co=11, can=WD_ALIGN_PARAGRAPH.CENTER, nghieng=True, sau=3)
            p.paragraph_format.space_before = Pt(4)
            p.paragraph_format.keep_with_next = True
            i += 1
            continue
        ind = len(d) - len(d.lstrip(" "))
        mb = re.match(r"^[-*] (.+)$", s)
        mn = re.match(r"^(\d+)\. (.+)$", s)
        cap = 0 if ind < 2 else (1 if ind < 5 else 2)
        if mb:
            muc_danh_sach(doc, mb.group(1), cap)
        elif mn:
            muc_danh_sach(doc, mn.group(2), cap, so=int(mn.group(1)))
        else:
            doan(doc, s, thut=(0.9 + 0.8 * (cap - 1)) if ind >= 2 else 0, can=WD_ALIGN_PARAGRAPH.JUSTIFY)
        i += 1

    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None and zoom.get(qn("w:percent")) is None:
        zoom.set(qn("w:percent"), "100")
    doc.core_properties.title = ten
    doc.core_properties.author = "Nhóm 15"
    doc.core_properties.last_modified_by = "Nhóm 15"
    doc.save(args.ra)
    print("Đã ghi", args.ra)


if __name__ == "__main__":
    main()
