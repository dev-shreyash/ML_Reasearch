"""Build the final NMITD MCA Research Report DOCX by cloning the official template.

Preserves 100% of `docs/Research Report format updated.docx` design assets:
- Embedded NMITD logo/media (`image1.wmf`, `image2.png`, `oleObject1.bin`)
- Bordered Title Page and 3 separate individualized Project Certificate XML pages
- `TableGrid` styling, `styles.xml`, `theme1.xml`, `A4` page geometry
- Exact NMITD typography: Times New Roman, Bold 22pt Title, Bold 18pt Chapters,
  Bold 12pt Sections/Subsections, 12pt Body Text with 1.5 line spacing, and
  bottom-centered page numbering.

Populates INDEX, List of Figures, List of Tables, and Chapters 3-12 strictly
from verified Colab/local outputs (`model/artifacts/metrics_summary.json`),
CSV analytics, 11 embedded PNG figures, and verified peer-reviewed references.
"""

from __future__ import annotations

import copy
import csv
import json
from pathlib import Path
import re
import struct
import sys
from typing import Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET
import zipfile

DOCS_DIR = Path(__file__).resolve().parent
if str(DOCS_DIR) not in sys.path:
    sys.path.insert(0, str(DOCS_DIR))

from report_content import ReportContext, build_all_chapters  # noqa: E402


W_NS = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
WP_NS = "http://schemas.openxmlformats.org/drawingml/2006/wordprocessingDrawing"
WP14_NS = "http://schemas.microsoft.com/office/word/2010/wordprocessingDrawing"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
A14_NS = "http://schemas.microsoft.com/office/drawing/2010/main"
PIC_NS = "http://schemas.openxmlformats.org/drawingml/2006/picture"
V_NS = "urn:schemas-microsoft-com:vml"
O_NS = "urn:schemas-microsoft-com:office:office"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

TEMPLATE_DOCX = "docs/Research Report format updated.docx"
OUTPUT_DOCX = "docs/MCA_Research_Report_Final.docx"
CSV_FILE = "data/Copy of Student Wellbeing Survey Responses - Form responses 1.csv"
PAGE_MAP_FILE = "docs/page_map.json"

PROJECT_TITLE = (
    "Early Mental Health Screening and Barrier Analysis for College Students "
    "in Rural and Semi-Urban Areas Using Machine Learning"
)
STUDENTS = [
    ("Shreyash Bhosale", "2018173"),
    ("Harsh Kadam", "2018163"),
    ("Namira Mulla", "2018165"),
]
ACADEMIC_YEAR = "2026-2027"
GUIDE_NAME = "Dr. Ruchi Gupta"


def w_tag(local: str) -> str:
    return f"{{{W_NS}}}{local}"


def read_png_dimensions(png_bytes: bytes) -> Tuple[int, int]:
    """Read width and height (pixels) from a PNG IHDR chunk without Pillow."""
    if not png_bytes.startswith(b"\x89PNG\r\n\x1a\n"):
        raise ValueError("Invalid PNG data")
    w, h = struct.unpack(">II", png_bytes[16:24])
    return int(w), int(h)


def make_rpr(size_pt: int = 12, bold: bool = False, italic: bool = False, font_name: str = "Times New Roman") -> ET.Element:
    rpr = ET.Element(w_tag("rPr"))
    rfonts = ET.SubElement(rpr, w_tag("rFonts"))
    rfonts.set(w_tag("ascii"), font_name)
    rfonts.set(w_tag("hAnsi"), font_name)
    rfonts.set(w_tag("cs"), font_name)
    if bold:
        ET.SubElement(rpr, w_tag("b"))
        ET.SubElement(rpr, w_tag("bCs"))
    if italic:
        ET.SubElement(rpr, w_tag("i"))
        ET.SubElement(rpr, w_tag("iCs"))
    sz = ET.SubElement(rpr, w_tag("sz"))
    sz.set(w_tag("val"), str(size_pt * 2))
    szcs = ET.SubElement(rpr, w_tag("szCs"))
    szcs.set(w_tag("val"), str(size_pt * 2))
    return rpr


def attach_bookmark_after_ppr(p: ET.Element, bm_id: int, bm_name: str) -> None:
    """Insert bookmarkStart strictly AFTER w:pPr (required by OOXML schema) and bookmarkEnd at tail."""
    bs = ET.Element(w_tag("bookmarkStart"), {w_tag("id"): str(bm_id), w_tag("name"): bm_name})
    be = ET.Element(w_tag("bookmarkEnd"), {w_tag("id"): str(bm_id)})
    ppr = p.find(w_tag("pPr"))
    insert_idx = 1 if (ppr is not None and list(p)[0] is ppr) else 0
    p.insert(insert_idx, bs)
    p.append(be)


def add_formatted_runs(
    p: ET.Element,
    text: str,
    *,
    size_pt: int,
    bold: bool,
    italic: bool,
) -> None:
    """Split backtick-wrapped inline code spans into clean Courier New runs (zero backticks)."""
    parts = re.split(r"(`[^`]+`)", text)
    for part in parts:
        if not part:
            continue
        if part.startswith("`") and part.endswith("`") and len(part) >= 2:
            content = part[1:-1]
            fname = "Courier New"
            sz = max(9, size_pt - 1)
        else:
            content = part
            fname = "Times New Roman"
            sz = size_pt
        r = ET.SubElement(p, w_tag("r"))
        r.append(make_rpr(size_pt=sz, bold=bold, italic=italic, font_name=fname))
        t = ET.SubElement(r, w_tag("t"))
        if content.startswith(" ") or content.endswith(" ") or "  " in content:
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = content


def make_para(
    text: str = "",
    *,
    size_pt: int = 12,
    bold: bool = False,
    italic: bool = False,
    align: str = "both",
    line_spacing: int = 360,
    space_before: int = 0,
    space_after: int = 120,
    page_break_before: bool = False,
    keep_next: bool = False,
    bookmark: Optional[Tuple[int, str]] = None,
) -> ET.Element:
    p = ET.Element(w_tag("p"))
    ppr = ET.SubElement(p, w_tag("pPr"))
    if page_break_before:
        ET.SubElement(ppr, w_tag("pageBreakBefore"))
    if keep_next:
        ET.SubElement(ppr, w_tag("keepNext"))
    sp = ET.SubElement(ppr, w_tag("spacing"))
    sp.set(w_tag("before"), str(space_before))
    sp.set(w_tag("after"), str(space_after))
    sp.set(w_tag("line"), str(line_spacing))
    sp.set(w_tag("lineRule"), "auto")
    if align:
        jc = ET.SubElement(ppr, w_tag("jc"))
        jc.set(w_tag("val"), align)
    ppr.append(make_rpr(size_pt=size_pt, bold=bold, italic=italic))

    if text:
        add_formatted_runs(p, text, size_pt=size_pt, bold=bold, italic=italic)

    if bookmark is not None:
        attach_bookmark_after_ppr(p, bookmark[0], bookmark[1])

    return p


def make_bullet(lead_bold: str, rest: str) -> ET.Element:
    use_align = "left" if ("/" in rest or "`" in rest or "http" in rest) else "both"
    p = make_para("", size_pt=12, align=use_align, space_after=80)
    ppr = p.find(w_tag("pPr"))
    ind = ET.SubElement(ppr, w_tag("ind"))
    ind.set(w_tag("left"), "420")
    ind.set(w_tag("hanging"), "240")

    r_bul = ET.SubElement(p, w_tag("r"))
    r_bul.append(make_rpr(12, bold=False))
    t_bul = ET.SubElement(r_bul, w_tag("t"))
    t_bul.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
    t_bul.text = "•  "

    if lead_bold:
        add_formatted_runs(p, lead_bold, size_pt=12, bold=True, italic=False)

    if rest:
        add_formatted_runs(p, rest, size_pt=12, bold=False, italic=False)
    return p


def make_chapter_heading(ch_num: int, title: str, bm_id: int) -> List[ET.Element]:
    return [
        make_para(
            f"CHAPTER {ch_num}",
            size_pt=18,
            bold=True,
            align="center",
            space_before=120,
            space_after=60,
            page_break_before=True,
            keep_next=True,
            bookmark=(bm_id, f"_Ch{ch_num}"),
        ),
        make_para(
            title.upper(),
            size_pt=18,
            bold=True,
            align="center",
            space_before=0,
            space_after=200,
            keep_next=True,
        ),
    ]


def make_section(title: str) -> ET.Element:
    return make_para(title, size_pt=12, bold=True, align="left", space_before=180, space_after=80, keep_next=True)


def make_subsection(title: str) -> ET.Element:
    return make_para(title, size_pt=12, bold=True, align="left", space_before=140, space_after=60, keep_next=True)


def make_table(headers: List[str], rows: List[List[str]], col_widths_dxa: List[int], font_pt: int = 10) -> ET.Element:
    tbl = ET.Element(w_tag("tbl"))
    tbl_pr = ET.SubElement(tbl, w_tag("tblPr"))
    ts = ET.SubElement(tbl_pr, w_tag("tblStyle"))
    ts.set(w_tag("val"), "TableGrid")
    tw = ET.SubElement(tbl_pr, w_tag("tblW"))
    tw.set(w_tag("w"), str(sum(col_widths_dxa)))
    tw.set(w_tag("type"), "dxa")

    borders = ET.SubElement(tbl_pr, w_tag("tblBorders"))
    for bname in ("top", "left", "bottom", "right", "insideH", "insideV"):
        b = ET.SubElement(borders, w_tag(bname))
        b.set(w_tag("val"), "single")
        b.set(w_tag("sz"), "4")
        b.set(w_tag("space"), "0")
        b.set(w_tag("color"), "auto")

    grid = ET.SubElement(tbl, w_tag("tblGrid"))
    for w_dxa in col_widths_dxa:
        gc = ET.SubElement(grid, w_tag("gridCol"))
        gc.set(w_tag("w"), str(w_dxa))

    def build_row(cells: List[str], is_header: bool) -> ET.Element:
        tr = ET.Element(w_tag("tr"))
        tr_pr = ET.SubElement(tr, w_tag("trPr"))
        ET.SubElement(tr_pr, w_tag("cantSplit"))
        if is_header:
            ET.SubElement(tr_pr, w_tag("tblHeader"))
        for idx, text in enumerate(cells):
            tc = ET.SubElement(tr, w_tag("tc"))
            tc_pr = ET.SubElement(tc, w_tag("tcPr"))
            tcw = ET.SubElement(tc_pr, w_tag("tcW"))
            tcw.set(w_tag("w"), str(col_widths_dxa[idx]))
            tcw.set(w_tag("type"), "dxa")
            if is_header:
                shd = ET.SubElement(tc_pr, w_tag("shd"))
                shd.set(w_tag("val"), "clear")
                shd.set(w_tag("color"), "auto")
                shd.set(w_tag("fill"), "F1F5F9")
            mar = ET.SubElement(tc_pr, w_tag("tcMar"))
            for side, val in (("top", "70"), ("bottom", "70"), ("left", "100"), ("right", "100")):
                m = ET.SubElement(mar, w_tag(side))
                m.set(w_tag("w"), val)
                m.set(w_tag("type"), "dxa")
            tc.append(
                make_para(
                    text,
                    size_pt=font_pt,
                    bold=is_header,
                    align="left",
                    line_spacing=276,
                    space_before=0,
                    space_after=0,
                )
            )
        return tr

    tbl.append(build_row(headers, True))
    for r in rows:
        tbl.append(build_row(r, False))
    return tbl


def make_callout_box(title: str, lines: List[str]) -> ET.Element:
    """Create a bordered shaded academic box for Algorithms and Formal Specifications."""
    tbl = ET.Element(w_tag("tbl"))
    tbl_pr = ET.SubElement(tbl, w_tag("tblPr"))
    tw = ET.SubElement(tbl_pr, w_tag("tblW"))
    tw.set(w_tag("w"), "9000")
    tw.set(w_tag("type"), "dxa")

    borders = ET.SubElement(tbl_pr, w_tag("tblBorders"))
    for bname, sz in (("top", "12"), ("bottom", "12"), ("left", "18"), ("right", "6")):
        b = ET.SubElement(borders, w_tag(bname))
        b.set(w_tag("val"), "single")
        b.set(w_tag("sz"), sz)
        b.set(w_tag("space"), "0")
        b.set(w_tag("color"), "334155")

    grid = ET.SubElement(tbl, w_tag("tblGrid"))
    gc = ET.SubElement(grid, w_tag("gridCol"))
    gc.set(w_tag("w"), "9000")

    tr = ET.SubElement(tbl, w_tag("tr"))
    tr_pr = ET.SubElement(tr, w_tag("trPr"))
    ET.SubElement(tr_pr, w_tag("cantSplit"))
    tc = ET.SubElement(tr, w_tag("tc"))
    tc_pr = ET.SubElement(tc, w_tag("tcPr"))
    tcw = ET.SubElement(tc_pr, w_tag("tcW"))
    tcw.set(w_tag("w"), "9000")
    tcw.set(w_tag("type"), "dxa")
    shd = ET.SubElement(tc_pr, w_tag("shd"))
    shd.set(w_tag("val"), "clear")
    shd.set(w_tag("color"), "auto")
    shd.set(w_tag("fill"), "F8FAFC")
    mar = ET.SubElement(tc_pr, w_tag("tcMar"))
    for side, val in (("top", "100"), ("bottom", "100"), ("left", "140"), ("right", "140")):
        m = ET.SubElement(mar, w_tag(side))
        m.set(w_tag("w"), val)
        m.set(w_tag("type"), "dxa")

    tc.append(make_para(title, size_pt=11, bold=True, align="left", line_spacing=276, space_before=0, space_after=60))
    for ln in lines:
        tc.append(make_para(ln, size_pt=10, bold=False, align="left", line_spacing=260, space_before=0, space_after=40))
    return tbl


def make_figure_block(
    rid: str,
    doc_pr_id: int,
    png_bytes: bytes,
    caption: str,
    max_width_emu: int = 5600000,
    bookmark: Optional[Tuple[int, str]] = None,
) -> List[ET.Element]:
    w_px, h_px = read_png_dimensions(png_bytes)
    cx = max_width_emu
    cy = int(cx * (h_px / w_px))
    if cy > 4100000:
        cy = 4100000
        cx = int(cy * (w_px / h_px))

    p = ET.Element(w_tag("p"))
    ppr = ET.SubElement(p, w_tag("pPr"))
    jc = ET.SubElement(ppr, w_tag("jc"))
    jc.set(w_tag("val"), "center")
    sp = ET.SubElement(ppr, w_tag("spacing"))
    sp.set(w_tag("before"), "120")
    sp.set(w_tag("after"), "60")
    ET.SubElement(ppr, w_tag("keepNext"))

    r = ET.SubElement(p, w_tag("r"))
    drawing = ET.SubElement(r, w_tag("drawing"))
    inline = ET.SubElement(drawing, f"{{{WP_NS}}}inline", {"distT": "0", "distB": "0", "distL": "0", "distR": "0"})
    ET.SubElement(inline, f"{{{WP_NS}}}extent", {"cx": str(cx), "cy": str(cy)})
    ET.SubElement(inline, f"{{{WP_NS}}}effectExtent", {"l": "0", "t": "0", "r": "0", "b": "0"})
    ET.SubElement(inline, f"{{{WP_NS}}}docPr", {"id": str(doc_pr_id), "name": f"Figure {doc_pr_id}"})
    cNv = ET.SubElement(inline, f"{{{WP_NS}}}cNvGraphicFramePr")
    ET.SubElement(cNv, f"{{{A_NS}}}graphicFrameLocks", {"noChangeAspect": "1"})

    graphic = ET.SubElement(inline, f"{{{A_NS}}}graphic")
    gdata = ET.SubElement(graphic, f"{{{A_NS}}}graphicData", {"uri": "http://schemas.openxmlformats.org/drawingml/2006/picture"})
    pic = ET.SubElement(gdata, f"{{{PIC_NS}}}pic")
    nvPic = ET.SubElement(pic, f"{{{PIC_NS}}}nvPicPr")
    ET.SubElement(nvPic, f"{{{PIC_NS}}}cNvPr", {"id": str(doc_pr_id), "name": f"Figure_{doc_pr_id}.png"})
    ET.SubElement(nvPic, f"{{{PIC_NS}}}cNvPicPr")
    blipFill = ET.SubElement(pic, f"{{{PIC_NS}}}blipFill")
    blip = ET.SubElement(blipFill, f"{{{A_NS}}}blip")
    blip.set(f"{{{R_NS}}}embed", rid)
    stretch = ET.SubElement(blipFill, f"{{{A_NS}}}stretch")
    ET.SubElement(stretch, f"{{{A_NS}}}fillRect")
    spPr = ET.SubElement(pic, f"{{{PIC_NS}}}spPr")
    xfrm = ET.SubElement(spPr, f"{{{A_NS}}}xfrm")
    ET.SubElement(xfrm, f"{{{A_NS}}}off", {"x": "0", "y": "0"})
    ET.SubElement(xfrm, f"{{{A_NS}}}ext", {"cx": str(cx), "cy": str(cy)})
    prstGeom = ET.SubElement(spPr, f"{{{A_NS}}}prstGeom", {"prst": "rect"})
    ET.SubElement(prstGeom, f"{{{A_NS}}}avLst")

    cap_p = make_para(
        caption,
        size_pt=11,
        italic=True,
        align="center",
        line_spacing=276,
        space_before=20,
        space_after=160,
        bookmark=bookmark,
    )
    return [p, cap_p]


def replace_paragraph_text_preserving_ppr(p: ET.Element, lines: List[Tuple[str, int, bool]]) -> None:
    """Replace runs in a template paragraph while keeping its exact <w:pPr> (borders, spacing, align)."""
    ppr = p.find(w_tag("pPr"))
    for child in list(p):
        if child is not ppr:
            p.remove(child)
    for idx, (txt, size_pt, bold) in enumerate(lines):
        r = ET.SubElement(p, w_tag("r"))
        r.append(make_rpr(size_pt=size_pt, bold=bold))
        t = ET.SubElement(r, w_tag("t"))
        if txt.startswith(" ") or txt.endswith(" "):
            t.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
        t.text = txt
        if idx < len(lines) - 1:
            ET.SubElement(r, w_tag("br"))


def add_pageref_to_cell(tc: ET.Element, bm_name: str, fallback_text: str) -> None:
    """Populate a table cell with a live Word PAGEREF field centered in Times New Roman 12pt."""
    for p in tc.findall(w_tag("p")):
        tc.remove(p)
    p = ET.SubElement(tc, w_tag("p"))
    ppr = ET.SubElement(p, w_tag("pPr"))
    jc = ET.SubElement(ppr, w_tag("jc"))
    jc.set(w_tag("val"), "center")
    ppr.append(make_rpr(12, bold=False))

    def add_fld(fld_type: Optional[str] = None, instr: Optional[str] = None, txt: Optional[str] = None) -> None:
        r = ET.SubElement(p, w_tag("r"))
        r.append(make_rpr(12, bold=False))
        if fld_type is not None:
            fc = ET.SubElement(r, w_tag("fldChar"))
            fc.set(w_tag("fldCharType"), fld_type)
        if instr is not None:
            it = ET.SubElement(r, w_tag("instrText"))
            it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            it.text = instr
        if txt is not None:
            t = ET.SubElement(r, w_tag("t"))
            t.text = txt

    add_fld(fld_type="begin")
    add_fld(instr=f" PAGEREF {bm_name} \\h ")
    add_fld(fld_type="separate")
    add_fld(txt=fallback_text)
    add_fld(fld_type="end")


def build_footer_xml() -> bytes:
    """Create bottom-centered page number footer per template instructions."""
    root = ET.Element(w_tag("ftr"))
    p = ET.SubElement(root, w_tag("p"))
    ppr = ET.SubElement(p, w_tag("pPr"))
    jc = ET.SubElement(ppr, w_tag("jc"))
    jc.set(w_tag("val"), "center")
    ppr.append(make_rpr(12, bold=False))

    for kind, val in (("begin", None), ("instr", " PAGE "), ("separate", None), ("text", "2"), ("end", None)):
        r = ET.SubElement(p, w_tag("r"))
        r.append(make_rpr(12, bold=False))
        if kind in ("begin", "separate", "end"):
            fc = ET.SubElement(r, w_tag("fldChar"))
            fc.set(w_tag("fldCharType"), kind)
        elif kind == "instr":
            it = ET.SubElement(r, w_tag("instrText"))
            it.set("{http://www.w3.org/XML/1998/namespace}space", "preserve")
            it.text = val
        else:
            t = ET.SubElement(r, w_tag("t"))
            t.text = val
    return ET.tostring(root, encoding="utf-8", xml_declaration=True)


def compute_csv_counts(csv_path: Path) -> Dict[str, object]:
    """Read exact descriptive counts from the 170-row CSV for report tables."""
    with csv_path.open(encoding="utf-8", newline="") as f:
        rows = list(csv.reader(f))[1:]
    valid = [r for r in rows if all(r[c].strip() for c in range(2, 24))]
    from collections import Counter

    def counts(idx: int) -> List[Tuple[str, int, float]]:
        c = Counter(r[idx].strip() for r in valid)
        return [(k, v, round(v / len(valid) * 100, 2)) for k, v in c.most_common()]

    geo_risk: Dict[str, Dict[str, int]] = {}
    for r in valid:
        g = re.split(r"\s+[\u2014-]\s+", str(r[2]))[0].strip()
        p = int(r[20][0]) + int(r[21][0])
        g2 = int(r[22][0]) + int(r[23][0])
        lvl = "High" if (p >= 3 or g2 >= 3) else ("Moderate" if (p + g2) >= 3 else "Low")
        geo_risk.setdefault(g, {"Low": 0, "Moderate": 0, "High": 0})
        geo_risk[g][lvl] += 1

    feat_opts = [
        "100% Anonymous Self-Check Assessments (No login/email required)",
        "AI Chat Companion for venting without judgment",
        "2-Minute Exam Anxiety & Sleep Relaxation Audio/Exercises",
        "Support in Marathi, Hindi, and Hinglish",
        "Direct one-tap access to free Government Helplines (like Tele-MANAS)",
        "Lightweight web app that works smoothly on slow mobile data",
    ]
    return {
        "n_total": len(rows),
        "n_valid": len(valid),
        "q1_geo": counts(2),
        "q5_eng_mean": round(sum(float(r[6]) for r in valid) / len(valid), 3),
        "q17_comfort_mean": round(sum(float(r[18].rstrip("%")) for r in valid) / len(valid), 2),
        "geo_risk": geo_risk,
        "q18_features": [
            (o, sum(1 for r in valid if o in r[19]), round(sum(1 for r in valid if o in r[19]) / len(valid) * 100, 2))
            for o in feat_opts
        ],
    }


def make_unique_certificate_ids(cert_els: List[ET.Element], cert_num: int) -> None:
    """Assign distinct drawing docPr & VML shape IDs on each cloned Certificate page."""
    base_id = 300 + cert_num * 20
    offset = 0
    for el in cert_els:
        for dp in el.iter(f"{{{WP_NS}}}docPr"):
            dp.set("id", str(base_id + offset))
            dp.set("name", f"Cert{cert_num}_Box_{offset}")
            offset += 1
        for rect in el.iter(f"{{{V_NS}}}rect"):
            rect.set("id", f"Cert{cert_num}_Rect_{offset}")
            rect.set(f"{{{O_NS}}}spid", f"_x0000_s{1200 + cert_num * 20 + offset}")
            offset += 1


def main(base_dir: Path = Path(".")) -> None:
    metrics = json.loads((base_dir / "model" / "artifacts" / "metrics_summary.json").read_text(encoding="utf-8"))
    csv_stats = compute_csv_counts(base_dir / CSV_FILE)
    page_map_path = base_dir / PAGE_MAP_FILE
    page_map: Dict[str, str] = json.loads(page_map_path.read_text(encoding="utf-8")) if page_map_path.exists() else {}

    prefixes = {
        "wpc": "http://schemas.microsoft.com/office/word/2010/wordprocessingCanvas",
        "cx": "http://schemas.microsoft.com/office/drawing/2014/chartex",
        "cx1": "http://schemas.microsoft.com/office/drawing/2015/9/8/chartex",
        "mc": "http://schemas.openxmlformats.org/markup-compatibility/2006",
        "o": O_NS,
        "r": R_NS,
        "m": "http://schemas.openxmlformats.org/officeDocument/2006/math",
        "v": V_NS,
        "wp14": WP14_NS,
        "wp": WP_NS,
        "w10": "urn:schemas-microsoft-com:office:word",
        "w": W_NS,
        "w14": "http://schemas.microsoft.com/office/word/2010/wordml",
        "w15": "http://schemas.microsoft.com/office/word/2012/wordml",
        "w16se": "http://schemas.microsoft.com/office/word/2015/wordml/symex",
        "wpg": "http://schemas.microsoft.com/office/word/2010/wordprocessingGroup",
        "wpi": "http://schemas.microsoft.com/office/word/2010/wordprocessingInk",
        "wne": "http://schemas.microsoft.com/office/word/2006/wordml",
        "wps": "http://schemas.microsoft.com/office/word/2010/wordprocessingShape",
        "a": A_NS,
        "a14": A14_NS,
        "pic": PIC_NS,
    }
    for k, v in prefixes.items():
        ET.register_namespace(k, v)

    with zipfile.ZipFile(base_dir / TEMPLATE_DOCX, "r") as zin:
        entries = {name: zin.read(name) for name in zin.namelist()}

    doc_tree = ET.fromstring(entries["word/document.xml"])
    doc_tree.set(f"{{{prefixes['mc']}}}Ignorable", "w14 wp14")

    body = doc_tree.find(w_tag("body"))
    orig_children = list(body)
    sect_pr = copy.deepcopy(orig_children[-1])

    def ensure_page_break(el: ET.Element) -> None:
        ppr = el.find(w_tag("pPr"))
        if ppr is None:
            ppr = ET.Element(w_tag("pPr"))
            el.insert(0, ppr)
        if ppr.find(w_tag("pageBreakBefore")) is None:
            ppr.insert(0, ET.Element(w_tag("pageBreakBefore")))

    # 1. Title Page (Template elements 31..53)
    title_block = [copy.deepcopy(orig_children[i]) for i in range(31, 54)]
    t_pos = {orig_idx: new_idx for new_idx, orig_idx in enumerate(range(31, 54))}
    replace_paragraph_text_preserving_ppr(title_block[t_pos[36]], [(PROJECT_TITLE, 22, True)])
    replace_paragraph_text_preserving_ppr(
        title_block[t_pos[41]],
        [
            (f"{STUDENTS[0][0]}  (Seat No.: {STUDENTS[0][1]})", 12, True),
            (f"{STUDENTS[1][0]}  (Seat No.: {STUDENTS[1][1]})", 12, True),
            (f"{STUDENTS[2][0]}  (Seat No.: {STUDENTS[2][1]})", 12, True),
        ],
    )
    replace_paragraph_text_preserving_ppr(title_block[t_pos[45]], [(f"ACADEMIC YEAR: {ACADEMIC_YEAR}", 12, True)])
    attach_bookmark_after_ppr(title_block[0], 1, "_Ch1")

    # 2. Three Separate Project Certificate Pages (Template elements 62..85 cloned 3 times)
    cert_blocks: List[ET.Element] = []
    for c_idx, (stud_name, seat_no) in enumerate(STUDENTS, start=1):
        c_els = [copy.deepcopy(orig_children[i]) for i in range(62, 86)]
        c_pos = {orig_idx: new_idx for new_idx, orig_idx in enumerate(range(62, 86))}
        ensure_page_break(c_els[0])
        replace_paragraph_text_preserving_ppr(c_els[c_pos[62]], [("Deccan Education Society’s", 12, True)])
        replace_paragraph_text_preserving_ppr(
            c_els[c_pos[71]],
            [("This is to certify that the Project done at DES's Navinchandra Mehta Institute of Technology and Development, Mumbai by", 12, False)],
        )
        replace_paragraph_text_preserving_ppr(c_els[c_pos[72]], [(f"Mr./Ms. {stud_name}", 12, True)])
        replace_paragraph_text_preserving_ppr(
            c_els[c_pos[73]],
            [(f"(Seat No.: {seat_no}) in partial fulfillment for MCA Degree Examination has been", 12, False)],
        )
        replace_paragraph_text_preserving_ppr(
            c_els[c_pos[78]],
            [(f"Internal Guide ({GUIDE_NAME})                                             Director", 14, False)],
        )
        make_unique_certificate_ids(c_els, c_idx)
        bm_name = "_Ch2" if c_idx == 1 else f"_Cert{c_idx}"
        attach_bookmark_after_ppr(c_els[c_pos[69]], 20 + c_idx, bm_name)
        cert_blocks.extend(c_els)

    # 3. INDEX Heading + Table (Template elements 88..89)
    index_block = [copy.deepcopy(orig_children[88]), copy.deepcopy(orig_children[89])]
    ensure_page_break(index_block[0])
    index_tbl = index_block[1]

    # Register all 11 PNG Figures (5 Colab ML/Barrier + 6 Empirical & Architecture Diagrams)
    fig_specs = [
        ("model/figures/fig1_geo_risk_distribution.png", "fig1_geo_risk_distribution.png"),
        ("model/figures/fig2_barriers_comparison.png", "fig2_barriers_comparison.png"),
        ("model/figures/fig3_model_roc_comparison.png", "fig3_model_roc_comparison.png"),
        ("model/figures/fig4_confusion_matrix.png", "fig4_confusion_matrix.png"),
        ("model/figures/fig5_shap_summary.png", "fig5_shap_summary.png"),
        ("docs/report_figures/fig6_system_architecture.png", "fig6_system_architecture.png"),
        ("docs/report_figures/fig7_phq4_distribution.png", "fig7_phq4_distribution.png"),
        ("docs/report_figures/fig8_demographics_coping.png", "fig8_demographics_coping.png"),
        ("docs/report_figures/fig9_lifestyle_coping.png", "fig9_lifestyle_coping.png"),
        ("docs/report_figures/fig10_counselor_features.png", "fig10_counselor_features.png"),
        ("docs/report_figures/fig11_correlation_heatmap.png", "fig11_correlation_heatmap.png"),
    ]
    rels_tree = ET.fromstring(entries["word/_rels/document.xml.rels"])
    existing_rids = {el.attrib["Id"] for el in rels_tree}
    next_rid_num = max(int(r.replace("rId", "")) for r in existing_rids if r.startswith("rId")) + 1

    fig_rids: List[Tuple[str, bytes, str, str]] = []
    for idx, (rel_path, media_name) in enumerate(fig_specs):
        rid = f"rId{next_rid_num + idx}"
        img_bytes = (base_dir / rel_path).read_bytes()
        entries[f"word/media/{media_name}"] = img_bytes
        rel_el = ET.SubElement(rels_tree, f"{{{REL_NS}}}Relationship")
        rel_el.set("Id", rid)
        rel_el.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image")
        rel_el.set("Target", f"media/{media_name}")
        fig_rids.append((rid, img_bytes, media_name, rel_path))

    footer_rid = f"rId{next_rid_num + len(fig_specs)}"
    entries["word/footer1.xml"] = build_footer_xml()
    f_rel = ET.SubElement(rels_tree, f"{{{REL_NS}}}Relationship")
    f_rel.set("Id", footer_rid)
    f_rel.set("Type", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/footer")
    f_rel.set("Target", "footer1.xml")

    ct_tree = ET.fromstring(entries["[Content_Types].xml"])
    if not any(el.attrib.get("PartName") == "/word/footer1.xml" for el in ct_tree):
        ov = ET.SubElement(ct_tree, f"{{{CT_NS}}}Override")
        ov.set("PartName", "/word/footer1.xml")
        ov.set("ContentType", "application/vnd.openxmlformats-officedocument.wordprocessingml.footer+xml")

    ET.register_namespace("", REL_NS)
    entries["word/_rels/document.xml.rels"] = ET.tostring(rels_tree, encoding="utf-8", xml_declaration=True)
    ET.register_namespace("", CT_NS)
    entries["[Content_Types].xml"] = ET.tostring(ct_tree, encoding="utf-8", xml_declaration=True)

    for old_fr in sect_pr.findall(w_tag("footerReference")):
        sect_pr.remove(old_fr)
    fr = ET.Element(w_tag("footerReference"))
    fr.set(w_tag("type"), "default")
    fr.set(f"{{{R_NS}}}id", footer_rid)
    sect_pr.insert(0, fr)
    if sect_pr.find(w_tag("titlePg")) is None:
        sect_pr.append(ET.Element(w_tag("titlePg")))

    # Build Chapters 3..12 first so figure & table registries populate accurately
    ctx = ReportContext(
        make_para=make_para,
        make_bullet=make_bullet,
        make_chapter_heading=make_chapter_heading,
        make_section=make_section,
        make_subsection=make_subsection,
        make_table=make_table,
        make_callout_box=make_callout_box,
        make_figure_block=make_figure_block,
        fig_rids=fig_rids,
        page_map=page_map,
    )
    build_all_chapters(ctx, base_dir=base_dir, csv_rel_path=CSV_FILE, metrics=metrics, csv_stats=csv_stats)

    # Populate INDEX Chapter rows (1..12) with exact / fallback page numbers
    clean_index_titles = [
        ("1", "Report Title Page", "_Ch1", page_map.get("_Ch1", "1")),
        ("2", "Project Certificates (3 Individual Pages: Shreyash, Harsh, Namira)", "_Ch2", page_map.get("_Ch2", "2")),
        ("3", "Abstract / Synopsis", "_Ch3", page_map.get("_Ch3", "7")),
        ("4", "Introduction", "_Ch4", page_map.get("_Ch4", "9")),
        ("5", "Literature Review", "_Ch5", page_map.get("_Ch5", "14")),
        ("6", "Research Methodology & System Design", "_Ch6", page_map.get("_Ch6", "19")),
        ("7", "Prototype / Model / Data Analysis", "_Ch7", page_map.get("_Ch7", "28")),
        ("8", "Testing", "_Ch8", page_map.get("_Ch8", "42")),
        ("9", "Conclusion", "_Ch9", page_map.get("_Ch9", "46")),
        ("10", "Implications & Future Scope", "_Ch10", page_map.get("_Ch10", "48")),
        ("11", "Bibliography", "_Ch11", page_map.get("_Ch11", "50")),
        ("12", "Appendix", "_Ch12", page_map.get("_Ch12", "53")),
    ]
    tbl_rows = index_tbl.findall(w_tag("tr"))
    for row_idx, (_, title_txt, bm_name, est_pg) in enumerate(clean_index_titles, start=1):
        if row_idx < len(tbl_rows):
            tr = tbl_rows[row_idx]
            tr_pr = tr.find(w_tag("trPr"))
            if tr_pr is not None:
                for th in tr_pr.findall(w_tag("trHeight")):
                    tr_pr.remove(th)
            cells = tr.findall(w_tag("tc"))
            if len(cells) >= 3:
                for tc in cells:
                    tc_pr = tc.find(w_tag("tcPr"))
                    if tc_pr is not None:
                        for mar in tc_pr.findall(w_tag("tcMar")):
                            tc_pr.remove(mar)
                        mar = ET.SubElement(tc_pr, w_tag("tcMar"))
                        for side, val in (("top", "80"), ("bottom", "80"), ("left", "100"), ("right", "100")):
                            m = ET.SubElement(mar, w_tag(side))
                            m.set(w_tag("w"), val)
                            m.set(w_tag("type"), "dxa")
                for p in cells[1].findall(w_tag("p")):
                    cells[1].remove(p)
                cells[1].append(make_para(title_txt, size_pt=12, bold=False, align="left", line_spacing=276, space_after=0))
                add_pageref_to_cell(cells[2], bm_name, est_pg)

    # Build LIST OF FIGURES and LIST OF TABLES right after INDEX
    lof_lot_blocks: List[ET.Element] = [
        make_para("LIST OF FIGURES", size_pt=18, bold=True, align="center", space_before=120, space_after=180, page_break_before=True, keep_next=True),
    ]
    lof_tbl = make_table(
        ["Figure No.", "Figure Title / Caption", "Page No."],
        [[f"Figure {num}", cap, ""] for num, cap, _, _ in ctx.figure_registry],
        [1400, 6400, 1200],
        font_pt=10,
    )
    for r_i, (_, _, bm, pg) in enumerate(ctx.figure_registry, start=1):
        add_pageref_to_cell(lof_tbl.findall(w_tag("tr"))[r_i].findall(w_tag("tc"))[2], bm, pg)
    lof_lot_blocks.append(lof_tbl)

    lof_lot_blocks.append(
        make_para("LIST OF TABLES", size_pt=18, bold=True, align="center", space_before=240, space_after=180, page_break_before=True, keep_next=True),
    )
    lot_tbl = make_table(
        ["Table No.", "Table Title / Description", "Page No."],
        [[f"Table {num}", cap, ""] for num, cap, _, _ in ctx.table_registry],
        [1400, 6400, 1200],
        font_pt=10,
    )
    for r_i, (_, _, bm, pg) in enumerate(ctx.table_registry, start=1):
        add_pageref_to_cell(lot_tbl.findall(w_tag("tr"))[r_i].findall(w_tag("tc"))[2], bm, pg)
    lof_lot_blocks.append(lot_tbl)

    for child in list(body):
        body.remove(child)
    for el in title_block + cert_blocks + index_block + lof_lot_blocks + ctx.elements:
        body.append(el)
    body.append(sect_pr)

    doc_xml = ET.tostring(doc_tree, encoding="utf-8", xml_declaration=True)
    if b"\xe2\x80\x94" in doc_xml:
        raise ValueError("Forbidden unicode em-dash detected in generated report XML.")
    entries["word/document.xml"] = doc_xml

    out_path = base_dir / OUTPUT_DOCX
    with zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in entries.items():
            zout.writestr(name, data)
    print(f"Generated {out_path} ({out_path.stat().st_size} bytes)")


if __name__ == "__main__":
    main(Path(__file__).resolve().parents[1])
