"""Generate a 10-slide Swiss/Editorial White-Theme MCA Defense Presentation (.pptx).

Design system:
- Strict 10-slide narrative arc: Problem -> Evidence -> Gaps -> Findings ->
  Solution -> Architecture -> Implementation -> Results -> Conclusion
- Strict White Theme: Pure white (#FFFFFF) / warm off-white (#F8FAFC),
  Charcoal (#111827), Deep Navy (#1E3A5F), Muted Teal (#0F766E), Slate (#475569)
- Clean sans-serif typography (Arial), hairline dividers, native OOXML tables,
  editable Slide 7 architecture workflow shapes & arrows, real Wikimedia Commons
  photographs, real live Streamlit Chrome screenshots, and verified metrics from
  `model/artifacts/metrics_summary.json` and `data/*.csv`.
- Progressive click-or-smooth OOXML fade animations (`p:timing`) and gentle fade
  transitions (`p:transition`), plus full speaker notes (`ppt/notesSlides/`).
"""

from __future__ import annotations

import json
from pathlib import Path
import struct
from typing import Any, Dict, List, Optional, Tuple
import zipfile


P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/2006/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

SLIDE_W = 12192000  # 13.333 in (16:9 widescreen)
SLIDE_H = 6858000   # 7.500 in

# Cohesive White Editorial Theme
BG_WHITE = "FFFFFF"
BG_SOFT = "F8FAFC"
BG_PANEL = "F1F5F9"
BG_TEAL_SOFT = "F0FDFA"
BG_RED_SOFT = "FEF2F2"
BG_AMBER_SOFT = "FFFBEB"

CHARCOAL = "111827"
TXT_BODY = "374151"
TXT_MUTED = "64748B"
NAVY = "1E3A5F"
MUTED_BLUE = "2563EB"
TEAL = "0F766E"
CRIMSON = "B91C1C"
AMBER = "B45309"
HAIRLINE = "CBD5E1"
WHITE = "FFFFFF"

FONT = "Arial"


def emu(inches: float) -> int:
    return int(round(inches * 914400))


def xml_esc(text: str) -> str:
    return (
        str(text)
        .replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
        .replace('"', "&quot;")
        .replace("'", "&apos;")
    )


def get_image_size(path: Path) -> Tuple[int, int]:
    """Read pixel dimensions of PNG or JPEG without external dependencies."""
    data = path.read_bytes()
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        w, h = struct.unpack(">II", data[16:24])
        return int(w), int(h)
    if data.startswith(b"\xff\xd8"):
        i = 2
        while i < len(data) - 9:
            if data[i] != 0xFF:
                i += 1
                continue
            marker = data[i + 1]
            if marker in (0xC0, 0xC1, 0xC2, 0xC3):
                h, w = struct.unpack(">HH", data[i + 5 : i + 9])
                return int(w), int(h)
            if marker in (0xD9, 0xDA):
                break
            seg_len = struct.unpack(">H", data[i + 2 : i + 4])[0]
            i += 2 + seg_len
    return 1600, 900


def fit_box(img_w: int, img_h: int, box_x: int, box_y: int, box_w: int, box_h: int) -> Tuple[int, int, int, int]:
    """Scale image proportionally centered inside bounding box."""
    scale = min(box_w / img_w, box_h / img_h)
    nw = int(img_w * scale)
    nh = int(img_h * scale)
    nx = box_x + (box_w - nw) // 2
    ny = box_y + (box_h - nh) // 2
    return nx, ny, nw, nh


class SlideBuilder:
    """Builds editable OOXML slide shapes, native tables, lines, progressive animations & notes."""

    def __init__(self, slide_num: int, bg_hex: str = BG_WHITE, transition: str = "fade") -> None:
        self.slide_num = slide_num
        self.bg_hex = bg_hex
        self.transition = transition
        self.next_spid = 100
        self.next_rid = 2
        self.shapes: List[str] = []
        self.rels: List[Tuple[str, str, str]] = [
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout", "../slideLayouts/slideLayout1.xml")
        ]
        # Map step_idx -> list of spids (step 0 = on entry afterEffect, step >= 1 = clickEffect)
        self.anim_groups: Dict[int, List[int]] = {}
        self.notes_text: str = ""

    def alloc_spid(self) -> int:
        val = self.next_spid
        self.next_spid += 1
        return val

    def add_rel(self, rel_type: str, target: str) -> str:
        rid = f"rId{self.next_rid}"
        self.next_rid += 1
        self.rels.append((rid, rel_type, target))
        return rid

    def add_slide_jump_rel(self, target_slide_num: int) -> str:
        return self.add_rel(
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide",
            f"slide{target_slide_num}.xml",
        )

    def _register_anim(self, spid: int, anim_step: Optional[int]) -> None:
        if anim_step is not None:
            self.anim_groups.setdefault(anim_step, []).append(spid)

    def add_image(
        self,
        media_target: str,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        anim_step: Optional[int] = None,
        border_col: Optional[str] = None,
        border_pt: float = 0.75,
    ) -> int:
        spid = self.alloc_spid()
        rid = self.add_rel(
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
            f"../media/{media_target}",
        )
        ln_xml = (
            f'<a:ln w="{int(border_pt * 12700)}"><a:solidFill><a:srgbClr val="{border_col}"/></a:solidFill></a:ln>'
            if border_col else "<a:ln><a:noFill/></a:ln>"
        )
        self.shapes.append(
            f'<p:pic>'
            f'<p:nvPicPr><p:cNvPr id="{spid}" name="Pic{spid}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>{ln_xml}</p:spPr>'
            f'</p:pic>'
        )
        self._register_anim(spid, anim_step)
        return spid

    def add_rect(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        fill: Optional[str] = None,
        line: Optional[str] = None,
        line_pt: float = 0.75,
        radius: int = 0,
        text_runs: Optional[List[Dict[str, Any]]] = None,
        valign: str = "t",
        pad_lr: int = 90000,
        pad_tb: int = 50000,
        jump_slide: Optional[int] = None,
        anim_step: Optional[int] = None,
    ) -> int:
        spid = self.alloc_spid()
        hlink_xml = ""
        if jump_slide is not None:
            j_rid = self.add_slide_jump_rel(jump_slide)
            hlink_xml = f'<a:hlinkClick r:id="{j_rid}" action="ppaction://hlinksldjump"/>'

        fill_xml = "<a:noFill/>" if fill is None else f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>'
        ln_xml = (
            f'<a:ln w="{int(line_pt * 12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>'
            if line else "<a:ln><a:noFill/></a:ln>"
        )
        geom = (
            f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {radius}"/></a:avLst></a:prstGeom>'
            if radius > 0 else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'
        )

        paras_xml = ""
        if text_runs:
            paras = []
            for p_cfg in text_runs:
                align = p_cfg.get("align", "l")
                spc_after = int(p_cfg.get("after", 3) * 100)
                spc_before = int(p_cfg.get("before", 0) * 100)
                line_spc = p_cfg.get("line_spc", 118)
                runs = p_cfg.get("runs", [(p_cfg.get("text", ""), p_cfg.get("size", 12), p_cfg.get("bold", False), p_cfg.get("color", CHARCOAL))])
                r_xmls = []
                for item in runs:
                    txt, sz, bold, col = item[0], item[1], item[2], item[3]
                    italic = item[4] if len(item) > 4 else False
                    b_attr = ' b="1"' if bold else ""
                    i_attr = ' i="1"' if italic else ""
                    r_xmls.append(
                        f'<a:r><a:rPr lang="en-US" sz="{int(sz * 100)}"{b_attr}{i_attr} dirty="0">'
                        f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
                        f'<a:latin typeface="{FONT}"/><a:cs typeface="{FONT}"/>'
                        f'</a:rPr><a:t>{xml_esc(txt)}</a:t></a:r>'
                    )
                paras.append(
                    f'<a:p><a:pPr algn="{align}" spcBef="{spc_before}" spcAft="{spc_after}">'
                    f'<a:lnSpc><a:spcPct val="{int(line_spc * 1000)}"/></a:lnSpc></a:pPr>'
                    + "".join(r_xmls)
                    + "</a:p>"
                )
            paras_xml = "".join(paras)
        else:
            paras_xml = '<a:p><a:endParaRPr lang="en-US"/></a:p>'

        self.shapes.append(
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{spid}" name="Shape{spid}">{hlink_xml}</p:cNvPr><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            f'{geom}{fill_xml}{ln_xml}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{pad_lr}" tIns="{pad_tb}" rIns="{pad_lr}" bIns="{pad_tb}" anchor="{valign}"/>'
            f'<a:lstStyle/>{paras_xml}</p:txBody>'
            f'</p:sp>'
        )
        self._register_anim(spid, anim_step)
        return spid

    def add_line(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        color: str = HAIRLINE,
        width_pt: float = 0.75,
        tail_arrow: bool = False,
        anim_step: Optional[int] = None,
    ) -> int:
        spid = self.alloc_spid()
        ln_w = int(width_pt * 12700)
        arrow_xml = '<a:tailEnd type="triangle" w="med" len="med"/>' if tail_arrow else ""
        self.shapes.append(
            f'<p:cxnSp>'
            f'<p:nvCxnSpPr><p:cNvPr id="{spid}" name="Conn{spid}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            f'<a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{ln_w}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>{arrow_xml}</a:ln>'
            f'</p:spPr><p:style><a:lnRef idx="1"><a:schemeClr val="accent1"/></a:lnRef><a:fillRef idx="0"><a:schemeClr val="accent1"/></a:fillRef><a:effectRef idx="0"><a:schemeClr val="accent1"/></a:effectRef><a:fontRef idx="minor"><a:schemeClr val="tx1"/></a:fontRef></p:style>'
            f'</p:cxnSp>'
        )
        self._register_anim(spid, anim_step)
        return spid

    def add_table(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        col_widths: List[int],
        headers: List[str],
        rows: List[List[str]],
        *,
        header_fill: str = NAVY,
        row_font_pt: float = 10.5,
        hdr_font_pt: float = 10.5,
        anim_step: Optional[int] = None,
    ) -> int:
        """Create a crisp native editable OOXML PowerPoint table."""
        spid = self.alloc_spid()
        grid_cols = "".join(f'<a:gridCol w="{cw}"/>' for cw in col_widths)
        row_h = int(h / (len(rows) + 1))

        def cell_xml(txt: str, fill_hex: str, bold: bool, col_hex: str, sz: float) -> str:
            b_attr = ' b="1"' if bold else ""
            bdr_col = HAIRLINE
            bdrs = "".join(
                f'<a:{side} w="6350" cmpd="sng"><a:solidFill><a:srgbClr val="{bdr_col}"/></a:solidFill></a:{side}>'
                for side in ("lnL", "lnR", "lnT", "lnB")
            )
            return (
                f'<a:tc><a:txBody><a:bodyPr/><a:lstStyle/>'
                f'<a:p><a:pPr algn="l"><a:lnSpc><a:spcPct val="112000"/></a:lnSpc></a:pPr>'
                f'<a:r><a:rPr lang="en-US" sz="{int(sz * 100)}"{b_attr} dirty="0">'
                f'<a:solidFill><a:srgbClr val="{col_hex}"/></a:solidFill>'
                f'<a:latin typeface="{FONT}"/><a:cs typeface="{FONT}"/></a:rPr>'
                f'<a:t>{xml_esc(txt)}</a:t></a:r></a:p></a:txBody>'
                f'<a:tcPr anchor="ctr" marL="85000" marR="85000" marT="45000" marB="45000">'
                f'{bdrs}<a:solidFill><a:srgbClr val="{fill_hex}"/></a:solidFill></a:tcPr></a:tc>'
            )

        trs = [f'<a:tr h="{row_h}">' + "".join(cell_xml(hd, header_fill, True, WHITE, hdr_font_pt) for hd in headers) + '</a:tr>']
        for r_idx, row in enumerate(rows):
            bg = BG_WHITE if r_idx % 2 == 0 else BG_SOFT
            trs.append(
                f'<a:tr h="{row_h}">'
                + "".join(
                    cell_xml(val, bg, c_i == 0, NAVY if c_i == 0 else CHARCOAL, row_font_pt)
                    for c_i, val in enumerate(row)
                )
                + "</a:tr>"
            )

        self.shapes.append(
            f'<p:graphicFrame>'
            f'<p:nvGraphicFramePr><p:cNvPr id="{spid}" name="Table{spid}"/><p:cNvGraphicFramePr><a:graphicFrameLocks noGrp="1"/></p:cNvGraphicFramePr><p:nvPr/></p:nvGraphicFramePr>'
            f'<p:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></p:xfrm>'
            f'<a:graphic><a:graphicData uri="http://schemas.openxmlformats.org/drawingml/2006/table">'
            f'<a:tbl><a:tblPr firstRow="1" bandRow="1"/><a:tblGrid>{grid_cols}</a:tblGrid>{"".join(trs)}</a:tbl>'
            f'</a:graphicData></a:graphic></p:graphicFrame>'
        )
        self._register_anim(spid, anim_step)
        return spid

    def add_header_chrome(self, section_idx: int, section_kicker: str, insight_title: str, source_footer: str = "") -> None:
        """Minimalist Swiss header tracker, editorial insight headline, and bottom citation line."""
        nav_labels = [
            ("01 Cover", 1),
            ("02 Problem", 2),
            ("03 Evidence", 3),
            ("04 Gaps", 4),
            ("05 Findings", 5),
            ("06 Solution", 6),
            ("07 Architecture", 7),
            ("08 Prototype", 8),
            ("09 Results", 9),
            ("10 Conclusion", 10),
        ]
        # Ultra-clean top navigation breadcrumbs
        x_cur = emu(0.55)
        step_w = emu(1.13)
        for idx, (lbl, target_s) in enumerate(nav_labels):
            is_act = (idx + 1) == section_idx
            self.add_rect(
                x_cur, emu(0.14), step_w, emu(0.24),
                fill=None, pad_lr=0, pad_tb=0, valign="ctr", jump_slide=target_s,
                text_runs=[{"text": lbl, "size": 8.2, "bold": is_act, "color": NAVY if is_act else TXT_MUTED, "align": "l", "after": 0}],
            )
            if is_act:
                self.add_line(x_cur, emu(0.40), emu(0.85), 0, color=NAVY, width_pt=2.0)
            x_cur += step_w

        # Slide index right
        self.add_rect(
            emu(11.9), emu(0.14), emu(0.88), emu(0.24),
            fill=None, pad_lr=0, pad_tb=0, valign="ctr",
            text_runs=[{"text": f"{self.slide_num} / 10", "size": 8.5, "bold": True, "color": TXT_MUTED, "align": "r", "after": 0}],
        )
        self.add_line(emu(0.55), emu(0.44), SLIDE_W - emu(1.1), 0, color=HAIRLINE, width_pt=0.6)

        # Kicker + Conclusion-Oriented Headline
        self.add_rect(
            emu(0.55), emu(0.52), emu(6.0), emu(0.22),
            fill=None, pad_lr=0, pad_tb=0,
            text_runs=[{"text": section_kicker.upper(), "size": 9.0, "bold": True, "color": TEAL, "after": 0}],
        )
        self.add_rect(
            emu(0.55), emu(0.73), emu(12.23), emu(0.62),
            fill=None, pad_lr=0, pad_tb=0,
            text_runs=[{"text": insight_title, "size": 20.5, "bold": True, "color": CHARCOAL, "line_spc": 110, "after": 0}],
        )

        if source_footer:
            self.add_line(emu(0.55), emu(7.10), SLIDE_W - emu(1.1), 0, color=HAIRLINE, width_pt=0.5)
            self.add_rect(
                emu(0.55), emu(7.14), emu(12.23), emu(0.28),
                fill=None, pad_lr=0, pad_tb=0, valign="ctr",
                text_runs=[{"text": source_footer, "size": 8.0, "bold": False, "color": TXT_MUTED, "after": 0}],
            )

    def build_transition_xml(self) -> str:
        if self.transition == "fade":
            return '<p:transition spd="med" advClick="1"><p:fade thruBlk="0"/></p:transition>'
        return '<p:transition spd="med" advClick="1"><p:fade thruBlk="0"/></p:transition>'

    def build_clean_timing_xml(self) -> str:
        """Build progressive OOXML Fade reveals: group 0 auto on entry, groups >= 1 on click."""
        if not self.anim_groups:
            return ""
        ctn_id = 20
        click_pars = []
        for g_idx in sorted(self.anim_groups.keys()):
            spids = self.anim_groups[g_idx]
            sub_pars = []
            for s_i, spid in enumerate(spids):
                c1, c2, c3 = ctn_id, ctn_id + 1, ctn_id + 2
                ctn_id += 3
                node_type = "afterEffect" if (g_idx == 0 and s_i == 0) else ("clickEffect" if s_i == 0 else "withEffect")
                delay_ms = s_i * 90 if g_idx == 0 else 0
                sub_pars.append(
                    f'<p:par><p:cTn id="{c1}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node_type}">'
                    f'<p:stCondLst><p:cond delay="{delay_ms}"/></p:stCondLst>'
                    f'<p:childTnLst>'
                    f'<p:set><p:cBhvr><p:cTn id="{c2}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                    f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                    f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                    f'<p:to><p:strVal val="visible"/></p:to></p:set>'
                    f'<p:animEffect transition="in" filter="fade">'
                    f'<p:cBhvr><p:cTn id="{c3}" dur="350"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                    f'</p:animEffect>'
                    f'</p:childTnLst>'
                    f'</p:cTn></p:par>'
                )
            p_outer, p_inner = ctn_id, ctn_id + 1
            ctn_id += 2
            cond_delay = "0" if g_idx == 0 else "indefinite"
            click_pars.append(
                f'<p:par><p:cTn id="{p_outer}" fill="hold"><p:stCondLst><p:cond delay="{cond_delay}"/></p:stCondLst>'
                f'<p:childTnLst><p:par><p:cTn id="{p_inner}" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
                f'<p:childTnLst>{"".join(sub_pars)}</p:childTnLst></p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
            )

        return (
            '<p:timing><p:tnLst><p:par>'
            '<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
            '<p:childTnLst><p:seq concurrent="1" nextAc="seek">'
            f'<p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>{"".join(click_pars)}</p:childTnLst></p:cTn>'
            '<p:prevCondLst><p:cond evt="onPrev" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:prevCondLst>'
            '<p:nextCondLst><p:cond evt="onNext" delay="0"><p:tgtEl><p:sldTgt/></p:tgtEl></p:cond></p:nextCondLst>'
            '</p:seq></p:childTnLst></p:cTn></p:par></p:tnLst></p:timing>'
        )

    def render_slide_xml(self) -> bytes:
        xml_str = (
            '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<p:sld xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
            '<p:cSld>'
            f'<p:bg><p:bgPr><a:solidFill><a:srgbClr val="{self.bg_hex}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
            '<p:spTree>'
            '<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            + "".join(self.shapes)
            + '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
            + self.build_transition_xml()
            + self.build_clean_timing_xml()
            + '</p:sld>'
        )
        return xml_str.encode("utf-8")

    def render_rels_xml(self) -> bytes:
        rels = list(self.rels)
        if self.notes_text:
            rels.append(
                ("rId99", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesSlide", f"../notesSlides/notesSlide{self.slide_num}.xml")
            )
        items = "".join(f'<Relationship Id="{rid}" Type="{rt}" Target="{tgt}"/>' for rid, rt, tgt in rels)
        return f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">{items}</Relationships>'.encode("utf-8")

    def render_notes_xml(self) -> bytes:
        txt = xml_esc(self.notes_text)
        return (
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
            f'<p:notes xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
            f'<p:cSld><p:spTree>'
            f'<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
            f'<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
            f'<p:sp><p:nvSpPr><p:cNvPr id="2" name="Notes"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr>'
            f'<p:spPr/><p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:r><a:rPr lang="en-US" sz="1200"/><a:t>{txt}</a:t></a:r></a:p></p:txBody></p:sp>'
            f'</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>'
        ).encode("utf-8")


def static_package_parts(num_slides: int, media_files: Dict[str, bytes]) -> Dict[str, bytes]:
    """Build OOXML scaffolding matching White Editorial Theme."""
    parts: Dict[str, bytes] = {}
    overrides = [
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>',
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>',
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>',
        '<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesMaster+xml"/>',
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>',
        '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>',
        '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>',
        '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>',
    ]
    for i in range(1, num_slides + 1):
        overrides.append(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>')
        overrides.append(f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.notesSlide+xml"/>')

    parts["[Content_Types].xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Types xmlns="{CT_NS}">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        '<Default Extension="jpg" ContentType="image/jpeg"/>'
        + "".join(overrides)
        + '</Types>'
    ).encode("utf-8")

    parts["_rels/.rels"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<Relationships xmlns="{REL_NS}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="ppt/presentation.xml"/>'
        '</Relationships>'
    ).encode("utf-8")

    sld_ids = "".join(f'<p:sldId id="{255 + i}" r:id="rId{10 + i}"/>' for i in range(1, num_slides + 1))
    parts["ppt/presentation.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<p:presentation xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        '<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst>'
        f'<p:sldIdLst>{sld_ids}</p:sldIdLst>'
        f'<p:sldSz cx="{SLIDE_W}" cy="{SLIDE_H}"/>'
        '<p:notesSz cx="6858000" cy="9144000"/>'
        '</p:presentation>'
    ).encode("utf-8")

    pres_rels = [
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="slideMasters/slideMaster1.xml"/>',
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="notesMasters/notesMaster1.xml"/>',
        '<Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/presProps" Target="presProps.xml"/>',
        '<Relationship Id="rId4" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/viewProps" Target="viewProps.xml"/>',
        '<Relationship Id="rId5" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/tableStyles" Target="tableStyles.xml"/>',
        '<Relationship Id="rId6" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="theme/theme1.xml"/>',
    ]
    for i in range(1, num_slides + 1):
        pres_rels.append(f'<Relationship Id="rId{10 + i}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="slides/slide{i}.xml"/>')
    parts["ppt/_rels/presentation.xml.rels"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">{"".join(pres_rels)}</Relationships>'
    ).encode("utf-8")

    parts["ppt/presProps.xml"] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:presPr xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}"/>'.encode("utf-8")
    parts["ppt/viewProps.xml"] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><p:viewPr xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}"/>'.encode("utf-8")
    parts["ppt/tableStyles.xml"] = f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><a:tblStyleLst xmlns:a="{A_NS}" def="{{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}}"/>'.encode("utf-8")

    parts["ppt/slideMasters/slideMaster1.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<p:sldMaster xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
        '<p:cSld><p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
        '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld>'
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>'
    ).encode("utf-8")
    parts["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        '</Relationships>'
    ).encode("utf-8")
    parts["ppt/slideLayouts/slideLayout1.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<p:sldLayout xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}" type="blank" preserve="1">'
        '<p:cSld name="Blank"><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>'
    ).encode("utf-8")
    parts["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideMaster" Target="../slideMasters/slideMaster1.xml"/>'
        '</Relationships>'
    ).encode("utf-8")
    parts["ppt/notesMasters/notesMaster1.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<p:notesMaster xmlns:a="{A_NS}" xmlns:r="{R_NS}" xmlns:p="{P_NS}">'
        '<p:cSld><p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
        '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>'
        '</p:spTree></p:cSld><p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/></p:notesMaster>'
    ).encode("utf-8")
    parts["ppt/notesMasters/_rels/notesMaster1.xml.rels"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        '</Relationships>'
    ).encode("utf-8")

    parts["ppt/theme/theme1.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<a:theme xmlns:a="{A_NS}" name="WhiteEditorial">'
        '<a:themeElements><a:clrScheme name="WhiteEditorial">'
        '<a:dk1><a:srgbClr val="111827"/></a:dk1><a:lt1><a:srgbClr val="FFFFFF"/></a:lt1>'
        '<a:dk2><a:srgbClr val="1E3A5F"/></a:dk2><a:lt2><a:srgbClr val="F8FAFC"/></a:lt2>'
        '<a:accent1><a:srgbClr val="1E3A5F"/></a:accent1><a:accent2><a:srgbClr val="0F766E"/></a:accent2>'
        '<a:accent3><a:srgbClr val="B45309"/></a:accent3><a:accent4><a:srgbClr val="B91C1C"/></a:accent4>'
        '<a:accent5><a:srgbClr val="2563EB"/></a:accent5><a:accent6><a:srgbClr val="475569"/></a:accent6>'
        '<a:hlink><a:srgbClr val="2563EB"/></a:hlink><a:folHlink><a:srgbClr val="64748B"/></a:folHlink>'
        '</a:clrScheme>'
        f'<a:fontScheme name="Arial"><a:majorFont><a:latin typeface="{FONT}"/></a:majorFont><a:minorFont><a:latin typeface="{FONT}"/></a:minorFont></a:fontScheme>'
        '<a:fmtScheme name="Std"><a:fillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:fillStyleLst>'
        '<a:lnStyleLst><a:ln w="9525"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln></a:lnStyleLst>'
        '<a:effectStyleLst><a:effectStyle><a:effectLst/></a:effectStyle></a:effectStyleLst>'
        '<a:bgFillStyleLst><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:bgFillStyleLst>'
        '</a:fmtScheme></a:themeElements></a:theme>'
    ).encode("utf-8")

    for fname, blob in media_files.items():
        parts[f"ppt/media/{fname}"] = blob
    return parts


def build_deck(root_dir: Path) -> None:
    metrics = json.loads((root_dir / "model" / "artifacts" / "metrics_summary.json").read_text(encoding="utf-8"))
    st = metrics["statistics"]
    cv_b = metrics["cv_benchmark"]
    te_b = metrics["test_benchmark"]
    tx = metrics["tuned_xgboost"]

    assets_dir = root_dir / "docs" / "presentation_assets"
    media_paths = {
        "real_mumbai_univ.jpg": assets_dir / "real_mumbai_univ.jpg",
        "real_campus_classroom.jpg": assets_dir / "real_campus_classroom.jpg",
        "real_student_studying.jpg": assets_dir / "real_student_studying.jpg",
        "fig_slide5_survey_findings.png": assets_dir / "fig_slide5_survey_findings.png",
        "fig_slide9_shap.png": assets_dir / "fig_slide9_shap.png",
        "ui_form_english.png": assets_dir / "ui_form_english.png",
        "ui_form_hindi.png": assets_dir / "ui_form_hindi.png",
        "ui_result_high_risk.png": assets_dir / "ui_result_high_risk.png",
    }
    media_files = {k: p.read_bytes() for k, p in media_paths.items()}
    media_dims = {k: get_image_size(p) for k, p in media_paths.items()}

    slides: List[SlideBuilder] = []

    # =========================================================================
    # SLIDE 1: INTRODUCTION (Editorial Architectural Cover + Real Campus Photo)
    # =========================================================================
    s1 = SlideBuilder(1, BG_WHITE, "fade")
    # Left Swiss vertical rule
    s1.add_rect(emu(0.65), emu(0.75), emu(0.06), emu(6.00), fill=NAVY)
    s1.add_rect(
        emu(0.95), emu(0.80), emu(7.1), emu(0.32), pad_lr=0, pad_tb=0, anim_step=0,
        text_runs=[{"text": "MCA RESEARCH PROJECT EVALUATION  |  UNIVERSITY OF MUMBAI", "size": 10.5, "bold": True, "color": TEAL, "after": 0}],
    )
    s1.add_rect(
        emu(0.95), emu(1.30), emu(7.1), emu(2.35), pad_lr=0, pad_tb=0, anim_step=0,
        text_runs=[{
            "text": "Early Mental Health Screening and Barrier Analysis for College Students in Rural and Semi-Urban Areas Using Machine Learning",
            "size": 27, "bold": True, "color": CHARCOAL, "line_spc": 115, "after": 0,
        }],
    )
    s1.add_line(emu(0.95), emu(3.88), emu(3.6), 0, color=NAVY, width_pt=2.0, anim_step=0)
    s1.add_rect(
        emu(0.95), emu(4.08), emu(7.0), emu(0.65), pad_lr=0, pad_tb=0, anim_step=0,
        text_runs=[{
            "text": "An evidence-based, Zero-PII multilingual screening and barrier-analysis framework connecting non-clinical psychosocial signals to India's 24/7 Tele-MANAS ecosystem.",
            "size": 13, "bold": False, "color": TXT_BODY, "line_spc": 125, "after": 0,
        }],
    )
    s1.add_rect(
        emu(0.95), emu(5.05), emu(7.0), emu(1.45), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=140000, anim_step=0,
        text_runs=[
            {"text": "Team Group 12: Shreyash Bhosale (2018173)  |  Harsh Kadam (2018163)  |  Namira Mulla (2018165)", "size": 11.5, "bold": True, "color": NAVY, "after": 4},
            {"text": "Internal Guide: Dr. Ruchi Gupta", "size": 11.5, "bold": True, "color": TEAL, "after": 4},
            {"text": "DES's Navinchandra Mehta Institute of Technology and Development (NMITD), Mumbai  |  AY 2026-2027", "size": 10.5, "bold": False, "color": TXT_BODY, "after": 0},
        ],
    )

    # Right full-height authentic University of Mumbai photograph
    px, py, pw, ph = fit_box(*media_dims["real_mumbai_univ.jpg"], emu(8.45), emu(0.55), emu(4.35), emu(6.15))
    s1.add_image("real_mumbai_univ.jpg", px, py, pw, ph, anim_step=0, border_col=HAIRLINE, border_pt=0.75)
    s1.add_rect(
        emu(8.45), emu(6.75), emu(4.35), emu(0.28), pad_lr=0, pad_tb=0,
        text_runs=[{"text": "Photo: University of Mumbai Fort Campus (Wikimedia Commons, CC BY 4.0)", "size": 8.0, "bold": False, "color": TXT_MUTED, "align": "r", "after": 0}],
    )
    s1.notes_text = "Slide 1: Introduce the MCA Group 12 defense at DES's NMITD, University of Mumbai, team members, guide Dr. Ruchi Gupta, and our focus on anonymous, vernacular-accessible early screening."
    slides.append(s1)

    # =========================================================================
    # SLIDE 2: REAL-WORLD PROBLEM (Documentary Photo + Hero Stat + 4 Bottlenecks)
    # =========================================================================
    s2 = SlideBuilder(2, BG_WHITE, "fade")
    s2.add_header_chrome(
        2,
        "02  Real-World Problem",
        "Silent Campus Distress Meets Scarce Support Across Non-Metro India",
        "Photo: Regional classroom at Adithanar College, Thiruchendur (Wikimedia Commons, CC0). Rural gap: Mathur et al., 2024 (PMC12022873).",
    )
    # Left Documentary Photo + Problem Statement Box
    px, py, pw, ph = fit_box(*media_dims["real_campus_classroom.jpg"], emu(0.55), emu(1.52), emu(5.25), emu(4.05))
    s2.add_image("real_campus_classroom.jpg", px, py, pw, ph, anim_step=0, border_col=HAIRLINE, border_pt=0.75)
    s2.add_rect(
        emu(0.55), emu(5.72), emu(5.25), emu(1.18), fill=BG_SOFT, line=NAVY, line_pt=1.0, valign="ctr", pad_lr=120000, anim_step=0,
        text_runs=[
            {"text": "Core Problem Statement", "size": 10.5, "bold": True, "color": NAVY, "after": 3},
            {"text": "Rural and semi-urban students lack early, anonymous, vernacular self-check tools to surface distress from everyday academic and social stressors before crisis escalation.", "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 115, "after": 0},
        ],
    )

    # Right Hero Stat + 4 Sequenced Bottlenecks (editorial list, NOT 3-card AI layout)
    s2.add_rect(
        emu(6.15), emu(1.52), emu(6.60), emu(1.05), fill=BG_RED_SOFT, line=CRIMSON, line_pt=1.0, valign="ctr", pad_lr=140000, anim_step=1,
        text_runs=[{
            "runs": [
                ("70-90%   ", 26, True, CRIMSON),
                ("of individuals in rural India experiencing mental distress receive no formal care due to specialist scarcity and stigma.", 11.5, False, CHARCOAL),
            ],
            "line_spc": 115, "after": 0,
        }],
    )

    bottlenecks = [
        ("01", "Campus Counselor Deficit", "Non-metro colleges frequently lack dedicated counseling cells or clear, confidential appointment workflows."),
        ("02", "Relational Stigma & Disclosure Fear", "Students fear peer labeling ('Lok kay mahntil') and worry faculty or parents will learn of campus visits."),
        ("03", "English-Only Tool Exclusion", "Commercial apps rely on formal clinical English and accounts, alienating Marathi, Hindi, and Hinglish youth."),
        ("04", "Reactive Post-Crisis Intervention", "Institutions intervene only after exam failure or breakdown instead of screening everyday lifestyle proxies."),
    ]
    by = emu(2.75)
    for idx, (num, hdr, desc) in enumerate(bottlenecks):
        s2.add_rect(
            emu(6.15), by, emu(0.45), emu(0.85), fill=NAVY, valign="ctr", pad_lr=0, anim_step=2,
            text_runs=[{"text": num, "size": 12.5, "bold": True, "color": WHITE, "align": "ctr", "after": 0}],
        )
        s2.add_rect(
            emu(6.72), by, emu(6.03), emu(0.85), fill=BG_WHITE, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=100000, anim_step=2,
            text_runs=[
                {"text": hdr, "size": 12.0, "bold": True, "color": CHARCOAL, "after": 2},
                {"text": desc, "size": 10.2, "bold": False, "color": TXT_BODY, "line_spc": 112, "after": 0},
            ],
        )
        by += emu(1.04)
    s2.notes_text = "Slide 2: Reveal the real classroom context and problem statement first, then click to highlight the 70-90% rural treatment gap, and click again to walk through the 4 structural bottlenecks."
    slides.append(s2)

    # =========================================================================
    # SLIDE 3: EVIDENCE & RESEARCH (News + Peer-Reviewed Studies + Govt Data)
    # =========================================================================
    s3 = SlideBuilder(3, BG_WHITE, "fade")
    s3.add_header_chrome(
        3,
        "03  Evidence & Credible Research",
        "National Surveys, Press Reports, and Tele-MANAS Scale Prove Urgent Campus Need",
        "Sources: The Hindu (16 May 2024) / Cherian et al. (2024, IJPM); Murthy (2017, NMHS); Kroenke et al. (2009); PIB MoHFW (2024-2026); Suhas et al. (2026, BJPsych).",
    )

    # Left Zone: Real News & National Campus Study
    s3.add_rect(
        emu(0.55), emu(1.52), emu(5.90), emu(5.35), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, pad_lr=160000, pad_tb=140000, anim_step=0,
        text_runs=[
            {"text": "NATIONAL EPIDEMIOLOGY & PRESS EVIDENCE", "size": 9.5, "bold": True, "color": NAVY, "after": 6},
            {"text": "The Hindu Report (May 16, 2024) on NIMHANS 9-State Study", "size": 14, "bold": True, "color": CHARCOAL, "after": 4},
            {"text": "Cherian et al. (2024/2025, Indian J. Psychol. Med.) evaluated Indian college youth across 15 cities and 9 states using PHQ-9 and GAD-7:", "size": 11, "bold": False, "color": TXT_BODY, "line_spc": 118, "after": 10},
            {"runs": [("33.6%  ", 19, True, CRIMSON), ("Moderate-to-severe depressive symptoms (PHQ-9)", 11, False, CHARCOAL)], "after": 6},
            {"runs": [("23.2%  ", 19, True, AMBER), ("Moderate-to-severe generalized anxiety (GAD-7)", 11, False, CHARCOAL)], "after": 6},
            {"runs": [("18.8%  ", 19, True, NAVY), ("Lifetime suicidal thoughts (6.7% past attempt)", 11, False, CHARCOAL)], "after": 12},
            {"text": "Supporting National Findings", "size": 12, "bold": True, "color": NAVY, "after": 4},
            {"text": "  • NMHS India (Murthy, 2017): 70-92% treatment gap; <1 psychiatrist per 100k population.", "size": 10.5, "bold": False, "color": TXT_BODY, "line_spc": 116, "after": 4},
            {"text": "  • Jaisoorya (2021, IJMR): Urged stigma-free campus screening integrated with national care cascades (Debnath et al., 2025).", "size": 10.5, "bold": False, "color": TXT_BODY, "line_spc": 116, "after": 0},
        ],
    )

    # Right Zone: Top = Clinical & ML Foundations; Bottom = Govt Tele-MANAS Scale
    s3.add_rect(
        emu(6.75), emu(1.52), emu(6.03), emu(2.65), fill=BG_WHITE, line=TEAL, line_pt=1.0, pad_lr=160000, pad_tb=120000, anim_step=1,
        text_runs=[
            {"text": "VALIDATED PSYCHOMETRIC & COMPUTATIONAL BASELINE", "size": 9.5, "bold": True, "color": TEAL, "after": 5},
            {"text": "  • PHQ-4 (Kroenke et al., 2009; Lowe et al., 2010): Ultra-brief 4-item PHQ-2 + GAD-2 scale; subscale >= 3 flags clinical risk without fatigue.", "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 116, "after": 4},
            {"text": "  • Imbalanced ML & XAI: Fold-isolated SMOTE (Chawla et al., 2002; Lemaitre et al., 2017) prevents CV leakage; TreeExplainer SHAP (Lundberg & Lee, 2017) surfaces interpretable drivers.", "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 116, "after": 4},
            {"text": "  • Legal & Quality Standards: MHCA 2017 Sec. 23 Confidentiality, DPDPA 2023 minimization, TRIPOD+AI (Collins et al., 2024), ISO/IEC 25010.", "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 116, "after": 0},
        ],
    )

    s3.add_rect(
        emu(6.75), emu(4.35), emu(6.03), emu(2.52), fill=BG_TEAL_SOFT, line=TEAL, line_pt=1.0, pad_lr=160000, pad_tb=120000, anim_step=2,
        text_runs=[
            {"text": "GOVERNMENT DIGITAL HEALTH PROOF: TELE-MANAS (14416)", "size": 9.5, "bold": True, "color": TEAL, "after": 5},
            {"text": "Launched Oct 10, 2022 (MoHFW) for 24/7 toll-free multilingual counseling (PIB releases & Suhas et al., 2026, Br. J. Psychiatry):", "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 116, "after": 8},
            {"runs": [("10.0 Lakh+ calls  ", 13.5, True, NAVY), ("crossed by May 29, 2024 (PIB)", 10.5, False, TXT_BODY)], "after": 4},
            {"runs": [("29.82 Lakh calls  ", 13.5, True, NAVY), ("reached by Dec 2025 (MoHFW)", 10.5, False, TXT_BODY)], "after": 4},
            {"runs": [("47.75 Lakh+ calls ", 13.5, True, CRIMSON), ("reported ahead of World Mental Health Day (Oct 2026, PIB)", 10.5, False, TXT_BODY)], "after": 0},
        ],
    )
    s3.notes_text = "Slide 3: Anchor problem in real Indian news (The Hindu May 2024 NIMHANS study), clinical standards (PHQ-4, TRIPOD+AI), and PIB official Tele-MANAS growth to 47.75 lakh+ calls."
    slides.append(s3)

    # =========================================================================
    # SLIDE 4: EXISTING SOLUTIONS & RESEARCH GAPS (Native Table + Photo + Gaps)
    # =========================================================================
    s4 = SlideBuilder(4, BG_WHITE, "fade")
    s4.add_header_chrome(
        4,
        "04  Existing Solutions & Research Gaps",
        "Existing Campus and App Solutions Fail on Anonymity, Language, and Leakage Rigor",
        "Photo: Rural student studying with mobile device in India (Wikimedia Commons, CC BY-SA 3.0).",
    )
    s4.add_table(
        emu(0.55), emu(1.52), emu(8.65), emu(3.35),
        [emu(1.95), emu(2.15), emu(2.10), emu(2.45)],
        ["Existing Modality", "Privacy & Stigma", "Language & Access", "Primary Unsolved Limitation"],
        [
            ["Campus Counseling Desks", "Low: physical visits risk peer & faculty visibility", "English / limited hours", "60.95% of campuses lack clear active access"],
            ["University ERP / Grievances", "None: tied to student roll number & login", "Formal English portals", "Students avoid disclosing distress to faculty"],
            ["Commercial Wellness Apps", "Moderate: requires signup, email & paywalls", "Predominantly urban English", "Excludes 81.1% regional / Hinglish comfort"],
            ["Prior Academic ML Drafts", "Offline notebooks only; no safe live triage", "Raw 91-col dummy clutter", "Target leakage (Q19-Q22) or global SMOTE"],
        ],
        row_font_pt=9.8, hdr_font_pt=10.2, anim_step=0,
    )

    # Right photo
    px, py, pw, ph = fit_box(*media_dims["real_student_studying.jpg"], emu(9.45), emu(1.52), emu(3.33), emu(2.75))
    s4.add_image("real_student_studying.jpg", px, py, pw, ph, anim_step=0, border_col=HAIRLINE, border_pt=0.75)
    s4.add_rect(
        emu(9.45), emu(4.32), emu(3.33), emu(0.55), fill=BG_SOFT, line=HAIRLINE, line_pt=0.5, valign="ctr", pad_lr=70000, anim_step=0,
        text_runs=[{"text": "Mobile-first reality: non-metro learners rely on personal phones over clinical clinics.", "size": 9.0, "bold": False, "color": TXT_BODY, "line_spc": 110, "after": 0}],
    )

    # Bottom Research Gap Synthesis Banner (3 unsolved gaps unified)
    s4.add_rect(
        emu(0.55), emu(5.15), emu(12.23), emu(1.70), fill=BG_SOFT, line=NAVY, line_pt=1.2, valign="ctr", pad_lr=160000, pad_tb=90000, anim_step=1,
        text_runs=[
            {"text": "THREE CRITICAL RESEARCH GAPS IDENTIFIED FOR THIS PROJECT", "size": 9.8, "bold": True, "color": NAVY, "after": 5},
            {"runs": [("Gap 1 (Zero-PII + Vernacular Gap): ", 10.8, True, CHARCOAL), ("No anonymous, login-free screening tool localizes full questions & options into Marathi and Hindi.", 10.5, False, TXT_BODY)], "after": 4},
            {"runs": [("Gap 2 (Non-Clinical Leak-Free ML): ", 10.8, True, CHARCOAL), ("Existing surveys rarely predict PHQ-4 risk strictly from everyday Q1-Q18 lifestyle/barrier signals with fold-isolated SMOTE and SHAP.", 10.5, False, TXT_BODY)], "after": 4},
            {"runs": [("Gap 3 (Stepped Tele-MANAS Bridge): ", 10.8, True, CHARCOAL), ("Probabilistic models lack deterministic safety overrides that route severe distress cleanly to Tele-MANAS (14416).", 10.5, False, TXT_BODY)], "after": 0},
        ],
    )
    s4.notes_text = "Slide 4: Contrast the 4 existing approaches via native comparison table, then click to emphasize the 3 unsolved gaps bridging directly into our primary survey and ML design."
    slides.append(s4)

    # =========================================================================
    # SLIDE 5: OUR RESEARCH & FINDINGS (Consulting Chart + Key Callouts)
    # =========================================================================
    s5 = SlideBuilder(5, BG_WHITE, "fade")
    s5.add_header_chrome(
        5,
        "05  Our Empirical Research & Findings",
        "Our N = 169 Survey Reveals 65.1% High Risk and 81.1% Non-English Preference",
        "Primary Data: 25-column Zero-PII Google Form (N = 170 collected -> 169 valid after dropping incomplete Row 117; 51 Rural, 42 Semi-Urban, 76 Urban; hybrid organic + n8n distribution).",
    )
    px, py, pw, ph = fit_box(*media_dims["fig_slide5_survey_findings.png"], emu(0.55), emu(1.48), emu(8.25), emu(4.55))
    s5.add_image("fig_slide5_survey_findings.png", px, py, pw, ph, anim_step=0)

    # Bottom concise methodology note under chart
    s5.add_rect(
        emu(0.55), emu(6.15), emu(8.25), emu(0.75), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=110000, anim_step=0,
        text_runs=[
            {"runs": [("Statistical Methodology: ", 9.8, True, NAVY), ("PHQ-4 Ground Truth (PHQ2 >= 3 or GAD2 >= 3 = High Risk). Pearson Chi-Square & Kruskal-Wallis tests at alpha = 0.05 (Geography p = 0.090, V = 0.154 -> distress spans all regions).", 9.5, False, TXT_BODY)], "line_spc": 112, "after": 0},
        ],
    )

    # Right Insight Callouts (stacked clean editorial numbers)
    insights = [
        (f"{st['non_english_lang_pct']}%", "Prefer Hinglish (44.4%) or Regional Marathi/Hindi (36.7%) over English-only tools", NAVY),
        (f"{st['lack_clear_counselor_pct']}%", "Lack clear access to an active campus counselor (absent, unaware, or awkward)", TEAL),
        ("21.3%", "Would turn to 'No One' during a severe emotional crisis (Q14 isolation signal)", CRIMSON),
        ("+10.2 pp", "Higher 'No Local Counselors' barrier in Non-Metro vs. Urban (36.6% vs. 26.3%)", AMBER),
    ]
    iy = emu(1.52)
    for stat_val, stat_desc, col in insights:
        s5.add_rect(
            emu(9.05), iy, emu(3.73), emu(1.22), fill=BG_WHITE, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=120000, anim_step=1,
            text_runs=[
                {"text": stat_val, "size": 21, "bold": True, "color": col, "after": 2},
                {"text": stat_desc, "size": 9.8, "bold": False, "color": TXT_BODY, "line_spc": 112, "after": 0},
            ],
        )
        iy += emu(1.36)
    s5.notes_text = "Slide 5: Walk through the 2-panel empirical survey figure (N=169): 72.5% High Risk in rural cohorts and leading stigma/parental/language barriers, then click to highlight the 4 critical findings."
    slides.append(s5)

    # =========================================================================
    # SLIDE 6: PROPOSED SOLUTION (Objectives -> 4-Layer Solution Architecture)
    # =========================================================================
    s6 = SlideBuilder(6, BG_WHITE, "fade")
    s6.add_header_chrome(
        6,
        "06  Proposed Solution",
        "A Zero-PII, Multilingual ML Screening & Tele-MANAS Triage Framework Built from Q1-Q18",
        "Scope Clarity: Implemented prototype provides anonymous non-clinical screening & deterministic helpline routing (clinical EHR storage excluded by design).",
    )

    # Left Column: Core Objectives Alignment
    s6.add_rect(
        emu(0.55), emu(1.52), emu(4.05), emu(5.38), fill=BG_SOFT, line=NAVY, line_pt=1.0, pad_lr=140000, pad_tb=130000, anim_step=0,
        text_runs=[
            {"text": "PROJECT OBJECTIVES", "size": 10, "bold": True, "color": NAVY, "after": 8},
            {"runs": [("O1  Quantify Barriers: ", 10.5, True, CHARCOAL), ("Measure stigma, cost, language & counselor gaps across cohorts.", 10.2, False, TXT_BODY)], "line_spc": 115, "after": 7},
            {"runs": [("O2  Zero-Leakage Schema: ", 10.5, True, CHARCOAL), ("Engineer 51 clean Q1-Q18 predictors; drop Q19-Q22 completely from X.", 10.2, False, TXT_BODY)], "line_spc": 115, "after": 7},
            {"runs": [("O3  Fold-Isolated ML: ", 10.5, True, CHARCOAL), ("Benchmark LR, SVM, RF & XGBoost with SMOTE inside CV folds.", 10.2, False, TXT_BODY)], "line_spc": 115, "after": 7},
            {"runs": [("O4  SHAP Explainability: ", 10.5, True, CHARCOAL), ("Identify actionable non-clinical risk drivers transparently.", 10.2, False, TXT_BODY)], "line_spc": 115, "after": 7},
            {"runs": [("O5  Safe Vernacular App: ", 10.5, True, CHARCOAL), ("Deploy EN/MR/HI Streamlit triage wired to Tele-MANAS (14416).", 10.2, False, TXT_BODY)], "line_spc": 115, "after": 0},
        ],
    )

    # Right Zone: 4 Horizontal Solution Pillars answering Gaps 1-3 cleanly
    layers = [
        ("01", "Zero-PII Anonymous Check-In (Addresses Stigma & DPDPA 2023)", "Collects zero names, emails, roll numbers, or phone numbers. In-memory vector computation with zero database persistence.", NAVY, BG_WHITE),
        ("02", "Full EN / Marathi / Hindi Localization (Addresses 81.1% Vernacular Gap)", "Canonical English feature keys decoupled via format_func display mapping across all 18 prompts, dropdowns, sliders & risk tips.", TEAL, BG_WHITE),
        ("03", "Leak-Free 51-Feature ML + TreeExplainer SHAP (Addresses Leakage Drafts)", "Collapses 91 noisy multi-select dummies into 51 deterministic Q1-Q18 features; pairs RF pipeline with SHAP attribution.", NAVY, BG_WHITE),
        ("04", "Bidirectional Clinical Safety Guardrails (Addresses Tele-MANAS Bridge)", "Deterministically escalates severe stress + low sleep (<=5h) or isolation to High Risk (Tele-MANAS 14416) while calibrating healthy profiles.", CRIMSON, BG_RED_SOFT),
    ]
    ly = emu(1.52)
    for num, ltitle, lbody, lcol, lbg in layers:
        s6.add_rect(
            emu(4.90), ly, emu(0.65), emu(1.20), fill=lcol, valign="ctr", pad_lr=0, anim_step=1,
            text_runs=[{"text": num, "size": 15, "bold": True, "color": WHITE, "align": "ctr", "after": 0}],
        )
        s6.add_rect(
            emu(5.55), ly, emu(7.23), emu(1.20), fill=lbg, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=130000, anim_step=1,
            text_runs=[
                {"text": ltitle, "size": 12.0, "bold": True, "color": lcol, "after": 3},
                {"text": lbody, "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 114, "after": 0},
            ],
        )
        ly += emu(1.39)
    s6.notes_text = "Slide 6: Connect objectives O1-O5 directly to our 4 solution layers, explaining how Zero-PII, trilingual support, 51 non-clinical features, and deterministic Tele-MANAS overrides solve Gaps 1-3."
    slides.append(s6)

    # =========================================================================
    # SLIDE 7: SYSTEM ARCHITECTURE & WORKFLOW (Native Editable Progressive Flow)
    # =========================================================================
    s7 = SlideBuilder(7, BG_WHITE, "fade")
    s7.add_header_chrome(
        7,
        "07  System Architecture & Workflow",
        "End-to-End Architecture Isolates Offline SMOTE Training from Ephemeral Online Triage",
        "Source: model/feature_engineering.py (296 lines), model/train_pipeline.py (371 lines), app/app.py (441 lines). RAM-only inference.",
    )

    # Track 1 Label (Offline)
    s7.add_rect(emu(0.55), emu(1.48), emu(12.23), emu(0.26), pad_lr=0, pad_tb=0, anim_step=0,
                text_runs=[{"text": "TRACK A  |  OFFLINE TRAINING, LEAKAGE PREVENTION & XAI PIPELINE", "size": 9.5, "bold": True, "color": NAVY, "after": 0}])

    off_boxes = [
        ("1. Data & PHQ-4 Labels", "Google Form CSV (N=169)\nQ1-Q18 Predictors\nQ19-Q22 -> Risk_Level y\nDrops Timestamp/PII", NAVY, BG_SOFT),
        ("2. Feature Engineering", "feature_engineering.py\n51 Clean Features\nExact Multi-Select Flags\nAssert Zero PHQ-4 in X", TEAL, BG_TEAL_SOFT),
        ("3. 5-Fold Stratified CV", "80/20 Split (135 / 34)\nInside Pipeline Only:\nStandardScaler + SMOTE\nLR, SVM, RF, XGBoost", NAVY, BG_SOFT),
        ("4. Artifacts & SHAP", "best_pipeline.pkl (RF)\nxgboost_optimized.pkl\nmodel_columns.pkl (51)\nTreeExplainer SHAP Top-12", TEAL, BG_TEAL_SOFT),
    ]
    bx = emu(0.55)
    bw = emu(2.72)
    bh = emu(1.95)
    bgap = emu(0.45)
    for i, (btitle, btxt, bcol, bfill) in enumerate(off_boxes):
        # Header cap + body
        s7.add_rect(bx, emu(1.80), bw, emu(0.42), fill=bcol, valign="ctr", anim_step=0,
                    text_runs=[{"text": btitle, "size": 11, "bold": True, "color": WHITE, "align": "ctr", "after": 0}])
        s7.add_rect(bx, emu(2.22), bw, bh - emu(0.42), fill=bfill, line=bcol, line_pt=0.9, valign="ctr", pad_lr=90000, anim_step=0,
                    text_runs=[{"text": btxt, "size": 10, "bold": False, "color": CHARCOAL, "align": "ctr", "line_spc": 122, "after": 0}])
        if i < 3:
            s7.add_line(bx + bw + emu(0.05), emu(2.75), bgap - emu(0.10), 0, color=NAVY, width_pt=1.5, tail_arrow=True, anim_step=0)
        bx += bw + bgap

    # Divider + Track 2 Label (Online)
    s7.add_line(emu(0.55), emu(3.98), emu(9.65), 0, color=HAIRLINE, width_pt=0.75, anim_step=1)
    s7.add_rect(emu(0.55), emu(4.08), emu(9.0), emu(0.26), pad_lr=0, pad_tb=0, anim_step=1,
                text_runs=[{"text": "TRACK B  |  ONLINE EPHEMERAL INFERENCE & BIDIRECTIONAL SAFETY OVERRIDE (RAM-ONLY)", "size": 9.5, "bold": True, "color": TEAL, "after": 0}])

    # Vertical connector from Box 4 (x=10.06..12.78, center ~11.42) down cleanly to Online Box 2
    s7.add_line(emu(11.42), emu(3.77), 0, emu(0.60), color=TEAL, width_pt=1.5, tail_arrow=True, anim_step=1)
    s7.add_rect(emu(9.72), emu(3.84), emu(1.62), emu(0.32), fill=BG_WHITE, pad_lr=20000, anim_step=1,
                text_runs=[{"text": "Load .pkl Once", "size": 8.5, "bold": True, "color": TEAL, "align": "r", "after": 0}])

    # Online 3-stage workflow: Step 1 (Input) -> Step 2 (Model & Safety Guardrails) -> Step 3 (Output)
    on_specs = [
        (1, emu(0.55), emu(3.65), "5. Multilingual UI (app/app.py)", "Sidebar Language: EN | Marathi | Hindi\n18 Non-Clinical Inputs (Q1-Q18)\nformat_func keeps model keys intact", NAVY, BG_WHITE),
        (2, emu(4.65), emu(4.05), "6. Inference + evaluate_safety_override()", "build_single_response_vector() [51]\nRF predict_proba() -> [P0, P1, P2]\nUpward: Stress >= 8 & Sleep <= 5h -> Tier 2\nDownward: Healthy Profile -> Tier 0", AMBER, BG_AMBER_SOFT),
        (3, emu(9.15), emu(3.63), "7. Stepped-Care Response UI", "st.html() Animated Result Cards\nModel Confidence Progress Bars\nGuided 4-7-8 Breathing Cadence\nOne-Tap Tele-MANAS (14416)", CRIMSON, BG_RED_SOFT),
    ]
    for step_g, ox, ow, otitle, otxt, ocol, ofill in on_specs:
        s7.add_rect(ox, emu(4.42), ow, emu(0.42), fill=ocol, valign="ctr", anim_step=step_g,
                    text_runs=[{"text": otitle, "size": 11, "bold": True, "color": WHITE, "align": "ctr", "after": 0}])
        s7.add_rect(ox, emu(4.84), ow, emu(1.62), fill=ofill, line=ocol, line_pt=1.0, valign="ctr", pad_lr=90000, anim_step=step_g,
                    text_runs=[{"text": otxt, "size": 10, "bold": False, "color": CHARCOAL, "align": "ctr", "line_spc": 122, "after": 0}])

    s7.add_line(emu(4.25), emu(5.45), emu(0.35), 0, color=NAVY, width_pt=1.6, tail_arrow=True, anim_step=2)
    s7.add_line(emu(8.75), emu(5.45), emu(0.35), 0, color=CRIMSON, width_pt=1.6, tail_arrow=True, anim_step=3)

    # Compliance Bar
    s7.add_rect(emu(0.55), emu(6.58), emu(12.23), emu(0.42), fill=BG_PANEL, line=HAIRLINE, line_pt=0.75, valign="ctr", anim_step=3,
                text_runs=[{"text": "Zero-Persistence Privacy Guarantee: Zero SQL writes, zero cookies, non-diagnostic wellness disclaimer displayed on every result.", "size": 9.5, "bold": True, "color": NAVY, "align": "ctr", "after": 0}])
    s7.notes_text = "Slide 7: Animate sequentially from Offline Track A -> Click 1 Online Multilingual UI -> Click 2 ML & Safety Guardrail processing -> Click 3 Stepped-Care Tele-MANAS output."
    slides.append(s7)

    # =========================================================================
    # SLIDE 8: IMPLEMENTATION (Tech Stack + 3 Real Chrome UI Screenshots)
    # =========================================================================
    s8 = SlideBuilder(8, BG_WHITE, "fade")
    s8.add_header_chrome(
        8,
        "08  Implementation & Real Product Screenshots",
        "Full English, Marathi, and Hindi Prototype Deployed with Animated Safety Triage",
        "All screenshots captured directly from live containerized Streamlit prototype (http://localhost:8501) during Chrome DevTools QA.",
    )

    # Left Column: Concise Tech Stack & Implemented Capabilities
    s8.add_rect(
        emu(0.55), emu(1.52), emu(3.25), emu(5.38), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, pad_lr=130000, pad_tb=130000, anim_step=0,
        text_runs=[
            {"text": "IMPLEMENTED STACK", "size": 9.8, "bold": True, "color": NAVY, "after": 6},
            {"text": "  • Runtime: Python 3.12-slim + Docker Compose (isolated runtime).", "size": 10.0, "bold": False, "color": CHARCOAL, "line_spc": 114, "after": 5},
            {"text": "  • ML & XAI: scikit-learn, imbalanced-learn, XGBoost, SciPy, SHAP.", "size": 10.0, "bold": False, "color": CHARCOAL, "line_spc": 114, "after": 5},
            {"text": "  • Frontend: Streamlit st.html() with pure-CSS fade, bar-grow & 4-7-8 breathing animations.", "size": 10.0, "bold": False, "color": CHARCOAL, "line_spc": 114, "after": 5},
            {"text": "  • Localization: app/translations.py (419 lines) translating all headings, Q1-Q18 & options.", "size": 10.0, "bold": False, "color": CHARCOAL, "line_spc": 114, "after": 10},
            {"text": "KEY ENGINEERING FIXES", "size": 9.8, "bold": True, "color": TEAL, "after": 5},
            {"text": "  • Migrated HTML cards from st.markdown to st.html() (zero raw markup).", "size": 9.8, "bold": False, "color": TXT_BODY, "line_spc": 114, "after": 4},
            {"text": "  • Bidirectional guardrails fix 65% base-rate skew without missing crises.", "size": 9.8, "bold": False, "color": TXT_BODY, "line_spc": 114, "after": 0},
        ],
    )

    # Right 3 Real Chrome Screenshots with Editorial Annotations (staggered progressive reveal)
    shots = [
        (1, "ui_form_english.png", emu(4.02), "1. Zero-PII Form & Privacy Notice", "Collects Q1-Q18 lifestyle/barrier context only."),
        (2, "ui_form_hindi.png", emu(7.02), "2. Live Marathi / Hindi Switching", "Full Devanagari questions & multi-select chips."),
        (3, "ui_result_high_risk.png", emu(10.02), "3. Safety Override & Tele-MANAS", "Animated confidence bars + clickable tel:14416."),
    ]
    for step_g, fname, sx, cap_t, cap_s in shots:
        px, py, pw, ph = fit_box(*media_dims[fname], sx, emu(1.52), emu(2.76), emu(3.85))
        s8.add_image(fname, px, py, pw, ph, anim_step=step_g, border_col=NAVY, border_pt=1.0)
        s8.add_rect(
            sx, py + ph + emu(0.14), emu(2.76), emu(0.95), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=80000, anim_step=step_g,
            text_runs=[
                {"text": cap_t, "size": 9.8, "bold": True, "color": NAVY, "after": 3},
                {"text": cap_s, "size": 8.9, "bold": False, "color": TXT_BODY, "line_spc": 112, "after": 0},
            ],
        )
    s8.notes_text = "Slide 8: Present implemented tech stack, then click sequentially through the 3 authentic Chrome screenshots captured from http://localhost:8501: English form, Hindi Devanagari localization, and High-Risk safety triage."
    slides.append(s8)

    # =========================================================================
    # SLIDE 9: RESULTS, EVALUATION, LIMITATIONS & FUTURE SCOPE
    # =========================================================================
    s9 = SlideBuilder(9, BG_WHITE, "fade")
    s9.add_header_chrome(
        9,
        "09  Results, Evaluation & Limitations",
        "Random Forest Leads Accuracy (70.59%), XGBoost Captures 90.91% High Risk",
        "Verified via 5-fold Stratified CV with SMOTE in pipeline (n_train=135), held-out test set (n=34), 8/8 unit tests & Chrome QA.",
    )

    # Top Left: Benchmark Table
    s9.add_table(
        emu(0.55), emu(1.50), emu(6.25), emu(2.55),
        [emu(2.25), emu(0.95), emu(1.00), emu(1.00), emu(1.05)],
        ["Classifier (51 Features)", "CV Acc", "CV W-F1", "Test Acc", "Test AUC"],
        [
            ["Logistic Regression", f"{cv_b['Logistic Regression']['cv_accuracy_mean']:.4f}", f"{cv_b['Logistic Regression']['cv_f1_weighted_mean']:.4f}", f"{te_b['Logistic Regression']['test_accuracy']:.4f}", f"{te_b['Logistic Regression']['test_roc_auc_ovr_weighted']:.4f}"],
            ["SVM (RBF Kernel)", f"{cv_b['SVM (RBF Kernel)']['cv_accuracy_mean']:.4f}", f"{cv_b['SVM (RBF Kernel)']['cv_f1_weighted_mean']:.4f}", f"{te_b['SVM (RBF Kernel)']['test_accuracy']:.4f}", f"{te_b['SVM (RBF Kernel)']['test_roc_auc_ovr_weighted']:.4f}"],
            ["Random Forest (Primary)", f"{cv_b['Random Forest']['cv_accuracy_mean']:.4f}", f"{cv_b['Random Forest']['cv_f1_weighted_mean']:.4f}", f"{te_b['Random Forest']['test_accuracy']:.4f}", f"{te_b['Random Forest']['test_roc_auc_ovr_weighted']:.4f}"],
            ["XGBoost (Baseline)", f"{cv_b['XGBoost']['cv_accuracy_mean']:.4f}", f"{cv_b['XGBoost']['cv_f1_weighted_mean']:.4f}", f"{te_b['XGBoost']['test_accuracy']:.4f}", f"{te_b['XGBoost']['test_roc_auc_ovr_weighted']:.4f}"],
            ["XGBoost (GridSearchCV)", "-", "-", f"{tx['test_accuracy']:.4f}", f"{tx['test_roc_auc_ovr_weighted']:.4f}"],
        ],
        row_font_pt=9.3, hdr_font_pt=9.5, anim_step=0,
    )

    # Key Testing & Class Metrics Callout under Table
    s9.add_rect(
        emu(0.55), emu(4.18), emu(6.25), emu(0.95), fill=BG_TEAL_SOFT, line=TEAL, line_pt=0.9, valign="ctr", pad_lr=110000, anim_step=0,
        text_runs=[
            {"runs": [("Tuned XGBoost High-Risk Recall: ", 10.5, True, TEAL), ("90.91% (20/22 caught, F1 = 0.7547).", 10.5, False, CHARCOAL)], "after": 3},
            {"runs": [("Verification Suite: ", 10.5, True, NAVY), ("8/8 automated Python tests passing + live Chrome QA (0 console errors across 103 requests).", 10.0, False, TXT_BODY)], "after": 0},
        ],
    )

    # Top Right: White-theme SHAP Chart
    px, py, pw, ph = fit_box(*media_dims["fig_slide9_shap.png"], emu(7.05), emu(1.48), emu(5.73), emu(3.68))
    s9.add_image("fig_slide9_shap.png", px, py, pw, ph, anim_step=1)

    # Bottom 2-Column Editorial Strip: Limitations vs Future Scope
    s9.add_rect(
        emu(0.55), emu(5.30), emu(5.95), emu(1.65), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, pad_lr=120000, pad_tb=90000, anim_step=2,
        text_runs=[
            {"text": "HONEST LIMITATIONS", "size": 9.5, "bold": True, "color": CRIMSON, "after": 4},
            {"text": "• Modest sample (N=169) & Low-Risk imbalance (11.8%; n=4 test support -> 0.00 recall).\n• Hybrid data provenance (organic + n8n simulation rows).\n• Non-diagnostic Q1-Q18 triage cannot substitute psychiatric diagnosis.", "size": 9.5, "bold": False, "color": TXT_BODY, "line_spc": 115, "after": 0},
        ],
    )
    s9.add_rect(
        emu(6.80), emu(5.30), emu(5.98), emu(1.65), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, pad_lr=120000, pad_tb=90000, anim_step=2,
        text_runs=[
            {"text": "FUTURE SCOPE (UNIMPLEMENTED ROADMAP)", "size": 9.5, "bold": True, "color": NAVY, "after": 4},
            {"text": "• Expand organic rural multi-university sampling to N > 1,000 across Maharashtra.\n• Offline-capable Marathi & Hindi PWA 2-minute relaxation audio modules.\n• Prospective semester-long clinical concordance study vs. full PHQ-9/GAD-7.", "size": 9.5, "bold": False, "color": TXT_BODY, "line_spc": 115, "after": 0},
        ],
    )
    s9.notes_text = "Slide 9: Explain why Random Forest won overall CV W-F1 (0.5700) & Test Acc (70.59%), XGBoost excelled at High-Risk Recall (90.91%), SHAP showed exercise & language barriers, and state honest limitations."
    slides.append(s9)

    # =========================================================================
    # SLIDE 10: CONCLUSION, KEY CONTRIBUTIONS & VERIFIED REFERENCES
    # =========================================================================
    s10 = SlideBuilder(10, BG_WHITE, "fade")
    s10.add_header_chrome(
        10,
        "10  Conclusion & Verified References",
        "Bridging Campus Mental Health Gaps via Privacy-First, Vernacular ML",
        "Group 12 MCA Project Defense  |  DES's NMITD, University of Mumbai  |  All code, datasets, metrics & report verified.",
    )

    # 3 Editorial Pillars separated by crisp vertical hairlines (no clunky card grid)
    pillars = [
        ("01  EMPIRICAL INSIGHT", "Stigma (37.9%), counselor access gaps (60.95%), crisis isolation (21.3%), and non-English comfort (81.1%) are widespread across Indian campuses.", NAVY),
        ("02  LEAK-FREE ML + XAI", "51 Q1-Q18 predictors with fold-isolated SMOTE achieved 70.59% accuracy (RF) and 90.91% High-Risk recall (XGBoost), led by Exercise & Language SHAP.", TEAL),
        ("03  SAFE MULTILINGUAL APP", "Full EN/MR/HI Zero-PII Streamlit screening with bidirectional clinical overrides routes distressed students to Tele-MANAS (14416).", CRIMSON),
    ]
    px_pos = emu(0.55)
    pw_col = emu(3.85)
    for i, (pttl, pbod, pcol) in enumerate(pillars):
        s10.add_line(px_pos, emu(1.58), pw_col, 0, color=pcol, width_pt=2.5, anim_step=0)
        s10.add_rect(
            px_pos, emu(1.72), pw_col, emu(1.75), pad_lr=40000, pad_tb=40000, anim_step=0,
            text_runs=[
                {"text": pttl, "size": 11.0, "bold": True, "color": pcol, "after": 5},
                {"text": pbod, "size": 10.5, "bold": False, "color": CHARCOAL, "line_spc": 120, "after": 0},
            ],
        )
        if i < 2:
            s10.add_line(px_pos + pw_col + emu(0.16), emu(1.58), 0, emu(1.85), color=HAIRLINE, width_pt=0.6, anim_step=0)
        px_pos += emu(4.18)

    # Verified References & Media Attributions Block
    s10.add_rect(
        emu(0.55), emu(3.55), emu(12.23), emu(2.48), fill=BG_SOFT, line=HAIRLINE, line_pt=0.75, valign="ctr", pad_lr=140000, pad_tb=90000, anim_step=1,
        text_runs=[
            {"text": "VERIFIED RESEARCH, NEWS & AUTHENTIC IMAGE SOURCES", "size": 9.2, "bold": True, "color": NAVY, "after": 4},
            {"text": "• Kroenke et al. (2009), Psychosomatics 50(6), DOI: 10.1016/S0033-3182(09)70864-3; Lowe et al. (2010), J. Affect. Disord., DOI: 10.1016/j.jad.2009.06.019.", "size": 8.6, "bold": False, "color": TXT_BODY, "after": 2},
            {"text": "• Cherian et al. (2024/2025), Indian J. Psychol. Med., DOI: 10.1177/02537176241244775; The Hindu (May 16, 2024): thehindu.com/.../article68182740.ece.", "size": 8.6, "bold": False, "color": TXT_BODY, "after": 2},
            {"text": "• Murthy (2017), Indian J. Psychiatry; Mathur et al. (2024, PMC12022873); Jaisoorya (2021, PMC9210532); Debnath et al. (2025, PMC12468826).", "size": 8.6, "bold": False, "color": TXT_BODY, "after": 2},
            {"text": "• Suhas et al. (2026), Br. J. Psychiatry, DOI: 10.1192/bjp.2026.10733; MoHFW Tele-MANAS (telemanas.mohfw.gov.in) & PIB releases (2024-2026).", "size": 8.6, "bold": False, "color": TXT_BODY, "after": 2},
            {"text": "• Chawla et al. (2002), JAIR; Chen & Guestrin (2016), KDD; Lundberg & Lee (2017), NeurIPS; Collins et al. (2024, BMJ TRIPOD+AI); MHCA 2017 & DPDPA 2023.", "size": 8.6, "bold": False, "color": TXT_BODY, "after": 2},
            {"text": "• Photos (Wikimedia Commons): University of Mumbai Fort Campus (CC BY 4.0); Adithanar College Classroom (CC0); India Student Studying (CC BY-SA 3.0).", "size": 8.6, "bold": False, "color": TXT_MUTED, "after": 0},
        ],
    )

    # Minimal Keynote Thank-You Strip
    s10.add_rect(
        emu(0.55), emu(6.18), emu(12.23), emu(0.75), fill=NAVY, valign="ctr", pad_lr=180000, anim_step=2,
        text_runs=[{
            "runs": [
                ("Thank You  |  Questions & Live Prototype Walkthrough     ", 14.5, True, WHITE),
                ("Shreyash Bhosale (2018173) • Harsh Kadam (2018163) • Namira Mulla (2018165)", 10.5, False, BG_PANEL),
            ],
            "align": "ctr", "after": 0,
        }],
    )
    s10.notes_text = "Slide 10: Conclude with the 3 core contributions, acknowledge all peer-reviewed/news/Wikimedia sources transparently, and invite questions from the NMITD evaluation panel."
    slides.append(s10)

    assert len(slides) <= 10, f"Exceeded strict 10-slide limit: {len(slides)}"

    pkg_parts = static_package_parts(len(slides), media_files)
    for sb in slides:
        i = sb.slide_num
        pkg_parts[f"ppt/slides/slide{i}.xml"] = sb.render_slide_xml()
        pkg_parts[f"ppt/slides/_rels/slide{i}.xml.rels"] = sb.render_rels_xml()
        pkg_parts[f"ppt/notesSlides/notesSlide{i}.xml"] = sb.render_notes_xml()

    out_pptx = root_dir / "docs" / "MCA_Research_Presentation.pptx"
    with zipfile.ZipFile(out_pptx, "w", zipfile.ZIP_DEFLATED) as zf:
        for name, data in pkg_parts.items():
            zf.writestr(name, data)
    print(f"Generated {out_pptx} ({out_pptx.stat().st_size} bytes, {len(slides)} slides)")


if __name__ == "__main__":
    build_deck(Path(__file__).resolve().parents[1])
