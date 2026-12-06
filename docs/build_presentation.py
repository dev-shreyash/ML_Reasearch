"""Generate an interactive, animated 12-slide widescreen (.pptx) deck in pure Python OOXML.

Builds `docs/MCA_Research_Presentation.pptx` directly from:
- `model/artifacts/metrics_summary.json` (100% factual Colab & test metrics)
- `data/Copy of Student Wellbeing Survey Responses - Form responses 1.csv`
- `model/figures/fig1..fig5.png` (real Colab charts)
- `docs/presentation_assets/{hero_cover,campus_editorial,xai_triage}.jpg`

Includes native OOXML slide transitions (`p:transition`), staggered cascading
entrance animations (`p:timing`), clickable interactive slide-jump navigation pills
(`ppaction://hlinksldjump`), and speaker notes (`ppt/notesSlides/`).
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
import struct
from typing import Any, Dict, List, Optional, Tuple
import xml.etree.ElementTree as ET
import zipfile


P_NS = "http://schemas.openxmlformats.org/presentationml/2006/main"
A_NS = "http://schemas.openxmlformats.org/drawingml/2006/main"
R_NS = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
REL_NS = "http://schemas.openxmlformats.org/package/relationships"
CT_NS = "http://schemas.openxmlformats.org/package/2006/content-types"

SLIDE_W = 12192000  # 13.333 in (16:9 widescreen)
SLIDE_H = 6858000   # 7.500 in

# Cohesive Dark-Midnight & Luminous Cyan/Emerald/Amber Theme
BG_DARK = "0B132B"
BG_SLATE = "111C38"
CARD_DARK = "172549"
CARD_ALT = "1B2E58"
CARD_BORDER = "2A4478"
ACCENT_CYAN = "06B6D4"
ACCENT_TEAL = "14B8A6"
ACCENT_EMERALD = "10B981"
ACCENT_AMBER = "F59E0B"
ACCENT_CORAL = "EF4444"
ACCENT_INDIGO = "6366F1"
TXT_LIGHT = "F8FAFC"
TXT_MUTED = "CBD5E1"
TXT_DIM = "94A3B8"
WHITE = "FFFFFF"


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
            if marker == 0xD9 or marker == 0xDA:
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
    """Builds individual slide XML, relationships, animations, and speaker notes."""

    def __init__(self, slide_num: int, bg_hex: str = BG_DARK, transition: str = "fade") -> None:
        self.slide_num = slide_num
        self.bg_hex = bg_hex
        self.transition = transition
        self.next_spid = 100
        self.next_rid = 2  # rId1 reserved for slideLayout1
        self.shapes: List[str] = []
        self.rels: List[Tuple[str, str, str]] = [
            ("rId1", "http://schemas.openxmlformats.org/officeDocument/2006/relationships/slideLayout", "../slideLayouts/slideLayout1.xml")
        ]
        self.anim_spids: List[int] = []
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

    def add_image(
        self,
        media_target: str,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        animate: bool = True,
        alpha_pct: Optional[int] = None,
    ) -> int:
        spid = self.alloc_spid()
        rid = self.add_rel(
            "http://schemas.openxmlformats.org/officeDocument/2006/relationships/image",
            f"../media/{media_target}",
        )
        alpha_xml = f'<a:alphaModFix amt="{alpha_pct * 1000}"/>' if alpha_pct is not None else ""
        self.shapes.append(
            f'<p:pic>'
            f'<p:nvPicPr><p:cNvPr id="{spid}" name="Pic{spid}"/><p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}">{alpha_xml}</a:blip><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            f'<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            f'</p:pic>'
        )
        if animate:
            self.anim_spids.append(spid)
        return spid

    def add_rect(
        self,
        x: int,
        y: int,
        w: int,
        h: int,
        *,
        fill: Optional[str] = CARD_DARK,
        fill_alpha: Optional[int] = None,
        line: Optional[str] = None,
        line_pt: float = 1.0,
        radius: int = 12000,
        text_runs: Optional[List[Dict[str, Any]]] = None,
        valign: str = "t",
        pad_lr: int = 140000,
        pad_tb: int = 90000,
        jump_slide: Optional[int] = None,
        animate: bool = False,
    ) -> int:
        spid = self.alloc_spid()
        hlink_xml = ""
        if jump_slide is not None:
            j_rid = self.add_slide_jump_rel(jump_slide)
            hlink_xml = f'<a:hlinkClick r:id="{j_rid}" action="ppaction://hlinksldjump"/>'

        if fill is None:
            fill_xml = "<a:noFill/>"
        else:
            a_xml = f'<a:alpha val="{fill_alpha * 1000}"/>' if fill_alpha is not None else ""
            fill_xml = f'<a:solidFill><a:srgbClr val="{fill}">{a_xml}</a:srgbClr></a:solidFill>'

        if line is None:
            ln_xml = "<a:ln><a:noFill/></a:ln>"
        else:
            ln_w = int(line_pt * 12700)
            ln_xml = f'<a:ln w="{ln_w}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>'

        geom = f'<a:prstGeom prst="roundRect"><a:avLst><a:gd name="adj" fmla="val {radius}"/></a:avLst></a:prstGeom>' if radius > 0 else '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom>'

        paras_xml = ""
        if text_runs:
            paras = []
            for p_cfg in text_runs:
                align = p_cfg.get("align", "l")
                spc_after = int(p_cfg.get("after", 4) * 100)
                spc_before = int(p_cfg.get("before", 0) * 100)
                line_spc = p_cfg.get("line_spc", 115)
                runs = p_cfg.get("runs", [(p_cfg.get("text", ""), p_cfg.get("size", 14), p_cfg.get("bold", False), p_cfg.get("color", TXT_LIGHT))])
                r_xmls = []
                for txt, sz, bold, col in runs:
                    b_attr = ' b="1"' if bold else ""
                    r_xmls.append(
                        f'<a:r><a:rPr lang="en-US" sz="{int(sz * 100)}"{b_attr} dirty="0">'
                        f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
                        f'<a:latin typeface="Calibri"/><a:cs typeface="Calibri"/>'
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
            paras_xml = "<a:p><a:endParaRPr lang=\"en-US\"/></a:p>"

        self.shapes.append(
            f'<p:sp>'
            f'<p:nvSpPr><p:cNvPr id="{spid}" name="Shape{spid}">{hlink_xml}</p:cNvPr><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/></a:xfrm>'
            f'{geom}{fill_xml}{ln_xml}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{pad_lr}" tIns="{pad_tb}" rIns="{pad_lr}" bIns="{pad_tb}" anchor="{valign}"/>'
            f'<a:lstStyle/>{paras_xml}</p:txBody>'
            f'</p:sp>'
        )
        if animate:
            self.anim_spids.append(spid)
        return spid

    def add_nav_bar(self, active_idx: int) -> None:
        """Add clickable top navigation bar linking directly to main deck sections."""
        nav_items = [
            ("Navigator", 2),
            ("Problem", 3),
            ("Method", 5),
            ("Survey Data", 6),
            ("ML & SHAP", 8),
            ("Live Demo", 10),
            ("Testing", 11),
            ("Conclusion", 12),
        ]
        # Top subtle header strip
        self.add_rect(0, 0, SLIDE_W, emu(0.48), fill=BG_SLATE, radius=0, animate=False)
        start_x = emu(0.45)
        pill_w = emu(1.42)
        gap = emu(0.11)
        for idx, (lbl, target_s) in enumerate(nav_items):
            is_active = target_s == self.slide_num or (idx == active_idx)
            px = start_x + idx * (pill_w + gap)
            self.add_rect(
                px,
                emu(0.09),
                pill_w,
                emu(0.30),
                fill=ACCENT_CYAN if is_active else CARD_DARK,
                line=ACCENT_CYAN if is_active else CARD_BORDER,
                line_pt=0.75,
                radius=45000,
                valign="ctr",
                pad_lr=40000,
                pad_tb=15000,
                jump_slide=target_s,
                text_runs=[{"text": lbl, "size": 9.5, "bold": True, "color": BG_DARK if is_active else TXT_MUTED, "align": "ctr", "after": 0}],
            )
        # Slide badge on far right
        self.add_rect(
            emu(12.25),
            emu(0.09),
            emu(0.75),
            emu(0.30),
            fill=None,
            radius=0,
            valign="ctr",
            pad_lr=0,
            pad_tb=0,
            text_runs=[{"text": f"{self.slide_num} / 12", "size": 9.5, "bold": True, "color": TXT_DIM, "align": "r", "after": 0}],
        )

    def add_slide_header(self, tag: str, title: str, subtitle: str = "") -> None:
        self.add_rect(
            emu(0.5), emu(0.62), emu(2.5), emu(0.26),
            fill=None, radius=0, pad_lr=0, pad_tb=0,
            text_runs=[{"text": tag.upper(), "size": 10, "bold": True, "color": ACCENT_CYAN, "after": 0}],
        )
        self.add_rect(
            emu(0.5), emu(0.84), emu(11.8), emu(0.52),
            fill=None, radius=0, pad_lr=0, pad_tb=0,
            text_runs=[{"text": title, "size": 24, "bold": True, "color": WHITE, "after": 0}],
        )
        if subtitle:
            self.add_rect(
                emu(0.5), emu(1.34), emu(11.8), emu(0.32),
                fill=None, radius=0, pad_lr=0, pad_tb=0,
                text_runs=[{"text": subtitle, "size": 12.5, "bold": False, "color": TXT_MUTED, "after": 0}],
            )

    def build_transition_xml(self) -> str:
        trans_map = {
            "fade": '<p:fade thruBlk="0"/>',
            "push": '<p:push dir="r"/>',
            "wipe": '<p:wipe dir="r"/>',
            "cover": '<p:cover dir="l"/>',
        }
        inner = trans_map.get(self.transition, '<p:fade thruBlk="0"/>')
        return f'<p:transition spd="med" advClick="1">{inner}</p:transition>'

    def build_clean_timing_xml(self) -> str:
        """Build valid OOXML cascading entrance animations with strictly unique cTn IDs."""
        if not self.anim_spids:
            return ""
        ctn_id = 10
        pars = []
        for idx, spid in enumerate(self.anim_spids):
            delay_ms = idx * 130
            c1, c2, c3 = ctn_id, ctn_id + 1, ctn_id + 2
            ctn_id += 3
            node_type = "afterEffect" if idx == 0 else "withEffect"
            pars.append(
                f'<p:par><p:cTn id="{c1}" presetID="10" presetClass="entr" presetSubtype="0" fill="hold" nodeType="{node_type}">'
                f'<p:stCondLst><p:cond delay="{delay_ms}"/></p:stCondLst>'
                f'<p:childTnLst>'
                f'<p:set><p:cBhvr><p:cTn id="{c2}" dur="1" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst></p:cTn>'
                f'<p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl>'
                f'<p:attrNameLst><p:attrName>style.visibility</p:attrName></p:attrNameLst></p:cBhvr>'
                f'<p:to><p:strVal val="visible"/></p:to></p:set>'
                f'<p:animEffect transition="in" filter="fade">'
                f'<p:cBhvr><p:cTn id="{c3}" dur="420"/><p:tgtEl><p:spTgt spid="{spid}"/></p:tgtEl></p:cBhvr>'
                f'</p:animEffect>'
                f'</p:childTnLst>'
                f'</p:cTn></p:par>'
            )
        return (
            '<p:timing><p:tnLst><p:par>'
            '<p:cTn id="1" dur="indefinite" restart="never" nodeType="tmRoot">'
            '<p:childTnLst><p:seq concurrent="1" nextAc="seek">'
            '<p:cTn id="2" dur="indefinite" nodeType="mainSeq"><p:childTnLst>'
            '<p:par><p:cTn id="3" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            '<p:childTnLst><p:par><p:cTn id="4" fill="hold"><p:stCondLst><p:cond delay="0"/></p:stCondLst>'
            '<p:childTnLst>' + "".join(pars) + '</p:childTnLst>'
            '</p:cTn></p:par></p:childTnLst></p:cTn></p:par>'
            '</p:childTnLst></p:cTn>'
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
            + '</p:spTree>'
            '</p:cSld>'
            '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr>'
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
    """Build required OOXML package scaffolding (presentation, master, layout, theme, notesMaster)."""
    parts: Dict[str, bytes] = {}

    # [Content_Types].xml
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

    # presentation.xml + rels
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
        '<p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst>'
        '</p:sldMaster>'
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
        '</p:spTree></p:cSld>'
        '<p:clrMap bg1="dk1" tx1="lt1" bg2="dk2" tx2="lt2" accent1="accent1" accent2="accent2" accent3="accent3" accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '</p:notesMaster>'
    ).encode("utf-8")
    parts["ppt/notesMasters/_rels/notesMaster1.xml.rels"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/theme" Target="../theme/theme1.xml"/>'
        '</Relationships>'
    ).encode("utf-8")

    parts["ppt/theme/theme1.xml"] = (
        f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        f'<a:theme xmlns:a="{A_NS}" name="WellbeingTheme">'
        '<a:themeElements><a:clrScheme name="Wellbeing">'
        '<a:dk1><a:srgbClr val="0B132B"/></a:dk1><a:lt1><a:srgbClr val="F8FAFC"/></a:lt1>'
        '<a:dk2><a:srgbClr val="111C38"/></a:dk2><a:lt2><a:srgbClr val="CBD5E1"/></a:lt2>'
        '<a:accent1><a:srgbClr val="06B6D4"/></a:accent1><a:accent2><a:srgbClr val="10B981"/></a:accent2>'
        '<a:accent3><a:srgbClr val="F59E0B"/></a:accent3><a:accent4><a:srgbClr val="EF4444"/></a:accent4>'
        '<a:accent5><a:srgbClr val="6366F1"/></a:accent5><a:accent6><a:srgbClr val="14B8A6"/></a:accent6>'
        '<a:hlink><a:srgbClr val="38BDF8"/></a:hlink><a:folHlink><a:srgbClr val="94A3B8"/></a:folHlink>'
        '</a:clrScheme>'
        '<a:fontScheme name="Calibri"><a:majorFont><a:latin typeface="Calibri"/></a:majorFont><a:minorFont><a:latin typeface="Calibri"/></a:minorFont></a:fontScheme>'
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
    tests = st["tests"]
    cv_b = metrics["cv_benchmark"]
    te_b = metrics["test_benchmark"]
    tx = metrics["tuned_xgboost"]

    media_paths = {
        "hero_cover.jpg": root_dir / "docs" / "presentation_assets" / "hero_cover.jpg",
        "campus_editorial.jpg": root_dir / "docs" / "presentation_assets" / "campus_editorial.jpg",
        "xai_triage.jpg": root_dir / "docs" / "presentation_assets" / "xai_triage.jpg",
        "fig1.png": root_dir / "model" / "figures" / "fig1_geo_risk_distribution.png",
        "fig2.png": root_dir / "model" / "figures" / "fig2_barriers_comparison.png",
        "fig3.png": root_dir / "model" / "figures" / "fig3_model_roc_comparison.png",
        "fig4.png": root_dir / "model" / "figures" / "fig4_confusion_matrix.png",
        "fig5.png": root_dir / "model" / "figures" / "fig5_shap_summary.png",
    }
    media_files = {k: p.read_bytes() for k, p in media_paths.items()}
    media_dims = {k: get_image_size(p) for k, p in media_paths.items()}

    slides: List[SlideBuilder] = []

    # -------------------------------------------------------------------------
    # SLIDE 1: TITLE HERO COVER
    # -------------------------------------------------------------------------
    s1 = SlideBuilder(1, BG_DARK, "fade")
    s1.add_image("hero_cover.jpg", 0, 0, SLIDE_W, SLIDE_H, animate=False)
    s1.add_rect(0, 0, emu(8.2), SLIDE_H, fill=BG_DARK, fill_alpha=72, radius=0, animate=False)
    s1.add_rect(
        emu(0.75), emu(0.65), emu(6.9), emu(0.38),
        fill=CARD_DARK, fill_alpha=85, line=ACCENT_CYAN, line_pt=1.0, radius=40000, valign="ctr",
        animate=True,
        text_runs=[{"text": "DES's NMITD, University of Mumbai  |  MCA Research Project (2026-2027)", "size": 11.5, "bold": True, "color": ACCENT_CYAN, "align": "ctr", "after": 0}],
    )
    s1.add_rect(
        emu(0.75), emu(1.25), emu(8.6), emu(2.15),
        fill=None, radius=0, pad_lr=0, pad_tb=0, animate=True,
        text_runs=[{
            "text": "Early Mental Health Screening and Barrier Analysis for College Students in Rural and Semi-Urban Areas Using Machine Learning",
            "size": 30, "bold": True, "color": WHITE, "line_spc": 118, "after": 6,
        }],
    )
    s1.add_rect(
        emu(0.75), emu(3.55), emu(7.6), emu(0.75),
        fill=None, radius=0, pad_lr=0, pad_tb=0, animate=True,
        text_runs=[{
            "text": "Zero-PII Survey Analytics  |  Leak-Free PHQ-4 ML Triage  |  Explainable AI (SHAP)  |  Multilingual Tele-MANAS Prototype",
            "size": 14, "bold": False, "color": TXT_MUTED, "line_spc": 120, "after": 0,
        }],
    )
    s1.add_rect(
        emu(0.75), emu(4.55), emu(7.6), emu(1.05),
        fill=CARD_DARK, fill_alpha=88, line=CARD_BORDER, line_pt=1.0, radius=16000, valign="ctr", animate=True,
        text_runs=[
            {"text": "Group 12: Shreyash Bhosale (2018173)  |  Harsh Kadam (2018163)  |  Namira Mulla (2018165)", "size": 12.5, "bold": True, "color": TXT_LIGHT, "after": 4},
            {"text": "Internal Guide: Dr. Ruchi Gupta  |  Department of Master of Computer Applications", "size": 11.5, "bold": False, "color": ACCENT_TEAL, "after": 0},
        ],
    )
    s1.add_rect(
        emu(0.75), emu(5.92), emu(3.35), emu(0.55),
        fill=ACCENT_CYAN, line=WHITE, line_pt=0.75, radius=45000, valign="ctr", jump_slide=2, animate=True,
        text_runs=[{"text": "Launch Interactive Presentation  ->", "size": 13, "bold": True, "color": BG_DARK, "align": "ctr", "after": 0}],
    )
    s1.notes_text = "Welcome panel! Present project title, Group 12 team members, guide Dr. Ruchi Gupta, and click 'Launch Interactive Presentation' to open the Interactive Navigator."
    slides.append(s1)

    # -------------------------------------------------------------------------
    # SLIDE 2: INTERACTIVE NAVIGATOR & HEADLINE KPIs
    # -------------------------------------------------------------------------
    s2 = SlideBuilder(2, BG_DARK, "push")
    s2.add_image("xai_triage.jpg", 0, 0, SLIDE_W, SLIDE_H, animate=False, alpha_pct=16)
    s2.add_nav_bar(0)
    s2.add_slide_header("Interactive Hub", "Research Overview & Clickable Section Navigator", "Click any module card below during Q&A to jump directly to that section.")

    kpis = [
        ("170 / 169", "Collected / Valid Records", ACCENT_CYAN, "1 incomplete row dropped cleanly"),
        ("55.03%", "Non-Metro Cohort", ACCENT_EMERALD, "51 Rural + 42 Semi-Urban students"),
        ("81.07%", "Prefer Regional / Hinglish", ACCENT_AMBER, "Marathi/Hindi 36.7% + Hinglish 44.4%"),
        ("65.09%", "PHQ-4 High-Risk Screen", ACCENT_CORAL, "110 High | 39 Mod | 20 Low Risk"),
    ]
    for i, (num, title_k, col, sub) in enumerate(kpis):
        kx = emu(0.5) + i * emu(3.12)
        s2.add_rect(
            kx, emu(1.85), emu(2.94), emu(1.42),
            fill=CARD_DARK, fill_alpha=92, line=col, line_pt=1.5, radius=18000, animate=True,
            text_runs=[
                {"text": num, "size": 26, "bold": True, "color": col, "after": 2},
                {"text": title_k, "size": 12, "bold": True, "color": WHITE, "after": 2},
                {"text": sub, "size": 10, "bold": False, "color": TXT_MUTED, "after": 0},
            ],
        )

    jump_cards = [
        ("01  Problem & Context", "70-90% rural treatment gap & 4 bottlenecks", 3, ACCENT_CORAL),
        ("02  RQs & Literature", "10 verified papers & identified research gap", 4, ACCENT_INDIGO),
        ("03  Zero-Leakage Method", "PHQ-4 target, 51 features & SMOTE-in-CV", 5, ACCENT_CYAN),
        ("04  Survey Insights", "Geography vs. PHQ-4 Risk Distribution", 6, ACCENT_EMERALD),
        ("05  Barrier Analysis", "Stigma, Parents, Language & Feature Demand", 7, ACCENT_AMBER),
        ("06  ML Benchmarking", "4 Classifiers, ROC Curves & Confusion Matrix", 8, ACCENT_CYAN),
        ("07  SHAP Explainability", "Top non-clinical risk drivers & interpretations", 9, ACCENT_TEAL),
        ("08  Live Multilingual Demo", "EN/MR/HI app, animations & Tele-MANAS", 10, ACCENT_EMERALD),
        ("09  Testing & Statistics", "7/7 Docker tests & Chi-Square hypothesis table", 11, ACCENT_INDIGO),
        ("10  Conclusion & Future", "Key takeaways, sector impact & 1,000+ roadmap", 12, ACCENT_AMBER),
    ]
    for idx, (jtitle, jsub, jslide, jcol) in enumerate(jump_cards):
        row = idx // 5
        col_i = idx % 5
        jx = emu(0.5) + col_i * emu(2.49)
        jy = emu(3.60) + row * emu(1.62)
        s2.add_rect(
            jx, jy, emu(2.34), emu(1.42),
            fill=CARD_ALT, fill_alpha=92, line=jcol, line_pt=1.2, radius=16000, jump_slide=jslide, animate=True,
            text_runs=[
                {"text": jtitle, "size": 12, "bold": True, "color": jcol, "after": 4},
                {"text": jsub, "size": 10.5, "bold": False, "color": TXT_LIGHT, "after": 6, "line_spc": 115},
                {"text": f"Jump to Slide {jslide} ->", "size": 9.5, "bold": True, "color": TXT_DIM, "after": 0},
            ],
        )
    s2.notes_text = "Use this Navigator slide as your interactive command center. Highlight the 4 headline metrics (N=169 valid, 55% non-metro, 81% regional/Hinglish preference, 65% High-Risk PHQ-4) before walking through each card."
    slides.append(s2)

    # -------------------------------------------------------------------------
    # SLIDE 3: PROBLEM STATEMENT & CAMPUS DIVIDE
    # -------------------------------------------------------------------------
    s3 = SlideBuilder(3, BG_DARK, "wipe")
    s3.add_nav_bar(1)
    s3.add_slide_header("01 / Problem Statement", "Bridging the Rural & Semi-Urban Campus Mental Health Divide", "Why Indian college students face silent mental health crises despite expanding higher education.")

    s3.add_rect(
        emu(0.5), emu(1.80), emu(7.05), emu(1.02),
        fill=CARD_ALT, line=ACCENT_CYAN, line_pt=1.5, radius=14000, animate=True,
        text_runs=[
            {"text": "Core Problem Statement", "size": 11, "bold": True, "color": ACCENT_CYAN, "after": 2},
            {"text": "Absence of anonymous, regional-language early screening and barrier-analysis frameworks for rural and semi-urban college students leads to unaddressed distress and delayed care.", "size": 12.5, "bold": False, "color": WHITE, "after": 0},
        ],
    )
    bottlenecks = [
        ("60.95% Lack Clear Counselor Access", "103 of 169 students report no campus counselor, unsure status, or an awkward booking process (PMC9210532).", ACCENT_CORAL),
        ("81.07% Prefer Regional / Hinglish", "Commercial apps rely on formal English & heavy data, alienating Marathi, Hindi, and Hinglish speakers.", ACCENT_AMBER),
        ("37.87% Social Stigma & Disclosure Fear", "'Log Kya Kahenge' (37.87%) and fear of parents/faculty finding out (36.69%) prevent clinical visits.", ACCENT_INDIGO),
        ("21.30% Handle Crises Completely Alone", "1 in 5 students (36/169) would reach out to 'No One' in an emotional crisis, underscoring urgent triage.", ACCENT_TEAL),
    ]
    for i, (bt, bd, bcol) in enumerate(bottlenecks):
        by = emu(2.98) + i * emu(1.01)
        s3.add_rect(
            emu(0.5), by, emu(7.05), emu(0.88),
            fill=CARD_DARK, line=bcol, line_pt=1.2, radius=12000, animate=True,
            text_runs=[
                {"text": bt, "size": 12.5, "bold": True, "color": bcol, "after": 2},
                {"text": bd, "size": 10.8, "bold": False, "color": TXT_MUTED, "after": 0},
            ],
        )

    cw, ch = media_dims["campus_editorial.jpg"]
    cx, cy, c_w, c_h = fit_box(cw, ch, emu(7.80), emu(1.85), emu(5.05), emu(5.05))
    s3.add_rect(emu(7.75), emu(1.80), emu(5.15), emu(5.15), fill=CARD_DARK, line=CARD_BORDER, line_pt=1.0, radius=18000, animate=True)
    s3.add_image("campus_editorial.jpg", cx, cy, c_w, c_h, animate=True)
    s3.notes_text = "Explain the four structural bottlenecks documented in both peer-reviewed literature (70-90% rural treatment gap) and our own empirical survey (60.95% lacking clear counselor access, 81.07% non-English language preference)."
    slides.append(s3)

    # -------------------------------------------------------------------------
    # SLIDE 4: RESEARCH QUESTIONS & LITERATURE REVIEW
    # -------------------------------------------------------------------------
    s4 = SlideBuilder(4, BG_DARK, "fade")
    s4.add_nav_bar(1)
    s4.add_slide_header("02 / Research Questions & Literature", "Research Objectives & Verified Literature Gap Analysis", "Ten peer-reviewed clinical, policy, and ML studies anchor our study design.")

    s4.add_rect(
        emu(0.5), emu(1.78), emu(5.9), emu(1.38),
        fill=CARD_ALT, line=ACCENT_CYAN, line_pt=1.2, radius=14000, animate=True,
        text_runs=[
            {"text": "Research Questions & Hypothesis (H1)", "size": 12, "bold": True, "color": ACCENT_CYAN, "after": 4},
            {"text": "RQ1: How do stigma, language, and counselor barriers differ between rural/semi-urban and urban Indian students?", "size": 10.8, "color": WHITE, "after": 3},
            {"text": "RQ2: Can ML predict PHQ-4 tiers strictly from non-clinical Q1-Q18 predictors without target leakage?", "size": 10.8, "color": WHITE, "after": 0},
        ],
    )
    s4.add_rect(
        emu(6.6), emu(1.78), emu(6.2), emu(1.38),
        fill=CARD_ALT, line=ACCENT_EMERALD, line_pt=1.2, radius=14000, animate=True,
        text_runs=[
            {"text": "Identified Gap Bridged by This Study", "size": 12, "bold": True, "color": ACCENT_EMERALD, "after": 4},
            {"text": "Existing work validates PHQ-4/PHQ-9/GAD-7 clinically or outlines national campus policy, but lacks an open, zero-PII, leak-free ML + SHAP + vernacular Tele-MANAS prototype built on primary Indian student barrier data.", "size": 11, "color": TXT_LIGHT, "after": 0},
        ],
    )

    lit_cards = [
        ("Kroenke et al. (2009) & Lowe et al. (2010)", "Psychosomatics / J. Affective Disorders", "Validated ultra-brief PHQ-4 (PHQ-2 + GAD-2; cutoff >= 3) & severity bands (0-12).", ACCENT_CYAN),
        ("Kroenke et al. (2001) & College Validations", "JGIM PMC1495268 | PMC10513116 | PMC12221267", "PHQ-2/PHQ-9 & GAD-7 college reliability (alpha > 0.89), yet static English clinical forms.", ACCENT_TEAL),
        ("IJMR (2021) & BJPsych Int. (2024)", "PMC9210532 & PMC12022873", "70%-90% rural treatment gap & under-resourced campus counseling cells in India.", ACCENT_AMBER),
        ("Indian J. Psychiatry (2025) & Tele-MANAS", "PMC12468826 & MoHFW (14416)", "Care-cascade attrition framework urging stepped-care digital triage via Tele-MANAS.", ACCENT_CORAL),
        ("Chawla et al. (2002) & Breiman (2001)", "JAIR (SMOTE) & Machine Learning (RF)", "Minority oversampling inside CV folds + bagged tree ensembles for tabular surveys.", ACCENT_INDIGO),
        ("Chen & Guestrin (2016) & Lundberg (2017)", "KDD (XGBoost) & NeurIPS (SHAP)", "Regularized boosting with Shapley attribution for transparent healthcare risk factors.", ACCENT_EMERALD),
    ]
    for idx, (auth, jour, desc, col) in enumerate(lit_cards):
        row = idx // 3
        col_i = idx % 3
        lx = emu(0.5) + col_i * emu(4.18)
        ly = emu(3.38) + row * emu(1.78)
        s4.add_rect(
            lx, ly, emu(3.96), emu(1.58),
            fill=CARD_DARK, line=col, line_pt=1.1, radius=14000, animate=True,
            text_runs=[
                {"text": auth, "size": 12, "bold": True, "color": col, "after": 2},
                {"text": jour, "size": 9.8, "bold": True, "color": TXT_DIM, "after": 4},
                {"text": desc, "size": 10.8, "bold": False, "color": TXT_LIGHT, "after": 0},
            ],
        )
    s4.notes_text = "Walk through the verified bibliography foundation: PHQ-4 clinical cutoffs (Kroenke 2009, Lowe 2010), Indian rural and college mental health literature (PMC9210532, PMC12022873, PMC12468826), and ML/XAI methodology (SMOTE, Random Forest, XGBoost, SHAP)."
    slides.append(s4)

    # -------------------------------------------------------------------------
    # SLIDE 5: ZERO-LEAKAGE METHODOLOGY & PIPELINE
    # -------------------------------------------------------------------------
    s5 = SlideBuilder(5, BG_DARK, "push")
    s5.add_image("xai_triage.jpg", 0, 0, SLIDE_W, SLIDE_H, animate=False, alpha_pct=18)
    s5.add_nav_bar(2)
    s5.add_slide_header("03 / Research Methodology", "Leak-Free Data Science & Clinical Safety Architecture", "Fixing sparse multi-select explosion (91 -> 51 features) and CV oversampling leakage.")

    steps = [
        ("1. Survey (N=169)", "25-col zero-PII Google Form (170 rows, 1 blank dropped).", ACCENT_CYAN),
        ("2. PHQ-4 Target", "PHQ-2 + GAD-2 (Q19-Q22) -> Low / Mod / High. Dropped from X!", ACCENT_CORAL),
        ("3. 51 Predictors", "Exact Q13/Q16/Q18 multi-select split + fixed encodings (Q1-Q18).", ACCENT_EMERALD),
        ("4. SMOTE in CV", "StandardScaler + SMOTE inside 5-fold Stratified Pipeline.", ACCENT_AMBER),
        ("5. XAI & Triage", "SHAP explanations + Tele-MANAS deterministic safety override.", ACCENT_INDIGO),
    ]
    for i, (st_t, st_d, st_c) in enumerate(steps):
        sx = emu(0.5) + i * emu(2.50)
        s5.add_rect(
            sx, emu(1.88), emu(2.32), emu(1.75),
            fill=CARD_DARK, fill_alpha=94, line=st_c, line_pt=1.5, radius=16000, animate=True,
            text_runs=[
                {"text": st_t, "size": 13, "bold": True, "color": st_c, "after": 5},
                {"text": st_d, "size": 10.8, "bold": False, "color": TXT_LIGHT, "after": 0, "line_spc": 118},
            ],
        )

    s5.add_rect(
        emu(0.5), emu(3.92), emu(5.9), emu(2.95),
        fill=CARD_ALT, fill_alpha=94, line=ACCENT_CYAN, line_pt=1.2, radius=16000, animate=True,
        text_runs=[
            {"text": "PHQ-4 Ground-Truth Clinical Rubric (Kroenke et al., 2009)", "size": 13, "bold": True, "color": ACCENT_CYAN, "after": 6},
            {"text": "High Risk (Tier 2): PHQ-2 >= 3 OR GAD-2 >= 3  (N = 110, 65.09%)", "size": 11.5, "bold": True, "color": ACCENT_CORAL, "after": 4},
            {"text": "Moderate Risk (Tier 1): Not High Risk AND PHQ-4 Total >= 3  (N = 39, 23.08%)", "size": 11.5, "bold": True, "color": ACCENT_AMBER, "after": 4},
            {"text": "Low Risk (Tier 0): PHQ-4 Total <= 2  (N = 20, 11.83%)", "size": 11.5, "bold": True, "color": ACCENT_EMERALD, "after": 6},
            {"text": "Strict Leakage Guard: Q19-Q22, Timestamp, Consent & Q23 are excluded from X.", "size": 10.8, "color": TXT_MUTED, "after": 0},
        ],
    )
    s5.add_rect(
        emu(6.65), emu(3.92), emu(6.15), emu(2.95),
        fill=CARD_ALT, fill_alpha=94, line=ACCENT_TEAL, line_pt=1.2, radius=16000, animate=True,
        text_runs=[
            {"text": "Key Engineering Improvements Over Draft Notebook", "size": 13, "bold": True, "color": ACCENT_TEAL, "after": 6},
            {"text": "1. Replaced synthetic 250-row test file with real 170-row survey CSV (169 valid).", "size": 11, "color": TXT_LIGHT, "after": 4},
            {"text": "2. Replaced naive pd.get_dummies (91 sparse features) with 51 clean indicators.", "size": 11, "color": TXT_LIGHT, "after": 4},
            {"text": "3. Moved SMOTE inside imblearn Pipeline during 5-fold Stratified CV (0% leakage).", "size": 11, "color": TXT_LIGHT, "after": 4},
            {"text": "4. Note on Provenance: Includes organic student entries + n8n augmentation.", "size": 11, "color": TXT_MUTED, "after": 0},
        ],
    )
    s5.notes_text = "Emphasize zero target leakage (Q19-Q22 only used for y, never in X) and leakage-free SMOTE inside StratifiedKFold Pipeline."
    slides.append(s5)

    # -------------------------------------------------------------------------
    # SLIDE 6: EMPIRICAL SURVEY FINDINGS (FIG 1)
    # -------------------------------------------------------------------------
    s6 = SlideBuilder(6, BG_DARK, "wipe")
    s6.add_nav_bar(3)
    s6.add_slide_header("04 / Empirical Survey Findings", "Geographic & Psychometric Risk Distribution (N = 169)", "Distress spans all campuses, with Rural respondents showing the highest High-Risk share (72.5%).")

    s6.add_rect(
        emu(0.5), emu(1.82), emu(4.85), emu(2.40),
        fill=CARD_DARK, line=ACCENT_CYAN, line_pt=1.2, radius=16000, animate=True,
        text_runs=[
            {"text": "Cohort Breakdown (N = 169)", "size": 13, "bold": True, "color": ACCENT_CYAN, "after": 5},
            {"text": "Urban / Metro: 76 (44.97%)  |  51 High, 16 Mod, 9 Low", "size": 11, "color": TXT_LIGHT, "after": 4},
            {"text": "Rural / Taluka: 51 (30.18%)  |  37 High (72.5%), 7 Mod, 7 Low", "size": 11, "color": TXT_LIGHT, "after": 4},
            {"text": "Semi-Urban: 42 (24.85%)  |  22 High, 16 Mod, 4 Low", "size": 11, "color": TXT_LIGHT, "after": 4},
            {"text": "Academic Levels: 46.7% PG (MCA/MBA) | 53.3% UG", "size": 11, "color": TXT_MUTED, "after": 0},
        ],
    )
    s6.add_rect(
        emu(0.5), emu(4.42), emu(4.85), emu(2.55),
        fill=CARD_ALT, line=ACCENT_AMBER, line_pt=1.2, radius=16000, animate=True,
        text_runs=[
            {"text": "Mean Distress & Lifestyle Indicators", "size": 13, "bold": True, "color": ACCENT_AMBER, "after": 5},
            {"text": f"PHQ-2 Depression Mean: {st['phq2_mean']} / 6.0", "size": 11.2, "color": WHITE, "after": 3},
            {"text": f"GAD-2 Anxiety Mean: {st['gad2_mean']} / 6.0  |  PHQ-4: {st['phq4_mean']} / 12", "size": 11.2, "color": WHITE, "after": 3},
            {"text": f"Academic / Placement Pressure: {st['acad_pressure_mean']} / 10", "size": 11.2, "color": TXT_LIGHT, "after": 3},
            {"text": f"Financial Stress: {st['fin_stress_mean']} / 10  |  Sleep: {st['sleep_mean']} hrs/day", "size": 11.2, "color": TXT_LIGHT, "after": 0},
        ],
    )
    fw, fh = media_dims["fig1.png"]
    fx, fy, f_w, f_h = fit_box(fw, fh, emu(5.62), emu(1.88), emu(7.10), emu(5.00))
    s6.add_rect(emu(5.55), emu(1.82), emu(7.25), emu(5.15), fill=WHITE, line=ACCENT_CYAN, line_pt=1.5, radius=16000, animate=True)
    s6.add_image("fig1.png", fx, fy, f_w, f_h, animate=True)
    s6.notes_text = "Point to Figure 7.1 from Colab: 72.5% of Rural respondents screened High Risk, compared to 67.1% Urban and 52.4% Semi-Urban (55.03% non-metro sample overall)."
    slides.append(s6)

    # -------------------------------------------------------------------------
    # SLIDE 7: HELP-SEEKING BARRIERS & PLATFORM DEMAND (FIG 2)
    # -------------------------------------------------------------------------
    s7 = SlideBuilder(7, BG_DARK, "fade")
    s7.add_nav_bar(3)
    s7.add_slide_header("05 / Barrier & Feature Analysis", "Help-Seeking Barriers & Student Platform Preferences", "Stigma, parental disclosure fear, language disconnect, and lack of local counselors drive avoidance.")

    s7.add_rect(
        emu(0.5), emu(1.82), emu(4.95), emu(2.55),
        fill=CARD_DARK, line=ACCENT_CORAL, line_pt=1.2, radius=16000, animate=True,
        text_runs=[
            {"text": "Top Structural & Social Barriers (Q16)", "size": 13, "bold": True, "color": ACCENT_CORAL, "after": 5},
            {"text": "1. Social Stigma ('Log Kya Kahenge'): 37.87% (64/169)", "size": 11, "color": WHITE, "after": 3},
            {"text": "2. Fear of Parents / Faculty Knowing: 36.69% (62/169)", "size": 11, "color": WHITE, "after": 3},
            {"text": "3. Language Barrier (Formal English): 36.09% (61/169)", "size": 11, "color": WHITE, "after": 3},
            {"text": "4. No Local Counselors: 36.56% Non-Metro vs 26.32% Urban (+10.24 pp)", "size": 11, "color": ACCENT_AMBER, "after": 3},
            {"text": "5. High Therapy Cost & Doubt: 32.54% each", "size": 11, "color": TXT_MUTED, "after": 0},
        ],
    )
    s7.add_rect(
        emu(0.5), emu(4.52), emu(4.95), emu(2.45),
        fill=CARD_ALT, line=ACCENT_EMERALD, line_pt=1.2, radius=16000, animate=True,
        text_runs=[
            {"text": "Most Requested Digital Features (Q18)", "size": 13, "bold": True, "color": ACCENT_EMERALD, "after": 5},
            {"text": "100% Anonymous Self-Check (No login): 47.34% (80/169)", "size": 11, "color": WHITE, "after": 3},
            {"text": "Judgment-Free AI Chat Companion: 45.56% (77/169)", "size": 11, "color": TXT_LIGHT, "after": 3},
            {"text": "2-Min Exam Relaxation Audio/Exercises: 43.20% (73/169)", "size": 11, "color": TXT_LIGHT, "after": 3},
            {"text": "Marathi / Hindi / Hinglish Support: 41.42% (70/169)", "size": 11, "color": TXT_LIGHT, "after": 3},
            {"text": "One-Tap Tele-MANAS (37.28%) | Low-Data App (34.32%)", "size": 11, "color": TXT_MUTED, "after": 0},
        ],
    )
    fw2, fh2 = media_dims["fig2.png"]
    fx2, fy2, fw_2, fh_2 = fit_box(fw2, fh2, emu(5.72), emu(1.88), emu(7.00), emu(5.00))
    s7.add_rect(emu(5.65), emu(1.82), emu(7.15), emu(5.15), fill=WHITE, line=ACCENT_EMERALD, line_pt=1.5, radius=16000, animate=True)
    s7.add_image("fig2.png", fx2, fy2, fw_2, fh_2, animate=True)
    s7.notes_text = "Highlight the +10.24 percentage point gap in 'No Local Counselors nearby' (36.56% Rural/Semi-Urban vs. 26.32% Urban) and strong demand for login-free anonymity (47.34%) and vernacular support (41.42%)."
    slides.append(s7)

    # -------------------------------------------------------------------------
    # SLIDE 8: ML MODEL BENCHMARKING & CONFUSION MATRIX (FIG 3 & FIG 4)
    # -------------------------------------------------------------------------
    s8 = SlideBuilder(8, BG_DARK, "cover")
    s8.add_nav_bar(4)
    s8.add_slide_header("06 / Machine Learning Benchmark", "Supervised Classifier Comparison & Confusion Matrix", "Strict zero-leakage evaluation on 51 non-clinical predictors (n_train = 135, n_test = 34).")

    # Benchmark Matrix Card
    def fmt_ml_row(label: str, mname: str) -> str:
        c = cv_b[mname]
        t = te_b[mname]
        c_acc = c.get("CV Acc", c.get("cv_accuracy_mean", 0.0))
        c_wf1 = c.get("CV F1-Weighted", c.get("cv_f1_weighted_mean", 0.0))
        t_acc = t.get("Test Acc", t.get("test_accuracy", 0.0))
        t_auc = t.get("Test ROC-AUC", t.get("test_roc_auc_ovr_weighted", 0.0))
        return f"{label}  CV Acc: {c_acc:.4f} | CV W-F1: {c_wf1:.4f} | Test Acc: {t_acc:.4f} | AUC: {t_auc:.4f}"

    rows_ml = [
        fmt_ml_row("Logistic Regression    ", "Logistic Regression"),
        fmt_ml_row("SVM (RBF Kernel)       ", "SVM (RBF Kernel)"),
        fmt_ml_row("Random Forest (Winner) ", "Random Forest"),
        fmt_ml_row("XGBoost (Baseline)     ", "XGBoost"),
        f"Tuned XGBoost (Grid)    Test Acc: {tx['test_accuracy']:.4f} | Test W-F1: {tx['test_f1_weighted']:.4f} | OvR AUC: {tx['test_roc_auc_ovr_weighted']:.4f} | High-Risk Recall: 90.91%",
    ]
    s8.add_rect(
        emu(0.5), emu(1.80), emu(12.3), emu(1.92),
        fill=CARD_DARK, line=ACCENT_CYAN, line_pt=1.3, radius=14000, animate=True,
        text_runs=[
            {"text": "5-Fold Stratified CV (SMOTE Inside Folds) & Held-Out Test Summary", "size": 12.5, "bold": True, "color": ACCENT_CYAN, "after": 5},
            {"text": rows_ml[0], "size": 10.5, "color": TXT_MUTED, "after": 2},
            {"text": rows_ml[1], "size": 10.5, "color": TXT_MUTED, "after": 2},
            {"text": rows_ml[2], "size": 10.8, "bold": True, "color": ACCENT_EMERALD, "after": 2},
            {"text": rows_ml[3], "size": 10.5, "color": TXT_MUTED, "after": 2},
            {"text": rows_ml[4], "size": 10.8, "bold": True, "color": ACCENT_AMBER, "after": 0},
        ],
    )

    fw3, fh3 = media_dims["fig3.png"]
    fx3, fy3, fw_3, fh_3 = fit_box(fw3, fh3, emu(0.55), emu(3.92), emu(6.00), emu(3.05))
    s8.add_rect(emu(0.50), emu(3.88), emu(6.10), emu(3.15), fill=WHITE, line=ACCENT_CYAN, line_pt=1.2, radius=14000, animate=True)
    s8.add_image("fig3.png", fx3, fy3, fw_3, fh_3, animate=True)

    fw4, fh4 = media_dims["fig4.png"]
    fx4, fy4, fw_4, fh_4 = fit_box(fw4, fh4, emu(6.80), emu(3.92), emu(5.95), emu(3.05))
    s8.add_rect(emu(6.75), emu(3.88), emu(6.05), emu(3.15), fill=WHITE, line=ACCENT_AMBER, line_pt=1.2, radius=14000, animate=True)
    s8.add_image("fig4.png", fx4, fy4, fw_4, fh_4, animate=True)
    s8.notes_text = "Explain honestly why non-clinical accuracy is 70.59% (RF) and AUC is 0.6381 (Tuned XGBoost, catching 20 of 22 High-Risk students at 90.91% recall): without leaking PHQ-4 items, pure lifestyle/barrier predictors show moderate signal, motivating our hybrid safety override."
    slides.append(s8)

    # -------------------------------------------------------------------------
    # SLIDE 9: SHAP EXPLAINABILITY (FIG 5)
    # -------------------------------------------------------------------------
    s9 = SlideBuilder(9, BG_DARK, "fade")
    s9.add_nav_bar(4)
    s9.add_slide_header("07 / Explainable AI (SHAP)", "Top Non-Clinical Drivers of High Mental Health Risk", "TreeExplainer Shapley attribution reveals which lifestyle and barrier signals drive risk predictions.")

    shap_top = metrics["top_shap_high_risk_features"][:8]
    shap_runs = [{"text": "Top 8 Mean |SHAP| Predictors (Class 2: High Risk)", "size": 12.5, "bold": True, "color": ACCENT_TEAL, "after": 6}]
    for r_i, item in enumerate(shap_top, 1):
        shap_runs.append({"text": f"#{r_i}  {item['feature']}: {item['mean_abs_shap']:.4f}", "size": 11.2, "bold": r_i <= 3, "color": WHITE if r_i <= 3 else TXT_LIGHT, "after": 3})
    s9.add_rect(emu(0.5), emu(1.82), emu(5.15), emu(3.55), fill=CARD_DARK, line=ACCENT_TEAL, line_pt=1.3, radius=16000, animate=True, text_runs=shap_runs)

    s9.add_rect(
        emu(0.5), emu(5.52), emu(5.15), emu(1.45),
        fill=CARD_ALT, line=ACCENT_CYAN, line_pt=1.1, radius=14000, animate=True,
        text_runs=[
            {"text": "Actionable XAI Interpretation", "size": 11.5, "bold": True, "color": ACCENT_CYAN, "after": 3},
            {"text": "Physical exercise frequency (Q8), language barrier (Q16), lightweight app need (Q18), stigma, and financial stress dominate predictions, directly informing personalized tips.", "size": 10.5, "color": TXT_MUTED, "after": 0},
        ],
    )

    fw5, fh5 = media_dims["fig5.png"]
    fx5, fy5, fw_5, fh_5 = fit_box(fw5, fh5, emu(5.90), emu(1.88), emu(6.85), emu(5.00))
    s9.add_rect(emu(5.85), emu(1.82), emu(6.95), emu(5.15), fill=WHITE, line=ACCENT_TEAL, line_pt=1.5, radius=16000, animate=True)
    s9.add_image("fig5.png", fx5, fy5, fw_5, fh_5, animate=True)
    s9.notes_text = "Walk through the SHAP beeswarm plot (Figure 7.5): low exercise days (blue dots on the right) push positively toward High Risk, while language barriers and stigma also positively contribute."
    slides.append(s9)

    # -------------------------------------------------------------------------
    # SLIDE 10: MULTILINGUAL PROTOTYPE & SAFETY ARCHITECTURE
    # -------------------------------------------------------------------------
    s10 = SlideBuilder(10, BG_DARK, "push")
    s10.add_image("hero_cover.jpg", 0, 0, SLIDE_W, SLIDE_H, animate=False, alpha_pct=15)
    s10.add_nav_bar(5)
    s10.add_slide_header("08 / Live Prototype", "Multilingual Streamlit App & Bidirectional Safety Guardrails", "Dockerized zero-PII screening prototype (`app/app.py`) running on http://localhost:8501.")

    demo_cards = [
        ("Full EN / MR / HI Localization", "All 18 questions (Q1-Q18), dropdown/slider options, sleep units, risk banners, and tips translate dynamically via format_func without altering model keys.", ACCENT_CYAN),
        ("Bidirectional Hybrid Triage", "Combines Random Forest (`best_pipeline.pkl`) with protective Low-Risk calibration (preventing 65% base-rate false alarms) and acute crisis escalation.", ACCENT_EMERALD),
        ("Animated Result & Breathing UX", "Native st.html() renders fade-slide cards, animated probability bars, tailored lifestyle micro-actions, and a guided 4-7-8 calming breath animation.", ACCENT_AMBER),
        ("One-Tap Indian Helplines", "High-Risk and Safety Override states surface clickable tel: cards for Tele-MANAS (14416 / 1800-891-4416), Vandrevala (+91 9999 666 555), and iCall (9152987821).", ACCENT_CORAL),
    ]
    for idx, (dt, dd, dc) in enumerate(demo_cards):
        row = idx // 2
        col_i = idx % 2
        dx = emu(0.5) + col_i * emu(6.28)
        dy = emu(1.85) + row * emu(1.92)
        s10.add_rect(
            dx, dy, emu(6.02), emu(1.72),
            fill=CARD_DARK, fill_alpha=93, line=dc, line_pt=1.4, radius=16000, animate=True,
            text_runs=[
                {"text": dt, "size": 14, "bold": True, "color": dc, "after": 6},
                {"text": dd, "size": 11.5, "color": TXT_LIGHT, "after": 0, "line_spc": 122},
            ],
        )

    s10.add_rect(
        emu(0.5), emu(5.78), emu(12.3), emu(1.10),
        fill=CARD_ALT, fill_alpha=95, line=ACCENT_TEAL, line_pt=1.2, radius=14000, animate=True,
        text_runs=[
            {"text": "Zero-PII & Reproducibility Stack", "size": 12, "bold": True, "color": ACCENT_TEAL, "after": 3},
            {"text": "Python 3.12 Docker Container | Zero Names/Emails/Phones Stored | Shared 51-Feature Encoder (model/feature_engineering.py)", "size": 11.5, "color": WHITE, "after": 0},
        ],
    )
    s10.notes_text = "Describe how the live demo solved the 65% High-Risk class-imbalance skew via bidirectional hybrid guardrails, and verified Marathi, Hindi, and English rendering end-to-end in Chrome."
    slides.append(s10)

    # -------------------------------------------------------------------------
    # SLIDE 11: TESTING & HYPOTHESIS TESTING
    # -------------------------------------------------------------------------
    s11 = SlideBuilder(11, BG_DARK, "wipe")
    s11.add_nav_bar(6)
    s11.add_slide_header("09 / Testing & Statistical Inference", "Automated Prototype Verification & Chi-Square Hypothesis Tests", "Combining rigorous software/Chrome QA with transparent non-parametric statistical inference.")

    s11.add_rect(
        emu(0.5), emu(1.82), emu(5.85), emu(5.10),
        fill=CARD_DARK, line=ACCENT_EMERALD, line_pt=1.3, radius=16000, animate=True,
        text_runs=[
            {"text": "Software, ML & Live Chrome QA (All Passed)", "size": 13.5, "bold": True, "color": ACCENT_EMERALD, "after": 8},
            {"text": "1. Zero-Leakage Schema Check: 51 columns verified; zero Q19-Q23 items in X.", "size": 11, "color": WHITE, "after": 5},
            {"text": "2. Docker Unit Suite: 7/7 tests passed (Low=0, Mod=1, High=2, translations).", "size": 11, "color": WHITE, "after": 5},
            {"text": "3. Headless Streamlit AppTest: Verified English -> Marathi -> Submit cleanly.", "size": 11, "color": WHITE, "after": 5},
            {"text": "4. Live Chrome QA (103 HTTP 200/304): Zero JS errors, clean st.html() cards.", "size": 11, "color": WHITE, "after": 5},
            {"text": "5. OOXML Report & Parity Checks: 12 chapters, 11 tables, 5 Colab charts verified.", "size": 11, "color": TXT_MUTED, "after": 0},
        ],
    )
    s11.add_rect(
        emu(6.55), emu(1.82), emu(6.25), emu(5.10),
        fill=CARD_ALT, line=ACCENT_INDIGO, line_pt=1.3, radius=16000, animate=True,
        text_runs=[
            {"text": "Statistical Hypothesis Testing (N = 169, alpha = 0.05)", "size": 13.5, "bold": True, "color": ACCENT_INDIGO, "after": 8},
            {"text": f"Region (3-tier) vs. PHQ-4 Risk: chi2 = {tests['geo_vs_risk_chi2']['chi2']}, p = {tests['geo_vs_risk_chi2']['p_value']} (V = {tests['geo_vs_risk_chi2']['cramers_v']})", "size": 11, "color": WHITE, "after": 5},
            {"text": f"Region vs. PHQ-4 Total (Kruskal-Wallis): H = {tests['geo_kruskal_phq4']['H']}, p = {tests['geo_kruskal_phq4']['p_value']}", "size": 11, "color": WHITE, "after": 5},
            {"text": f"Non-Metro vs. Counselor Access: chi2 = {tests['non_metro_vs_counselor_access']['chi2']}, p = {tests['non_metro_vs_counselor_access']['p_value']}", "size": 11, "color": WHITE, "after": 5},
            {"text": f"No Local Counselors Barrier: chi2 = {tests['barrier_tests']['Barrier_NoLocalCounselor']['chi2']}, p = {tests['barrier_tests']['Barrier_NoLocalCounselor']['p_value']} (36.6% vs 26.3%)", "size": 11, "color": ACCENT_AMBER, "after": 8},
            {"text": "Honest Interpretation: At N=169, p > 0.05 shows psychological distress (88.2% Mod+High) & stigma (37.9%) cut across BOTH non-metro and urban campuses.", "size": 10.8, "color": TXT_MUTED, "after": 0},
        ],
    )
    s11.notes_text = "Examiners appreciate scientific honesty: explain that p > 0.05 at N=169 shows distress and stigma are widespread across metro and non-metro colleges alike, while non-metro students report a +10.24% descriptive gap in local counselor availability."
    slides.append(s11)

    # -------------------------------------------------------------------------
    # SLIDE 12: CONCLUSION, IMPLICATIONS & FUTURE SCOPE
    # -------------------------------------------------------------------------
    s12 = SlideBuilder(12, BG_DARK, "fade")
    s12.add_image("hero_cover.jpg", 0, 0, SLIDE_W, SLIDE_H, animate=False, alpha_pct=28)
    s12.add_nav_bar(7)
    s12.add_slide_header("10 / Conclusion & Impact", "Key Takeaways, Sector Impact & Future Scope", "Transforming reactive campus crisis response into anonymous, vernacular early screening.")

    pillars = [
        ("Empirical Conclusion", "81.07% prefer regional/Hinglish tools, 60.95% lack clear campus counseling, and 65.09% screened High Risk on PHQ-4 (Rural 72.5%).", ACCENT_CYAN),
        ("Sector Impact", "Zero-PII kiosks bridge rural college gaps at near-zero cost while routing urgent cases directly to India's Tele-MANAS (14416).", ACCENT_EMERALD),
        ("Future Roadmap", "Scale to N >= 1,000 organic multi-university responses, package offline Marathi/Hindi PWA audio modules, & validate longitudinal PHQ-4.", ACCENT_AMBER),
    ]
    for i, (pt, pd_txt, pc) in enumerate(pillars):
        px = emu(0.5) + i * emu(4.18)
        s12.add_rect(
            px, emu(1.85), emu(3.96), emu(2.75),
            fill=CARD_DARK, fill_alpha=93, line=pc, line_pt=1.5, radius=16000, animate=True,
            text_runs=[
                {"text": pt, "size": 14, "bold": True, "color": pc, "after": 6},
                {"text": pd_txt, "size": 11.5, "color": TXT_LIGHT, "after": 0, "line_spc": 122},
            ],
        )

    s12.add_rect(
        emu(0.5), emu(4.92), emu(8.6), emu(1.88),
        fill=CARD_ALT, fill_alpha=94, line=ACCENT_TEAL, line_pt=1.3, radius=16000, animate=True,
        text_runs=[
            {"text": "Thank You!  Questions & Live Demo", "size": 22, "bold": True, "color": WHITE, "after": 4},
            {"text": "Shreyash Bhosale (2018173)  |  Harsh Kadam (2018163)  |  Namira Mulla (2018165)", "size": 12, "bold": True, "color": ACCENT_CYAN, "after": 3},
            {"text": "Guide: Dr. Ruchi Gupta  |  GitHub: github.com/dev-shreyash/ML_Reasearch  |  Live App: localhost:8501", "size": 11, "color": TXT_MUTED, "after": 0},
        ],
    )
    s12.add_rect(
        emu(9.35), emu(5.32), emu(3.45), emu(0.95),
        fill=ACCENT_CYAN, line=WHITE, line_pt=1.0, radius=45000, valign="ctr", jump_slide=2, animate=True,
        text_runs=[{"text": "<- Back to Navigator Hub", "size": 13, "bold": True, "color": BG_DARK, "align": "ctr", "after": 0}],
    )
    s12.notes_text = "Summarize empirical findings, sector-wide impact with Tele-MANAS, and future scaling to N>=1000 organic students. Invite questions and use 'Back to Navigator Hub' to jump to any slide requested by examiners."
    slides.append(s12)

    # Assemble complete OOXML .pptx archive
    parts = static_package_parts(len(slides), media_files)
    for sb in slides:
        parts[f"ppt/slides/slide{sb.slide_num}.xml"] = sb.render_slide_xml()
        parts[f"ppt/slides/_rels/slide{sb.slide_num}.xml.rels"] = sb.render_rels_xml()
        parts[f"ppt/notesSlides/notesSlide{sb.slide_num}.xml"] = sb.render_notes_xml()
        parts[f"ppt/notesSlides/_rels/notesSlide{sb.slide_num}.xml.rels"] = (
            f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{REL_NS}">'
            f'<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/notesMaster" Target="../notesMasters/notesMaster1.xml"/>'
            f'<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/slide" Target="../slides/slide{sb.slide_num}.xml"/>'
            f'</Relationships>'
        ).encode("utf-8")

    out_pptx = root_dir / "docs" / "MCA_Research_Presentation.pptx"
    with zipfile.ZipFile(out_pptx, "w", zipfile.ZIP_DEFLATED) as zout:
        for name, data in parts.items():
            zout.writestr(name, data)
    print(f"Generated {out_pptx} ({out_pptx.stat().st_size} bytes, {len(slides)} slides)")


if __name__ == "__main__":
    build_deck(Path(__file__).resolve().parents[1])
