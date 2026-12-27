#!/usr/bin/env python3
"""
Generate a polished, executive Khmer DOCX from brainstorm/business-plan-v2-km.md.
Ensures complete fidelity to the markdown source and proper OOXML Complex Script
(w:cs, w:szCs, w:bCs, w:iCs) handling for crisp Khmer typography in Word & LibreOffice.
"""

import os
import re
from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, Mm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml import OxmlElement, parse_xml
from docx.oxml.ns import qn, nsdecls

# Paths (portable, relative to repository root)
SCRIPT_DIR = Path(__file__).resolve().parent
REPO_DIR = SCRIPT_DIR.parent
MD_PATH = REPO_DIR / "brainstorm" / "business-plan-v2-km.md"
OUT_DOCX = REPO_DIR / "brainstorm" / "business-plan-v2-km.docx"
ORG_CHART_PNG = SCRIPT_DIR / "assets" / "org_chart.png"

# Brand Palette (Charcoal Grill & Traditional Teuk Kapi Executive Theme)
HEX_PRIMARY = "7A1F1F"      # Deep Culinary Burgundy
HEX_DARK = "262220"         # Rich Charcoal
HEX_SUBDARK = "3D3530"      # Warm Dark Gray
HEX_GOLD = "C47D1A"         # Warm Amber/Gold Accent
HEX_CREAM = "FAF6F0"        # Subtle Warm Ivory Fill
HEX_SAND = "F2E6D8"         # Highlight / Total Row Fill
HEX_BORDER = "DDD3C8"       # Soft Warm Gray Border
HEX_MUTED = "6B625C"        # Muted Gray (Headers/Footers/Captions)
HEX_GREEN = "1E6B3A"        # Positive Profit / Strengths
HEX_AMBER = "B86B14"        # Weaknesses Header
HEX_BLUE = "1D5B79"         # Opportunities Header
HEX_CRIMSON = "8B2635"      # Threats Header
HEX_LINK = "7A1F1F"         # Hyperlink Color

RGB_PRIMARY = RGBColor(0x7A, 0x1F, 0x1F)
RGB_DARK = RGBColor(0x26, 0x22, 0x20)
RGB_SUBDARK = RGBColor(0x3D, 0x35, 0x30)
RGB_GOLD = RGBColor(0xC4, 0x7D, 0x1A)
RGB_MUTED = RGBColor(0x6B, 0x62, 0x5C)
RGB_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
RGB_GREEN = RGBColor(0x1E, 0x6B, 0x3A)
RGB_CODE = RGBColor(0x6E, 0x20, 0x18)

FONT_LATIN = "Noto Sans"
FONT_KHMER = "Noto Sans Khmer"
FONT_KHMER_DISPLAY = "Khmer OS Muol Light"

USABLE_WIDTH_MM = 170.0  # A4 (210mm) - 20mm left - 20mm right


# ---------------------------------------------------------------------------
# Low-level OOXML helpers (Khmer Complex Script safe)
# ---------------------------------------------------------------------------
def set_run_fonts(
    run,
    size_pt: float,
    bold: bool = False,
    italic: bool = False,
    color: RGBColor = RGB_DARK,
    latin_font: str = FONT_LATIN,
    khmer_font: str = FONT_KHMER,
    underline: bool = False,
):
    """Apply both Latin and Complex Script (Khmer) font properties cleanly."""
    run.font.name = latin_font
    run.font.size = Pt(size_pt)
    run.bold = bold
    run.italic = italic
    run.underline = underline
    if color is not None:
        run.font.color.rgb = color

    rPr = run._r.get_or_add_rPr()

    # rFonts: set ascii, hAnsi, cs, eastAsia
    for old in rPr.findall(qn("w:rFonts")):
        rPr.remove(old)
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), latin_font)
    rFonts.set(qn("w:hAnsi"), latin_font)
    rFonts.set(qn("w:cs"), khmer_font)
    rFonts.set(qn("w:eastAsia"), khmer_font)
    rPr.insert(0, rFonts)

    # szCs (half-points) to match sz
    half_pts = str(int(round(size_pt * 2)))
    for tag in ("w:sz", "w:szCs"):
        for old in rPr.findall(qn(tag)):
            rPr.remove(old)
        el = OxmlElement(tag)
        el.set(qn("w:val"), half_pts)
        rPr.append(el)

    # Complex script bold & italic
    for tag in ("w:bCs", "w:iCs"):
        for old in rPr.findall(qn(tag)):
            rPr.remove(old)
    if bold:
        bCs = OxmlElement("w:bCs")
        bCs.set(qn("w:val"), "1")
        rPr.append(bCs)
    if italic:
        iCs = OxmlElement("w:iCs")
        iCs.set(qn("w:val"), "1")
        rPr.append(iCs)


def set_para_spacing(
    p,
    before_pt: float = 0,
    after_pt: float = 4,
    line_multiple: float = 1.38,
    keep_with_next: bool = False,
    keep_together: bool = False,
    align=None,
    left_indent_mm: float = 0,
    first_line_indent_mm: float = 0,
):
    pf = p.paragraph_format
    pf.space_before = Pt(before_pt)
    pf.space_after = Pt(after_pt)
    pf.line_spacing_rule = WD_LINE_SPACING.MULTIPLE
    pf.line_spacing = line_multiple
    pf.keep_with_next = keep_with_next
    pf.keep_together = keep_together
    if align is not None:
        p.alignment = align
    if left_indent_mm:
        pf.left_indent = Mm(left_indent_mm)
    if first_line_indent_mm:
        pf.first_line_indent = Mm(first_line_indent_mm)


def set_para_border(p, bottom=None, left=None, top=None, shading_hex=None):
    pPr = p._p.get_or_add_pPr()
    if any([bottom, left, top]):
        pBdr = OxmlElement("w:pBdr")
        for side, spec in (("top", top), ("left", left), ("bottom", bottom)):
            if spec:
                color, sz, space = spec
                el = OxmlElement(f"w:{side}")
                el.set(qn("w:val"), "single")
                el.set(qn("w:sz"), str(sz))
                el.set(qn("w:space"), str(space))
                el.set(qn("w:color"), color)
                pBdr.append(el)
        pPr.append(pBdr)
    if shading_hex:
        shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{shading_hex}"/>')
        pPr.append(shd)


def set_cell_shading(cell, fill_hex: str):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:shd")):
        tcPr.remove(old)
    shd = parse_xml(f'<w:shd {nsdecls("w")} w:fill="{fill_hex}"/>')
    tcPr.append(shd)


def set_cell_margins(cell, top=90, bottom=90, left=110, right=110):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcMar")):
        tcPr.remove(old)
    tcMar = OxmlElement("w:tcMar")
    for side, val in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        el.set(qn("w:w"), str(val))
        el.set(qn("w:type"), "dxa")
        tcMar.append(el)
    tcPr.append(tcMar)


def set_cell_borders(cell, top=None, bottom=None, left=None, right=None):
    tcPr = cell._tc.get_or_add_tcPr()
    for old in tcPr.findall(qn("w:tcBorders")):
        tcPr.remove(old)
    tcBorders = OxmlElement("w:tcBorders")
    for side, spec in (("top", top), ("bottom", bottom), ("left", left), ("right", right)):
        el = OxmlElement(f"w:{side}")
        if spec is None:
            el.set(qn("w:val"), "none")
        else:
            val, sz, color = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        tcBorders.append(el)
    tcPr.append(tcBorders)


def set_table_borders(table, outer_color=HEX_BORDER, inner_h_color=HEX_BORDER, inner_v_color=None):
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblBorders")):
        tblPr.remove(old)
    tblBorders = OxmlElement("w:tblBorders")
    specs = {
        "top": ("single", 6, outer_color) if outer_color else None,
        "bottom": ("single", 8, HEX_PRIMARY) if outer_color else None,
        "left": ("none", 0, "auto"),
        "right": ("none", 0, "auto"),
        "insideH": ("single", 4, inner_h_color) if inner_h_color else None,
        "insideV": ("single", 4, inner_v_color) if inner_v_color else ("none", 0, "auto"),
    }
    for side, spec in specs.items():
        el = OxmlElement(f"w:{side}")
        if spec is None:
            el.set(qn("w:val"), "none")
        else:
            val, sz, color = spec
            el.set(qn("w:val"), val)
            el.set(qn("w:sz"), str(sz))
            el.set(qn("w:space"), "0")
            el.set(qn("w:color"), color)
        tblBorders.append(el)
    tblPr.append(tblBorders)


def set_table_fixed_widths(table, widths_mm):
    """Set exact OOXML table width, tblGrid, and cell widths."""
    total_dxa = int(round(sum(widths_mm) * 56.6929))
    tblPr = table._tbl.tblPr
    for old in tblPr.findall(qn("w:tblW")):
        tblPr.remove(old)
    tblW = OxmlElement("w:tblW")
    tblW.set(qn("w:w"), str(total_dxa))
    tblW.set(qn("w:type"), "dxa")
    tblPr.append(tblW)

    for old in tblPr.findall(qn("w:tblLayout")):
        tblPr.remove(old)
    tblLayout = OxmlElement("w:tblLayout")
    tblLayout.set(qn("w:type"), "fixed")
    tblPr.append(tblLayout)

    # Set tblGrid
    tblGrid = table._tbl.tblGrid
    if tblGrid is not None:
        table._tbl.remove(tblGrid)
    tblGrid = OxmlElement("w:tblGrid")
    col_dxas = [int(round(w * 56.6929)) for w in widths_mm]
    for dxa in col_dxas:
        gridCol = OxmlElement("w:gridCol")
        gridCol.set(qn("w:w"), str(dxa))
        tblGrid.append(gridCol)
    tblPr.addnext(tblGrid)

    for row in table.rows:
        for idx, cell in enumerate(row.cells):
            if idx < len(col_dxas):
                tcPr = cell._tc.get_or_add_tcPr()
                for old in tcPr.findall(qn("w:tcW")):
                    tcPr.remove(old)
                tcW = OxmlElement("w:tcW")
                tcW.set(qn("w:w"), str(col_dxas[idx]))
                tcW.set(qn("w:type"), "dxa")
                tcPr.append(tcW)


def set_row_cant_split(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:cantSplit"))


def set_row_header(row):
    trPr = row._tr.get_or_add_trPr()
    trPr.append(OxmlElement("w:tblHeader"))


def add_hyperlink(paragraph, text: str, url: str, size_pt: float = 9.5, bold: bool = False):
    """Add a clickable hyperlink to a paragraph with proper Khmer/Latin fonts."""
    part = paragraph.part
    r_id = part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), r_id)

    new_run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_LATIN)
    rFonts.set(qn("w:hAnsi"), FONT_LATIN)
    rFonts.set(qn("w:cs"), FONT_KHMER)
    rFonts.set(qn("w:eastAsia"), FONT_KHMER)
    rPr.append(rFonts)

    color = OxmlElement("w:color")
    color.set(qn("w:val"), HEX_LINK)
    rPr.append(color)

    u = OxmlElement("w:u")
    u.set(qn("w:val"), "single")
    rPr.append(u)

    half_pts = str(int(round(size_pt * 2)))
    for tag in ("w:sz", "w:szCs"):
        el = OxmlElement(tag)
        el.set(qn("w:val"), half_pts)
        rPr.append(el)

    if bold:
        for tag in ("w:b", "w:bCs"):
            el = OxmlElement(tag)
            el.set(qn("w:val"), "1")
            rPr.append(el)

    new_run.append(rPr)
    t = OxmlElement("w:t")
    t.text = text
    new_run.append(t)
    hyperlink.append(new_run)
    paragraph._p.append(hyperlink)


def add_page_number_fields(paragraph, size_pt: float = 8.5):
    """Append 'ទំព័រ [PAGE] / [NUMPAGES]' fields to a footer paragraph."""
    r1 = paragraph.add_run("ទំព័រ ")
    set_run_fonts(r1, size_pt=size_pt, color=RGB_MUTED)

    def _add_field(field_name: str):
        r_begin = paragraph.add_run()
        set_run_fonts(r_begin, size_pt=size_pt, bold=True, color=RGB_PRIMARY)
        fld_begin = OxmlElement("w:fldChar")
        fld_begin.set(qn("w:fldCharType"), "begin")
        r_begin._r.append(fld_begin)

        r_instr = paragraph.add_run()
        set_run_fonts(r_instr, size_pt=size_pt, bold=True, color=RGB_PRIMARY)
        instr = OxmlElement("w:instrText")
        instr.set(qn("xml:space"), "preserve")
        instr.text = f" {field_name} "
        r_instr._r.append(instr)

        r_sep = paragraph.add_run()
        set_run_fonts(r_sep, size_pt=size_pt, bold=True, color=RGB_PRIMARY)
        fld_sep = OxmlElement("w:fldChar")
        fld_sep.set(qn("w:fldCharType"), "separate")
        r_sep._r.append(fld_sep)

        r_end = paragraph.add_run()
        set_run_fonts(r_end, size_pt=size_pt, bold=True, color=RGB_PRIMARY)
        fld_end = OxmlElement("w:fldChar")
        fld_end.set(qn("w:fldCharType"), "end")
        r_end._r.append(fld_end)

    _add_field("PAGE")
    r_mid = paragraph.add_run(" / ")
    set_run_fonts(r_mid, size_pt=size_pt, color=RGB_MUTED)
    _add_field("NUMPAGES")


# ---------------------------------------------------------------------------
# Inline Markdown Parser (**bold**, *italic*, `code`, [label](url))
# ---------------------------------------------------------------------------
INLINE_PATTERN = re.compile(
    r"(\[([^\]]+)\]\(([^)]+)\)"  # link
    r"|\*\*(.+?)\*\*"             # bold
    r"|\*(.+?)\*"                 # italic
    r"|`([^`]+)`)"                # inline code
)


def add_rich_runs(
    p,
    text: str,
    size_pt: float = 10.0,
    base_bold: bool = False,
    base_italic: bool = False,
    base_color: RGBColor = RGB_DARK,
    code_color: RGBColor = RGB_CODE,
    highlight_profit: bool = False,
):
    """Recursively render inline markdown formatting into styled OOXML runs."""
    pos = 0
    for m in INLINE_PATTERN.finditer(text):
        if m.start() > pos:
            plain = text[pos : m.start()]
            run = p.add_run(plain)
            c = RGB_GREEN if (highlight_profit and plain.strip().startswith("+$")) else base_color
            set_run_fonts(run, size_pt=size_pt, bold=base_bold, italic=base_italic, color=c)

        if m.group(2) is not None:  # [label](url)
            add_hyperlink(p, m.group(2), m.group(3), size_pt=size_pt, bold=base_bold)
        elif m.group(4) is not None:  # **bold**
            add_rich_runs(
                p,
                m.group(4),
                size_pt=size_pt,
                base_bold=True,
                base_italic=base_italic,
                base_color=base_color,
                code_color=code_color,
                highlight_profit=highlight_profit,
            )
        elif m.group(5) is not None:  # *italic*
            add_rich_runs(
                p,
                m.group(5),
                size_pt=size_pt,
                base_bold=base_bold,
                base_italic=True,
                base_color=RGB_MUTED if base_color == RGB_DARK and not base_bold else base_color,
                code_color=code_color,
                highlight_profit=highlight_profit,
            )
        elif m.group(6) is not None:  # `code`
            code_txt = m.group(6)
            run = p.add_run(code_txt)
            c = RGB_GREEN if (highlight_profit and code_txt.strip().startswith("+$")) else code_color
            set_run_fonts(
                run,
                size_pt=size_pt,
                bold=True if base_bold else True,
                italic=base_italic,
                color=c,
            )
        pos = m.end()

    if pos < len(text):
        tail = text[pos:]
        run = p.add_run(tail)
        c = RGB_GREEN if (highlight_profit and tail.strip().startswith("+$")) else base_color
        set_run_fonts(run, size_pt=size_pt, bold=base_bold, italic=base_italic, color=c)


# ---------------------------------------------------------------------------
# Document Sections & Styled Components
# ---------------------------------------------------------------------------
def configure_document(doc: Document):
    # A4 page setup with 20mm margins
    section = doc.sections[0]
    section.page_width = Mm(210)
    section.page_height = Mm(297)
    section.top_margin = Mm(20)
    section.bottom_margin = Mm(20)
    section.left_margin = Mm(20)
    section.right_margin = Mm(20)
    section.header_distance = Mm(10)
    section.footer_distance = Mm(10)
    section.different_first_page_header_footer = True

    # Base Normal style
    normal = doc.styles["Normal"]
    normal.font.name = FONT_LATIN
    normal.font.size = Pt(10)
    normal.font.color.rgb = RGB_DARK
    rPr = normal.element.get_or_add_rPr()
    for old in rPr.findall(qn("w:rFonts")):
        rPr.remove(old)
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), FONT_LATIN)
    rFonts.set(qn("w:hAnsi"), FONT_LATIN)
    rFonts.set(qn("w:cs"), FONT_KHMER)
    rFonts.set(qn("w:eastAsia"), FONT_KHMER)
    rPr.insert(0, rFonts)

    # Running Header (pages 2+)
    header = section.header
    hp = header.paragraphs[0]
    set_para_spacing(hp, before_pt=0, after_pt=4, line_multiple=1.15, align=WD_ALIGN_PARAGRAPH.RIGHT)
    set_para_border(hp, bottom=(HEX_GOLD, 6, 4))
    hr = hp.add_run("ផែនការអាជីវកម្ម — ហាង «សាច់អាំង ទឹកកាពិ» (កំណែ v2 — 2027)")
    set_run_fonts(hr, size_pt=8.5, italic=False, color=RGB_MUTED)

    # Running Footer (pages 2+) — 2-col borderless table for clean left/right alignment
    footer = section.footer
    fp_empty = footer.paragraphs[0]
    fp_empty.paragraph_format.space_before = Pt(0)
    fp_empty.paragraph_format.space_after = Pt(0)
    ftbl = footer.add_table(rows=1, cols=2, width=Mm(USABLE_WIDTH_MM))
    ftbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(ftbl, [130.0, 40.0])
    set_table_borders(ftbl, outer_color=None, inner_h_color=None, inner_v_color=None)
    for cell in ftbl.rows[0].cells:
        set_cell_margins(cell, top=60, bottom=0, left=0, right=0)
        set_cell_borders(cell, top=("single", 4, HEX_BORDER))

    flp = ftbl.rows[0].cells[0].paragraphs[0]
    set_para_spacing(flp, before_pt=0, after_pt=0, line_multiple=1.15, align=WD_ALIGN_PARAGRAPH.LEFT)
    flr = flp.add_run("ភូមិគ្រឹះសាច់អាំងទឹកកាពិ រសជាតិដើម — សាខាបឹងត្របែក")
    set_run_fonts(flr, size_pt=8.5, color=RGB_MUTED)

    frp = ftbl.rows[0].cells[1].paragraphs[0]
    set_para_spacing(frp, before_pt=0, after_pt=0, line_multiple=1.15, align=WD_ALIGN_PARAGRAPH.RIGHT)
    add_page_number_fields(frp, size_pt=8.5)


def build_cover_page(doc: Document, title_line: str, meta_lines: list[str], toc_titles: list[str]):
    # Top brand banner bar
    banner = doc.add_table(rows=2, cols=1)
    banner.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(banner, [USABLE_WIDTH_MM])
    set_table_borders(banner, outer_color=None, inner_h_color=None, inner_v_color=None)

    # Row 0: Deep burgundy hero header block
    c0 = banner.rows[0].cells[0]
    set_cell_shading(c0, HEX_PRIMARY)
    set_cell_margins(c0, top=260, bottom=240, left=240, right=240)
    set_cell_borders(c0)

    p_kicker = c0.paragraphs[0]
    set_para_spacing(p_kicker, before_pt=0, after_pt=8, line_multiple=1.2)
    rk = p_kicker.add_run("BUSINESS PLAN  •  កំណែ v2 — 2027")
    set_run_fonts(rk, size_pt=9.5, bold=True, color=RGBColor(0xF3, 0xD1, 0x9C))

    p_title = c0.add_paragraph()
    set_para_spacing(p_title, before_pt=2, after_pt=6, line_multiple=1.35)
    rt1 = p_title.add_run("ផែនការអាជីវកម្ម")
    set_run_fonts(rt1, size_pt=20, bold=False, color=RGB_WHITE, khmer_font=FONT_KHMER_DISPLAY)

    p_brand = c0.add_paragraph()
    set_para_spacing(p_brand, before_pt=0, after_pt=8, line_multiple=1.35)
    rt2 = p_brand.add_run("ហាង «សាច់អាំង ទឹកកាពិ»")
    set_run_fonts(rt2, size_pt=22, bold=False, color=RGBColor(0xFF, 0xE5, 0xB4), khmer_font=FONT_KHMER_DISPLAY)

    p_sub = c0.add_paragraph()
    set_para_spacing(p_sub, before_pt=2, after_pt=0, line_multiple=1.3)
    rs = p_sub.add_run("ភូមិគ្រឹះសាច់អាំងទឹកកាពិ រសជាតិដើម — សាខាបឹងត្របែក")
    set_run_fonts(rs, size_pt=11.5, bold=True, color=RGBColor(0xFA, 0xF0, 0xE4))

    # Row 1: Gold accent strip
    c1 = banner.rows[1].cells[0]
    set_cell_shading(c1, HEX_GOLD)
    set_cell_margins(c1, top=30, bottom=30, left=0, right=0)
    set_cell_borders(c1)
    p_strip = c1.paragraphs[0]
    set_para_spacing(p_strip, before_pt=0, after_pt=0, line_multiple=1.0)
    r_strip = p_strip.add_run(" ")
    set_run_fonts(r_strip, size_pt=2, color=RGB_GOLD)

    # Spacer
    sp = doc.add_paragraph()
    set_para_spacing(sp, before_pt=6, after_pt=6, line_multiple=1.0)

    # Executive Key Highlights KPI Strip (4 cards)
    kpi_data = [
        ("ដើមទុនចាប់ផ្តើម (តឹងរ៉ឹង)", "$10,000", "100% Equity • គ្មានបំណុល"),
        ("ចំណុចរួចដើម (Lean)", "$361–$376/ថ្ងៃ", "១១–១២.៥ តុ • Opex $5,420"),
        ("គោលដៅចំណូល", "$800/ថ្ងៃ", "$24,000/ខែ (ខែទី ៣–៦)"),
        ("ចំណេញសុទ្ធគោលដៅ", "+$4,440/ខែ", "Gross Margin ~48%"),
    ]
    kpi_tbl = doc.add_table(rows=1, cols=4)
    kpi_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(kpi_tbl, [42.5, 42.5, 42.5, 42.5])
    set_table_borders(kpi_tbl, outer_color=None, inner_h_color=None, inner_v_color=None)
    set_row_cant_split(kpi_tbl.rows[0])

    for i, (label, val, note) in enumerate(kpi_data):
        cell = kpi_tbl.rows[0].cells[i]
        set_cell_shading(cell, HEX_CREAM)
        set_cell_margins(cell, top=110, bottom=110, left=85, right=85)
        set_cell_borders(
            cell,
            top=("single", 12, HEX_GOLD if i % 2 == 1 else HEX_PRIMARY),
            bottom=("single", 4, HEX_BORDER),
            left=("single", 6, "FFFFFF"),
            right=("single", 6, "FFFFFF"),
        )
        p1 = cell.paragraphs[0]
        set_para_spacing(p1, before_pt=0, after_pt=3, line_multiple=1.2, align=WD_ALIGN_PARAGRAPH.CENTER)
        r1 = p1.add_run(label)
        set_run_fonts(r1, size_pt=8.5, bold=True, color=RGB_MUTED)

        p2 = cell.add_paragraph()
        set_para_spacing(p2, before_pt=0, after_pt=3, line_multiple=1.2, align=WD_ALIGN_PARAGRAPH.CENTER)
        r2 = p2.add_run(val)
        set_run_fonts(r2, size_pt=12.5, bold=True, color=RGB_GREEN if i == 3 else RGB_PRIMARY)

        p3 = cell.add_paragraph()
        set_para_spacing(p3, before_pt=0, after_pt=0, line_multiple=1.2, align=WD_ALIGN_PARAGRAPH.CENTER)
        r3 = p3.add_run(note)
        set_run_fonts(r3, size_pt=7.8, color=RGB_SUBDARK)

    sp2 = doc.add_paragraph()
    set_para_spacing(sp2, before_pt=6, after_pt=6, line_multiple=1.0)

    # Metadata Info Card (from header blockquote)
    meta_tbl = doc.add_table(rows=1, cols=1)
    meta_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(meta_tbl, [USABLE_WIDTH_MM])
    set_table_borders(meta_tbl, outer_color=None, inner_h_color=None, inner_v_color=None)
    mc = meta_tbl.rows[0].cells[0]
    set_cell_shading(mc, HEX_CREAM)
    set_cell_margins(mc, top=130, bottom=130, left=160, right=150)
    set_cell_borders(
        mc,
        top=("single", 4, HEX_BORDER),
        bottom=("single", 4, HEX_BORDER),
        left=("single", 24, HEX_PRIMARY),
        right=("single", 4, HEX_BORDER),
    )

    p_mh = mc.paragraphs[0]
    set_para_spacing(p_mh, before_pt=0, after_pt=5, line_multiple=1.25)
    rmh = p_mh.add_run("ព័ត៌មានសង្ខេបអំពីគម្រោង (PROJECT PROFILE)")
    set_run_fonts(rmh, size_pt=9.5, bold=True, color=RGB_PRIMARY)

    for idx, line in enumerate(meta_lines):
        pm = mc.add_paragraph()
        set_para_spacing(
            pm,
            before_pt=2,
            after_pt=3 if idx < len(meta_lines) - 1 else 0,
            line_multiple=1.35,
        )
        add_rich_runs(pm, line.strip(), size_pt=9.5, base_color=RGB_DARK)

    sp3 = doc.add_paragraph()
    set_para_spacing(sp3, before_pt=8, after_pt=4, line_multiple=1.0)

    # Contents Overview Box (2 columns, 11 sections)
    p_toc_h = doc.add_paragraph()
    set_para_spacing(p_toc_h, before_pt=4, after_pt=5, line_multiple=1.25)
    set_para_border(p_toc_h, bottom=(HEX_GOLD, 6, 3))
    rth = p_toc_h.add_run("មាតិកាផែនការអាជីវកម្ម (TABLE OF CONTENTS)")
    set_run_fonts(rth, size_pt=10.5, bold=True, color=RGB_PRIMARY)

    half = (len(toc_titles) + 1) // 2
    left_items = toc_titles[:half]
    right_items = toc_titles[half:]

    toc_tbl = doc.add_table(rows=half, cols=2)
    toc_tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(toc_tbl, [85.0, 85.0])
    set_table_borders(toc_tbl, outer_color=None, inner_h_color=HEX_BORDER, inner_v_color=None)

    for r_idx in range(half):
        set_row_cant_split(toc_tbl.rows[r_idx])
        for c_idx, items in enumerate((left_items, right_items)):
            cell = toc_tbl.rows[r_idx].cells[c_idx]
            set_cell_margins(cell, top=55, bottom=55, left=60, right=60)
            p = cell.paragraphs[0]
            set_para_spacing(p, before_pt=0, after_pt=0, line_multiple=1.28)
            if r_idx < len(items):
                t = items[r_idx]
                # Split number prefix (e.g. "១.") from title
                m = re.match(r"^([០-៩0-9]+\.)\s*(.*)$", t)
                if m:
                    rnum = p.add_run(m.group(1) + " ")
                    set_run_fonts(rnum, size_pt=9.2, bold=True, color=RGB_PRIMARY)
                    rtxt = p.add_run(m.group(2))
                    set_run_fonts(rtxt, size_pt=9.2, color=RGB_DARK)
                else:
                    rtxt = p.add_run(t)
                    set_run_fonts(rtxt, size_pt=9.2, color=RGB_DARK)

    # Page break to start Section 1 cleanly on Page 2
    doc.add_page_break()


def add_section_h1(doc: Document, text: str):
    p = doc.add_paragraph()
    set_para_spacing(p, before_pt=14, after_pt=6, line_multiple=1.32, keep_with_next=True)
    set_para_border(p, bottom=(HEX_GOLD, 10, 4), left=(HEX_PRIMARY, 24, 8), shading_hex=HEX_CREAM)
    add_rich_runs(p, text, size_pt=13.0, base_bold=True, base_color=RGB_PRIMARY, code_color=RGB_PRIMARY)
    return p


def add_section_h2(doc: Document, text: str):
    p = doc.add_paragraph()
    set_para_spacing(p, before_pt=10, after_pt=4, line_multiple=1.32, keep_with_next=True)
    r_bar = p.add_run("▪ ")
    set_run_fonts(r_bar, size_pt=11.0, bold=True, color=RGB_GOLD)
    add_rich_runs(p, text, size_pt=11.0, base_bold=True, base_color=RGB_DARK, code_color=RGB_PRIMARY)
    return p


def add_body_paragraph(doc: Document, text: str):
    p = doc.add_paragraph()
    set_para_spacing(p, before_pt=0, after_pt=5, line_multiple=1.40)
    add_rich_runs(p, text, size_pt=10.0, base_color=RGB_DARK)
    return p


def add_bullet_item(doc: Document, text: str, level: int = 0):
    p = doc.add_paragraph()
    left_mm = 6.5 if level == 0 else 12.5
    set_para_spacing(
        p,
        before_pt=1,
        after_pt=3.5,
        line_multiple=1.38,
        left_indent_mm=left_mm,
        first_line_indent_mm=-4.0,
    )
    marker = "•  " if level == 0 else "◦  "
    rm = p.add_run(marker)
    set_run_fonts(rm, size_pt=10.0, bold=True, color=RGB_GOLD if level == 0 else RGB_MUTED)
    add_rich_runs(p, text, size_pt=9.8 if level > 0 else 10.0, base_color=RGB_DARK)
    return p


def add_numbered_item(doc: Document, num_str: str, text: str, level: int = 0):
    p = doc.add_paragraph()
    left_mm = 6.8 if level == 0 else 12.8
    set_para_spacing(
        p,
        before_pt=1,
        after_pt=3.2,
        line_multiple=1.36,
        left_indent_mm=left_mm,
        first_line_indent_mm=-4.6,
    )
    rn = p.add_run(f"{num_str}. ")
    set_run_fonts(rn, size_pt=10.0, bold=True, color=RGB_PRIMARY)
    add_rich_runs(p, text, size_pt=10.0, base_color=RGB_DARK)
    return p


def add_org_chart(doc: Document):
    if not ORG_CHART_PNG.exists():
        return
    p_img = doc.add_paragraph()
    set_para_spacing(p_img, before_pt=4, after_pt=3, line_multiple=1.1, align=WD_ALIGN_PARAGRAPH.CENTER, keep_with_next=True)
    run = p_img.add_run()
    run.add_picture(str(ORG_CHART_PNG), width=Mm(168))

    p_cap = doc.add_paragraph()
    set_para_spacing(p_cap, before_pt=0, after_pt=8, line_multiple=1.25, align=WD_ALIGN_PARAGRAPH.CENTER)
    rc = p_cap.add_run("រូបភាព ៣.២៖ ដ្យាក្រាមរចនាសម្ព័ន្ធប្រតិបត្តិការហាងអាហារ (FOH / BOH Org Chart)")
    set_run_fonts(rc, size_pt=8.5, italic=True, color=RGB_MUTED)


def parse_md_table(lines: list[str]):
    """Parse markdown table lines into (headers, alignments, rows)."""
    def split_row(line: str):
        s = line.strip()
        if s.startswith("|"):
            s = s[1:]
        if s.endswith("|"):
            s = s[:-1]
        return [c.strip() for c in s.split("|")]

    headers = split_row(lines[0])
    align_cells = split_row(lines[1])
    alignments = []
    for ac in align_cells:
        a = ac.strip()
        if a.startswith(":") and a.endswith(":"):
            alignments.append(WD_ALIGN_PARAGRAPH.CENTER)
        elif a.endswith(":"):
            alignments.append(WD_ALIGN_PARAGRAPH.RIGHT)
        else:
            alignments.append(WD_ALIGN_PARAGRAPH.LEFT)

    rows = [split_row(l) for l in lines[2:]]
    return headers, alignments, rows


def infer_column_widths(headers: list[str], rows: list[list[str]]) -> list[float]:
    """Return tailored column widths (in mm, summing to 170.0) for known tables, or smart auto-widths."""
    n = len(headers)
    h0 = headers[0]
    if n == 6 and "ល.រ" in h0:
        # Table 3.1 Founders
        return [11.0, 34.0, 49.0, 27.0, 26.0, 23.0]
    if n == 5 and "ក្រុមផលិតផល" in h0:
        # Table 4.1 Menu & Pricing
        return [28.0, 52.0, 26.0, 20.0, 44.0]
    if n == 2 and "Strengths" in h0:
        # Table 5.3 SWOT
        return [85.0, 85.0]
    if n == 4 and "បរិយាយ" in h0:
        # Table 9.1 Startup Budget
        return [60.0, 35.0, 36.0, 39.0]
    if n == 4 and "ប្រភេទចំណាយ" in h0:
        # Table 9.2 Monthly Opex (4 cols: Lean, Current 8, Full 10)
        return [72.0, 32.0, 32.0, 34.0]
    if n == 3 and "ប្រភេទចំណាយ" in h0:
        # Table 9.2 Monthly Opex (3 cols fallback)
        return [84.0, 43.0, 43.0]
    if n == 4 and "គំរូប្រតិបត្តិការ" in h0:
        # Table 9.3 Break-Even
        return [44.0, 42.0, 42.0, 42.0]
    if n == 7 and "សេណារីយ៉ូ" in h0:
        # Table 9.4 Monthly P&L Scenarios
        return [43.0, 17.0, 20.0, 19.0, 23.0, 26.0, 22.0]

    # Fallback: proportional to average text length
    avg_lens = []
    for col in range(n):
        lengths = [len(headers[col])] + [len(r[col]) for r in rows if col < len(r)]
        avg_lens.append(max(6, sum(lengths) / len(lengths)))
    total = sum(avg_lens)
    return [round(USABLE_WIDTH_MM * (l / total), 2) for l in avg_lens]


def add_swot_table(doc: Document, headers: list[str], rows: list[list[str]]):
    """Render Section 5.3 SWOT analysis as a crisp 2x2 color-coded executive matrix."""
    tbl = doc.add_table(rows=4, cols=2)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(tbl, [85.0, 85.0])
    set_table_borders(tbl, outer_color=HEX_BORDER, inner_h_color=HEX_BORDER, inner_v_color=HEX_BORDER)

    quadrant_headers = [
        (0, 0, headers[0], HEX_GREEN),
        (0, 1, headers[1], HEX_AMBER),
        (2, 0, rows[1][0], HEX_BLUE),
        (2, 1, rows[1][1], HEX_CRIMSON),
    ]
    quadrant_bodies = [
        (1, 0, rows[0][0], "F2F8F4"),
        (1, 1, rows[0][1], "FDF7EE"),
        (3, 0, rows[2][0], "F1F7FA"),
        (3, 1, rows[2][1], "FBF2F3"),
    ]

    for r_i, c_i, text, bg in quadrant_headers:
        set_row_cant_split(tbl.rows[r_i])
        cell = tbl.rows[r_i].cells[c_i]
        set_cell_shading(cell, bg)
        set_cell_margins(cell, top=85, bottom=85, left=120, right=120)
        p = cell.paragraphs[0]
        set_para_spacing(p, before_pt=0, after_pt=0, line_multiple=1.25, keep_with_next=True)
        clean_title = text.replace("**", "")
        r = p.add_run(clean_title)
        set_run_fonts(r, size_pt=10.0, bold=True, color=RGB_WHITE)

    for r_i, c_i, text, bg in quadrant_bodies:
        set_row_cant_split(tbl.rows[r_i])
        cell = tbl.rows[r_i].cells[c_i]
        set_cell_shading(cell, bg)
        set_cell_margins(cell, top=90, bottom=90, left=120, right=110)
        items = [seg.strip() for seg in re.split(r"<br\s*/?>", text) if seg.strip()]
        for idx, item in enumerate(items):
            p = cell.paragraphs[0] if idx == 0 else cell.add_paragraph()
            set_para_spacing(
                p,
                before_pt=0,
                after_pt=3.5 if idx < len(items) - 1 else 0,
                line_multiple=1.34,
                keep_with_next=(r_i == 1),
                left_indent_mm=4.2,
                first_line_indent_mm=-4.2,
            )
            cleaned = re.sub(r"^[•\-\*]\s*", "", item)
            rb = p.add_run("• ")
            set_run_fonts(rb, size_pt=9.2, bold=True, color=RGB_DARK)
            add_rich_runs(p, cleaned, size_pt=9.1, base_color=RGB_DARK)

    # Small trailing spacer
    sp = doc.add_paragraph()
    set_para_spacing(sp, before_pt=0, after_pt=4, line_multiple=1.0)


def add_styled_table(doc: Document, table_lines: list[str]):
    headers, alignments, rows = parse_md_table(table_lines)

    # Detect SWOT matrix specifically
    if len(headers) == 2 and "Strengths" in headers[0] and len(rows) == 3:
        add_swot_table(doc, headers, rows)
        return

    n_cols = len(headers)
    widths_mm = infer_column_widths(headers, rows)
    is_pnl = n_cols == 7 and "សេណារីយ៉ូ" in headers[0]
    is_menu = n_cols == 5 and "ក្រុមផលិតផល" in headers[0]
    font_size = 8.4 if n_cols >= 6 else (8.6 if is_menu else 9.0)
    # Keep compact/medium tables intact on a single page (all except >14 row tables)
    keep_table_together = len(rows) <= 13

    tbl = doc.add_table(rows=1 + len(rows), cols=n_cols)
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed_widths(tbl, widths_mm)
    set_table_borders(tbl, outer_color=HEX_BORDER, inner_h_color=HEX_BORDER, inner_v_color="ECE4DA")

    cell_pad_v = 60 if is_menu else 72

    # Header Row
    hdr_row = tbl.rows[0]
    set_row_header(hdr_row)
    set_row_cant_split(hdr_row)
    for j, h_text in enumerate(headers):
        cell = hdr_row.cells[j]
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        set_cell_shading(cell, HEX_PRIMARY)
        set_cell_margins(cell, top=85, bottom=85, left=75, right=75)
        p = cell.paragraphs[0]
        align = alignments[j] if j < len(alignments) else WD_ALIGN_PARAGRAPH.LEFT
        set_para_spacing(p, before_pt=0, after_pt=0, line_multiple=1.22, align=align, keep_with_next=True)
        add_rich_runs(
            p,
            h_text,
            size_pt=font_size,
            base_bold=True,
            base_color=RGB_WHITE,
            code_color=RGBColor(0xFF, 0xE5, 0xB4),
        )

    # Data Rows
    for i, row_data in enumerate(rows):
        row = tbl.rows[i + 1]
        set_row_cant_split(row)
        joined = " ".join(row_data)
        is_total_row = "សរុប" in joined
        is_reserve_row = "ប្រាក់បម្រុង" in joined
        is_last_row = (i == len(rows) - 1)

        if is_total_row:
            bg_hex = HEX_SAND
        elif is_reserve_row:
            bg_hex = "F9F1E6"
        elif i % 2 == 1:
            bg_hex = HEX_CREAM
        else:
            bg_hex = "FFFFFF"

        for j in range(n_cols):
            val = row_data[j] if j < len(row_data) else ""
            cell = row.cells[j]
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            set_cell_shading(cell, bg_hex)
            set_cell_margins(cell, top=cell_pad_v, bottom=cell_pad_v, left=75, right=75)
            if is_total_row:
                set_cell_borders(
                    cell,
                    top=("single", 8, HEX_PRIMARY),
                    bottom=("single", 10, HEX_PRIMARY),
                    left=("none", 0, "auto"),
                    right=("none", 0, "auto"),
                )
            p = cell.paragraphs[0]
            align = alignments[j] if j < len(alignments) else WD_ALIGN_PARAGRAPH.LEFT
            set_para_spacing(
                p,
                before_pt=0,
                after_pt=0,
                line_multiple=1.24 if is_menu else 1.28,
                align=align,
                keep_with_next=(keep_table_together and not is_last_row),
            )
            add_rich_runs(
                p,
                val,
                size_pt=font_size,
                base_bold=is_total_row,
                base_color=RGB_PRIMARY if is_total_row else RGB_DARK,
                code_color=RGB_PRIMARY if is_total_row else RGB_CODE,
                highlight_profit=(is_pnl and j == n_cols - 1),
            )

    # Small trailing spacer after table
    sp = doc.add_paragraph()
    set_para_spacing(sp, before_pt=0, after_pt=4, line_multiple=1.0)


# ---------------------------------------------------------------------------
# Main Markdown -> DOCX Pipeline
# ---------------------------------------------------------------------------
def sanitize_nonbreaking(text: str) -> str:
    """Prevent awkward breaks right after negative sign on temperatures (e.g. -2°C, -4°C)."""
    return re.sub(r"(?<!\w)-(\d+°C)", "\u2011\\1", text)


def build_document():
    raw = MD_PATH.read_text(encoding="utf-8")
    lines = raw.splitlines()

    # Extract cover title, blockquote metadata, and all H1 (##) titles for TOC
    title_line = ""
    meta_lines = []
    toc_titles = []
    body_start_idx = 0

    for idx, line in enumerate(lines):
        if line.startswith("# ") and not title_line:
            title_line = line[2:].strip()
        elif line.startswith("> "):
            meta_lines.append(line[2:].rstrip())
        elif line.startswith("## "):
            toc_titles.append(line[3:].strip())
            if body_start_idx == 0:
                body_start_idx = idx

    doc = Document()
    configure_document(doc)
    build_cover_page(doc, title_line, meta_lines, toc_titles)

    # Walk body lines starting from Section 1 (## ...)
    i = body_start_idx
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Skip empty lines and horizontal rules
        if not stripped or stripped == "---":
            i += 1
            continue

        # Mermaid code block -> embedded high-res PNG org chart
        if stripped.startswith("```mermaid"):
            i += 1
            while i < n and not lines[i].strip().startswith("```"):
                i += 1
            add_org_chart(doc)
            i += 1
            continue

        # Section Heading (##)
        if stripped.startswith("## "):
            heading_txt = stripped[3:].strip()
            # Start major table-heavy / closing sections cleanly at top of a new page
            if heading_txt.startswith("៤.") or heading_txt.startswith("៩.") or heading_txt.startswith("១០."):
                doc.add_page_break()
            add_section_h1(doc, heading_txt)
            i += 1
            continue

        # Subheading (###)
        if stripped.startswith("### "):
            add_section_h2(doc, stripped[4:].strip())
            i += 1
            continue

        # Markdown Table
        if stripped.startswith("|") and i + 1 < n and lines[i + 1].strip().startswith("|") and "---" in lines[i + 1]:
            tbl_lines = []
            while i < n and lines[i].strip().startswith("|"):
                tbl_lines.append(lines[i])
                i += 1
            add_styled_table(doc, tbl_lines)
            continue

        # Nested or top-level bullet (- ...)
        m_bullet = re.match(r"^(\s*)-\s+(.*)$", line)
        if m_bullet:
            indent_spaces = len(m_bullet.group(1))
            level = 1 if indent_spaces >= 2 else 0
            add_bullet_item(doc, sanitize_nonbreaking(m_bullet.group(2).strip()), level=level)
            i += 1
            continue

        # Numbered list item (1. ...)
        m_num = re.match(r"^(\s*)(\d+)\.\s+(.*)$", line)
        if m_num:
            indent_spaces = len(m_num.group(1))
            level = 1 if indent_spaces >= 2 else 0
            add_numbered_item(doc, m_num.group(2), sanitize_nonbreaking(m_num.group(3).strip()), level=level)
            i += 1
            continue

        # Callout / italicized note line
        if stripped.startswith("*(") and stripped.endswith(")*"):
            p = doc.add_paragraph()
            set_para_spacing(p, before_pt=0, after_pt=5, line_multiple=1.35, keep_with_next=True)
            set_para_border(p, left=(HEX_GOLD, 12, 6), shading_hex=HEX_CREAM)
            add_rich_runs(p, stripped, size_pt=9.2, base_italic=True, base_color=RGB_MUTED)
            i += 1
            continue

        # Standard paragraph
        add_body_paragraph(doc, sanitize_nonbreaking(stripped))
        i += 1

    # Save DOCX
    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(str(OUT_DOCX))
    print(f"Generated: {OUT_DOCX} ({OUT_DOCX.stat().st_size:,} bytes)")


if __name__ == "__main__":
    build_document()
