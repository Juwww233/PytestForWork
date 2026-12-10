"""生成《基于 pytest 的自动化单元测试实践》Word 报告。"""

import json
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_ALIGN_VERTICAL, WD_TABLE_ALIGNMENT
from docx.enum.text import (
    WD_ALIGN_PARAGRAPH,
    WD_LINE_SPACING,
    WD_TAB_ALIGNMENT,
    WD_TAB_LEADER,
)
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor


ROOT = Path("/Users/orange/code/pytest_subarray_practice")
ASSETS = ROOT / "report_assets"
OUT = ROOT / "基于pytest的自动化单元测试实践_报告.docx"

BLACK = RGBColor(0x1F, 0x1F, 0x1F)
GRAY = RGBColor(0x59, 0x59, 0x59)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
HEADER_FILL = "2F5597"
ZEBRA_FILL = "F2F6FC"
CODE_FILL = "F4F6F8"
BODY_FONT_CN = "Songti SC"
HEAD_FONT_CN = "Heiti SC"
BODY_FONT_EN = "Times New Roman"
CODE_FONT_EN = "Consolas"


def set_run_font(
    run,
    size,
    bold=False,
    color=BLACK,
    ascii_font=BODY_FONT_EN,
    east_asia_font=BODY_FONT_CN,
    italic=False,
):
    run.font.name = ascii_font
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), ascii_font)
    rfonts.set(qn("w:hAnsi"), ascii_font)
    rfonts.set(qn("w:eastAsia"), east_asia_font)
    rfonts.set(qn("w:cs"), ascii_font)


def set_style_font(style, size, bold=False, color=BLACK, east_asia=BODY_FONT_CN):
    style.font.name = BODY_FONT_EN
    style.font.size = Pt(size)
    style.font.bold = bold
    style.font.color.rgb = color
    rpr = style.element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), BODY_FONT_EN)
    rfonts.set(qn("w:hAnsi"), BODY_FONT_EN)
    rfonts.set(qn("w:eastAsia"), east_asia)


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_table_borders(table, color="D9D9D9", size="4"):
    tbl_pr = table._tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:val"), "single")
        element.set(qn("w:sz"), size)
        element.set(qn("w:space"), "0")
        element.set(qn("w:color"), color)
        borders.append(element)
    tbl_pr.append(borders)


def set_table_cell_margins(table, top=30, left=70, bottom=30, right=70):
    tbl_pr = table._tbl.tblPr
    mar = OxmlElement("w:tblCellMar")
    for edge, value in (("top", top), ("left", left), ("bottom", bottom), ("right", right)):
        element = OxmlElement(f"w:{edge}")
        element.set(qn("w:w"), str(value))
        element.set(qn("w:type"), "dxa")
        mar.append(element)
    tbl_pr.append(mar)


def set_repeat_table_header(row):
    tr_pr = row._tr.get_or_add_trPr()
    header = OxmlElement("w:tblHeader")
    header.set(qn("w:val"), "true")
    tr_pr.append(header)


def prevent_row_split(row):
    tr_pr = row._tr.get_or_add_trPr()
    cant_split = OxmlElement("w:cantSplit")
    tr_pr.append(cant_split)


def add_text_with_breaks(paragraph, text, size, bold=False, color=BLACK,
                         ascii_font=BODY_FONT_EN, east_asia=BODY_FONT_CN):
    lines = str(text).split("\n")
    run = paragraph.add_run(lines[0])
    set_run_font(run, size, bold=bold, color=color,
                 ascii_font=ascii_font, east_asia_font=east_asia)
    for line in lines[1:]:
        run.add_break()
        run.add_text(line)


def add_table(doc, headers, rows, widths, font_size=9, aligns=None,
              header_fill=HEADER_FILL, zebra=True, keep_together=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.autofit = False
    table.allow_autofit = False

    set_table_borders(table)
    set_table_cell_margins(table)

    # 固定列宽
    for i, width in enumerate(widths):
        table.columns[i].width = Cm(width)
    grid_cols = table._tbl.tblGrid.gridCol_lst
    for i, grid_col in enumerate(grid_cols):
        grid_col.w = Cm(widths[i])

    header_row = table.rows[0]
    set_repeat_table_header(header_row)
    prevent_row_split(header_row)
    for i, text in enumerate(headers):
        cell = header_row.cells[i]
        cell.width = Cm(widths[i])
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
        shade_cell(cell, header_fill)
        p = cell.paragraphs[0]
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = 1.0
        add_text_with_breaks(
            p, text, font_size, bold=True, color=WHITE,
            ascii_font="Times New Roman", east_asia=HEAD_FONT_CN,
        )

    for r_idx, row_data in enumerate(rows):
        row = table.add_row()
        prevent_row_split(row)
        for i, text in enumerate(row_data):
            cell = row.cells[i]
            cell.width = Cm(widths[i])
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER
            if zebra and r_idx % 2 == 1:
                shade_cell(cell, ZEBRA_FILL)
            p = cell.paragraphs[0]
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if aligns:
                p.alignment = aligns[i]
            add_text_with_breaks(p, text, font_size)

    if keep_together is None:
        keep_together = len(rows) <= 8
    if keep_together:
        for row in table.rows[:-1]:
            for cell in row.cells:
                for p in cell.paragraphs:
                    p.paragraph_format.keep_with_next = True

    return table


def body(doc, text, first_indent=True, space_after=6, bold=False, size=11.5,
         align=WD_ALIGN_PARAGRAPH.JUSTIFY):
    p = doc.add_paragraph()
    p.alignment = align
    p.paragraph_format.line_spacing = 1.35
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(space_after)
    if first_indent:
        p.paragraph_format.first_line_indent = Pt(23)
    run = p.add_run(text)
    set_run_font(run, size, bold=bold)
    return p


def bullet(doc, text, size=11.5):
    p = doc.add_paragraph(style="List Bullet")
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    p.paragraph_format.line_spacing = 1.3
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run(text)
    set_run_font(run, size)
    return p


def heading(doc, text, level):
    p = doc.add_paragraph(style=f"Heading {level}")
    p.paragraph_format.keep_with_next = True
    if level == 1:
        p.paragraph_format.space_before = Pt(16)
        p.paragraph_format.space_after = Pt(8)
        size = 16
    elif level == 2:
        p.paragraph_format.space_before = Pt(10)
        p.paragraph_format.space_after = Pt(5)
        size = 13.5
    else:
        p.paragraph_format.space_before = Pt(8)
        p.paragraph_format.space_after = Pt(4)
        size = 12
    run = p.add_run(text)
    set_run_font(run, size, bold=True, east_asia_font=HEAD_FONT_CN)
    return p


def caption(doc, text, keep_with_next=True):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(3)
    p.paragraph_format.keep_with_next = keep_with_next
    run = p.add_run(text)
    set_run_font(run, 9.5, bold=True, color=RGBColor(0x33, 0x33, 0x33))
    return p


def figure_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(3)
    p.paragraph_format.space_after = Pt(8)
    p.paragraph_format.keep_with_next = False
    run = p.add_run(text)
    set_run_font(run, 9.5, color=RGBColor(0x33, 0x33, 0x33))
    return p


def add_code_block(doc, code, font_size=8.6, line_numbers=False, max_lines=38):
    lines = code.rstrip("\n").split("\n")
    if line_numbers:
        lines = [f"{i + 1:>3}  {line}" for i, line in enumerate(lines)]
    chunks = []
    for start in range(0, len(lines), max_lines):
        chunks.append(lines[start:start + max_lines])
    for chunk in chunks:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(0)
        p.paragraph_format.line_spacing = Pt(font_size * 1.3)
        p.paragraph_format.left_indent = Cm(0.15)
        p.paragraph_format.right_indent = Cm(0.05)
        p.paragraph_format.keep_together = False
        p_pr = p._p.get_or_add_pPr()
        p_bdr = OxmlElement("w:pBdr")
        left = OxmlElement("w:left")
        left.set(qn("w:val"), "single")
        left.set(qn("w:sz"), "12")
        left.set(qn("w:space"), "4")
        left.set(qn("w:color"), "BFBFBF")
        p_bdr.append(left)
        p_pr.append(p_bdr)
        shd = OxmlElement("w:shd")
        shd.set(qn("w:val"), "clear")
        shd.set(qn("w:color"), "auto")
        shd.set(qn("w:fill"), CODE_FILL)
        p_pr.append(shd)
        run = p.add_run(chunk[0])
        set_run_font(run, font_size, ascii_font=CODE_FONT_EN, east_asia_font=BODY_FONT_CN)
        for line in chunk[1:]:
            run.add_break()
            run.add_text(line)
    # 代码块后留一点空隙
    spacer = doc.add_paragraph()
    spacer.paragraph_format.space_before = Pt(0)
    spacer.paragraph_format.space_after = Pt(0)
    spacer.paragraph_format.line_spacing = Pt(4)
    run = spacer.add_run("")
    set_run_font(run, 4)


def add_field(paragraph, instr, size=9):
    run = paragraph.add_run()
    set_run_font(run, size, color=GRAY)
    fld_begin = OxmlElement("w:fldChar")
    fld_begin.set(qn("w:fldCharType"), "begin")
    instr_text = OxmlElement("w:instrText")
    instr_text.set(qn("xml:space"), "preserve")
    instr_text.text = instr
    fld_sep = OxmlElement("w:fldChar")
    fld_sep.set(qn("w:fldCharType"), "separate")
    text = OxmlElement("w:t")
    text.text = "1"
    fld_end = OxmlElement("w:fldChar")
    fld_end.set(qn("w:fldCharType"), "end")
    run._r.append(fld_begin)
    run._r.append(instr_text)
    run._r.append(fld_sep)
    run._r.append(text)
    run._r.append(fld_end)


def setup_document():
    doc = Document()
    section = doc.sections[0]
    section.page_width = Cm(21.0)
    section.page_height = Cm(29.7)
    section.top_margin = Cm(2.54)
    section.bottom_margin = Cm(2.54)
    section.left_margin = Cm(2.8)
    section.right_margin = Cm(2.6)
    section.header_distance = Cm(1.4)
    section.footer_distance = Cm(1.4)
    section.different_first_page_header_footer = True

    styles = doc.styles
    normal = styles["Normal"]
    set_style_font(normal, 11.5)
    normal.paragraph_format.line_spacing = 1.35
    normal.paragraph_format.space_before = Pt(0)
    normal.paragraph_format.space_after = Pt(6)

    for level, size in ((1, 16), (2, 13.5), (3, 12)):
        style = styles[f"Heading {level}"]
        set_style_font(style, size, bold=True, east_asia=HEAD_FONT_CN)
        style.paragraph_format.keep_with_next = True

    title_style = styles["Title"]
    set_style_font(title_style, 22, bold=True, east_asia=HEAD_FONT_CN)
    for border in title_style.element.xpath("./w:pPr/w:pBdr/w:bottom"):
        border.set(qn("w:val"), "nil")

    list_style = styles["List Bullet"]
    set_style_font(list_style, 11.5)

    header = section.header
    hp = header.paragraphs[0]
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hr = hp.add_run("基于 pytest 的自动化单元测试实践")
    set_run_font(hr, 9, color=GRAY)
    p_pr = hp._p.get_or_add_pPr()
    p_bdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"), "single")
    bottom.set(qn("w:sz"), "4")
    bottom.set(qn("w:space"), "1")
    bottom.set(qn("w:color"), "D9D9D9")
    p_bdr.append(bottom)
    p_pr.append(p_bdr)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r1 = fp.add_run("第 ")
    set_run_font(r1, 9, color=GRAY)
    add_field(fp, "PAGE")
    r2 = fp.add_run(" 页")
    set_run_font(r2, 9, color=GRAY)

    return doc


def cover(doc):
    for _ in range(3):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(10)
    run = p.add_run("课 程 实 践 报 告")
    set_run_font(run, 18, bold=True, east_asia_font=HEAD_FONT_CN)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(24)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run("基于 pytest 的自动化单元测试实践")
    set_run_font(run, 24, bold=True, east_asia_font=HEAD_FONT_CN)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_after = Pt(60)
    run = p.add_run("——带长度与禁选约束的最大连续子数组和")
    set_run_font(run, 16, color=RGBColor(0x40, 0x40, 0x40))

    info_items = [
        ("姓　　名", "邬宏杰"),
        ("学　　号", "923106840631"),
    ]
    for label, value in info_items:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.paragraph_format.space_after = Pt(18)
        r1 = p.add_run(label + "：")
        set_run_font(r1, 13)
        r2 = p.add_run(value)
        set_run_font(r2, 13)

    for _ in range(8):
        p = doc.add_paragraph()
        p.paragraph_format.space_after = Pt(0)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run("2026 年 12 月")
    set_run_font(run, 13)

    doc.add_page_break()


TOC_ENTRIES = [
    (1, "一、实践任务与问题描述"),
    (2, "1.1 实践要求"),
    (2, "1.2 问题描述"),
    (2, "1.3 输入与输出"),
    (2, "1.4 问题特点与测试难点"),
    (1, "二、被测程序设计"),
    (2, "2.1 开发方式"),
    (2, "2.2 总体设计"),
    (2, "2.3 函数结构"),
    (2, "2.4 核心代码"),
    (2, "2.5 关键设计说明"),
    (1, "三、黑盒测试用例设计"),
    (2, "3.1 设计方法概述"),
    (2, "3.2 等价类划分"),
    (2, "3.3 边界值分析"),
    (2, "3.4 决策表法"),
    (2, "3.5 场景法"),
    (2, "3.6 输出契约测试"),
    (2, "3.7 黑盒测试小结"),
    (1, "四、白盒测试用例设计"),
    (2, "4.1 控制流图与圈复杂度"),
    (2, "4.2 语句覆盖"),
    (2, "4.3 判定覆盖"),
    (2, "4.4 条件覆盖"),
    (2, "4.5 循环测试"),
    (2, "4.6 测试预言"),
    (2, "4.7 白盒测试小结"),
    (1, "五、pytest 自动化测试实现"),
    (2, "5.1 项目结构与配置"),
    (2, "5.2 Fixture 设计"),
    (2, "5.3 参数化测试"),
    (2, "5.4 异常测试"),
    (2, "5.5 标记与筛选"),
    (2, "5.6 白盒测试代码的组织"),
    (2, "5.7 测试代码规模"),
    (2, "5.8 执行命令"),
    (2, "5.9 插件与进阶特性实践"),
    (1, "六、动态测试执行与结果"),
    (2, "6.1 执行环境"),
    (2, "6.2 执行结果"),
    (2, "6.3 覆盖率统计"),
    (2, "6.4 分标记执行结果"),
    (2, "6.5 结果分析"),
    (1, "七、测试用例设计之体会"),
]


def toc_page(doc, pages=None):
    """插入静态目录；pages 为“标题 → 页码”的映射，缺省用 00 占位。"""
    pages = pages or {}

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after = Pt(16)
    run = p.add_run("目　录")
    set_run_font(run, 16, bold=True, east_asia_font=HEAD_FONT_CN)

    for level, title in TOC_ENTRIES:
        p = doc.add_paragraph()
        p.paragraph_format.space_before = Pt(0)
        p.paragraph_format.space_after = Pt(2)
        p.paragraph_format.line_spacing = 1.15
        p.paragraph_format.tab_stops.add_tab_stop(
            Cm(15.4), WD_TAB_ALIGNMENT.RIGHT, WD_TAB_LEADER.DOTS
        )
        if level == 2:
            p.paragraph_format.left_indent = Cm(0.74)
        size = 11.5 if level == 1 else 10.5
        run = p.add_run(title)
        set_run_font(run, size, bold=(level == 1))
        run = p.add_run("\t" + str(pages.get(title, "00")))
        set_run_font(run, size, bold=(level == 1))

    doc.add_page_break()


def abstract(doc):
    heading(doc, "摘　要", 1)
    body(
        doc,
        "本报告以“带长度与禁选约束的最大连续子数组和”为被测问题，完成从问题建模、"
        "代码生成、测试用例设计到 pytest 自动化执行的全过程。被测程序使用大语言模型"
        "生成并经人工复核，包含 4 个输入参数、1 个字典输出、5 个函数和 194 行代码。"
        "黑盒测试采用等价类划分、边界值分析、决策表和场景法，共设计 52 条用例；"
        "白盒测试依据控制流图设计语句、判定、条件、基本路径和循环测试，共 63 条用例，"
        "并以独立暴力实现作为测试预言对 200 组随机输入进行交叉验证。pytest 框架中使用 "
        "Fixture、parametrize、raises 和自定义 mark 组织测试，并使用 pytest-cov、"
        "pytest-html、pytest-xdist、pytest-rerunfailures、pytest-mock 等插件。动态测试共执行 115 条用例，"
        "全部通过；被测程序语句覆盖率 100%，分支覆盖率 100%。实践表明，测试用例设计应从"
        "问题约束出发，黑盒与白盒方法互补，测试预言和可追溯的用例编号是保证测试质量的"
        "重要手段。",
    )
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    r1 = p.add_run("关键词：")
    set_run_font(r1, 11.5, bold=True)
    r2 = p.add_run("pytest；自动化单元测试；等价类划分；边界值分析；白盒测试；最大子数组和")
    set_run_font(r2, 11.5)
    doc.add_page_break()


def section_1(doc):
    heading(doc, "一、实践任务与问题描述", 1)
    heading(doc, "1.1 实践要求", 2)
    body(
        doc,
        "课程实践要求选择一个具有 3 个以上输入、至少 1 个输出、内部包含循环且代码规模在 "
        "100 行以上的问题，给出问题描述，使用大语言模型生成代码；分别依据问题描述和"
        "源代码设计黑盒、白盒测试用例；在 pytest 框架下编写测试代码并完成动态测试；"
        "最后结合执行结果撰写 500 字左右的测试用例设计体会。本实践对上述要求的对应关系"
        "如表 1-1 所示。",
    )
    caption(doc, "表 1-1  课程实践要求与本报告的对应关系")
    add_table(
        doc,
        ["课程实践要求", "本报告对应内容"],
        [
            ["问题具有 3 个以上输入", "nums、min_len、max_len、banned，共 4 个输入"],
            ["至少 1 个输出", "返回 6 个字段的结果字典"],
            ["业务逻辑包含循环", "禁选分段循环、段内 start/length 双重循环、前缀和循环"],
            ["代码 100 行以上", "max_subarray.py 共 194 行"],
            ["使用大语言模型生成代码", "2.1 节说明生成与复核过程"],
            ["黑盒测试用例设计", "第三章，52 条用例"],
            ["白盒测试用例设计", "第四章，63 条用例"],
            ["pytest 动态测试", "第五章，115 条用例"],
            ["500 字左右体会", "第七章"],
        ],
        widths=[5.2, 10.4],
        font_size=9.5,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "1.2 问题描述", 2)
    body(
        doc,
        "给定整数数组 nums、长度范围 [min_len, max_len] 和禁选下标集合 banned，"
        "在所有满足以下条件的连续子数组中，找出元素和最大者：",
    )
    bullet(doc, "子数组为 nums[start:end+1]，长度必须位于 min_len 到 max_len 之间；")
    bullet(doc, "子数组不能包含任何 banned 中的下标，即不能跨过禁选下标；")
    bullet(doc, "禁选下标把数组切成若干可用连续段，子数组只能落在某一段内部；")
    bullet(doc, "择优顺序为：和最大 → 长度更短 → 起点更小，结果唯一；")
    bullet(doc, "无可行子数组时返回不可行结果；全负数时也须返回合法的负数最大值。")
    body(
        doc,
        "可行时返回 {status:\"ok\", total, start, end, length, subarray}，其中 subarray "
        "为切片副本；不可行时返回 {status:\"none\", total:None, start:None, end:None, "
        "length:None, subarray:[]}。输入参数非法时，本实践约定抛出 TypeError 或 "
        "ValueError，而不是返回不可行结果。",
    )

    heading(doc, "1.3 输入与输出", 2)
    caption(doc, "表 1-2  输入参数说明")
    add_table(
        doc,
        ["输入", "含义", "类型", "取值约束"],
        [
            ["nums", "整数数组", "list[int] / tuple[int, ...]", "长度 n≥0，元素均为 int"],
            ["min_len", "子数组最小长度", "int", "1 ≤ min_len ≤ max_len"],
            ["max_len", "子数组最大长度", "int", "min_len ≤ max_len"],
            ["banned", "禁选下标集合", "list / tuple / set / frozenset / None",
             "每个下标属于 [0, n-1]，可重复、无序"],
        ],
        widths=[2.2, 3.2, 5.2, 5.0],
        font_size=9,
    )
    body(
        doc,
        "其中 banned 为 None 时等价于空集合。允许空数组，此时没有可行子数组，返回不可行"
        "结果；允许 min_len 大于数组长度，同样返回不可行结果。这样的约定把“参数非法”和"
        "“参数合法但无解”区分开，便于分别测试。",
    )
    caption(doc, "表 1-3  输出字段说明")
    add_table(
        doc,
        ["字段", "类型", "可行时（status=\"ok\"）", "不可行时（status=\"none\"）"],
        [
            ["status", "str", "\"ok\"", "\"none\""],
            ["total", "int / None", "最大子数组和", "None"],
            ["start", "int / None", "子数组起始下标", "None"],
            ["end", "int / None", "子数组结束下标", "None"],
            ["length", "int / None", "子数组长度", "None"],
            ["subarray", "list[int]", "nums[start:end+1] 的切片副本", "[]"],
        ],
        widths=[2.4, 3.0, 5.2, 5.0],
        font_size=9,
    )

    heading(doc, "1.4 问题特点与测试难点", 2)
    body(
        doc,
        "该问题形式上接近经典的“最大连续子数组和”，但增加了长度约束和禁选约束，"
        "输入之间会相互影响，测试难点主要体现在以下五个方面：",
    )
    bullet(doc, "约束交互：min_len、max_len 与 banned 共同决定可行子数组集合。一个段是否"
                "可行，既取决于段长，也取决于禁选位置，不能把三个参数分开测试。")
    bullet(doc, "择优规则：和最大、长度更短、起点更小三级排序，同和、同长、不同起点的"
                "组合容易出现预期值歧义。")
    bullet(doc, "不可行场景：空数组、全部下标禁选、min_len 大于数组长度、禁选后每段长度"
                "不足，都会返回不可行结果，但触发路径不同。")
    bullet(doc, "全负数：不能把“最大和”误写成 0，必须返回负数最大值。")
    bullet(doc, "副本语义：subarray 必须是切片副本，修改返回值不能影响输入数组。")
    body(
        doc,
        "针对上述难点，本实践先建立“禁选切段—段内枚举—全局择优”的问题模型，再用"
        "等价类、边界值、决策表和场景法设计黑盒用例，最后用控制流图指导白盒用例，"
        "避免只测普通数组而漏掉约束组合。",
    )


def section_2(doc):
    heading(doc, "二、被测程序设计", 1)
    heading(doc, "2.1 开发方式", 2)
    body(
        doc,
        "本实践按课程要求使用大语言模型生成被测代码。生成时给出完整题目描述、输入输出"
        "契约和异常约定，要求代码包含输入校验、禁选分段、前缀和、择优比较和结果构造，"
        "并附带 docstring。生成后人工逐条对照规则复核，重点检查空数组、全负数、全部禁选、"
        "min_len 大于数组长度、max_len 大于数组长度、同和同长不同起点等情形；同时统一"
        "异常类型和错误信息，最终形成 194 行、5 个函数的版本。",
    )

    heading(doc, "2.2 总体设计", 2)
    body(doc, "程序分为四步，数据流如图 2-1 所示。")
    body(
        doc,
        "（1）输入校验与规范化：检查 nums、min_len、max_len、banned 的类型和取值，"
        "拒绝非法输入；把 nums 复制为 list，把 banned 规范化为 set。",
        first_indent=True,
    )
    body(
        doc,
        "（2）禁选分段：扫描数组，把被禁选下标之间的可用元素切成若干连续段。"
        "若某段长度小于 min_len，则该段不可能产生可行解。",
    )
    body(
        doc,
        "（3）段内求解：对每个长度不小于 min_len 的段，用前缀和枚举所有长度在 "
        "[min_len, max_len] 内的子数组，记录段内最优候选。",
    )
    body(
        doc,
        "（4）全局择优：按 (total, -length, -start) 字典序比较所有段的候选，得到唯一"
        "最优解；无候选则返回不可行结果。",
    )
    body(
        doc,
        "时间复杂度为 O(n × (max_len-min_len+1))，空间复杂度为 O(n)。对于课程实践的"
        "数据规模，清晰性和可测试性比极致优化更重要；若需要线性时间，可进一步使用"
        "单调队列优化，但这不是本实践的重点。",
    )

    heading(doc, "2.3 函数结构", 2)
    caption(doc, "表 2-1  被测程序的函数结构")
    add_table(
        doc,
        ["函数", "行数", "职责", "关键逻辑"],
        [
            ["_validate_inputs", "39", "校验并规范化输入",
             "类型检查、范围检查、禁选下标检查"],
            ["_build_segments", "25", "按禁选下标切分连续段",
             "维护 current_start，遇到禁选下标闭合当前段"],
            ["_best_in_segment", "35", "求单个段内的最优候选",
             "前缀和、start/length 双重循环、key 比较"],
            ["_none_result", "11", "构造不可行结果字典", "固定六个字段"],
            ["max_subarray_with_bans", "47", "主函数",
             "校验→分段→段内求解→全局择优→构造结果"],
        ],
        widths=[4.0, 1.6, 4.4, 5.6],
        font_size=9,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "2.4 核心代码", 2)
    body(
        doc,
        "下面给出四段核心代码。完整源代码见项目文件 src/max_subarray.py，"
        "以下代码为节选，保持与完整源代码一致的逻辑。",
    )
    caption(doc, "代码 2-1  输入校验与规范化")
    add_code_block(
        doc,
        """def _validate_inputs(nums, min_len, max_len, banned):
    if not isinstance(nums, (list, tuple)):
        raise TypeError("nums 必须是整数数组（list 或 tuple）")
    if any(isinstance(x, bool) or not isinstance(x, int) for x in nums):
        raise TypeError("nums 中的元素必须全部为整数")

    if not isinstance(min_len, int) or isinstance(min_len, bool):
        raise TypeError("min_len 必须是整数")
    if not isinstance(max_len, int) or isinstance(max_len, bool):
        raise TypeError("max_len 必须是整数")
    if min_len < 1:
        raise ValueError("min_len 必须大于等于 1")
    if max_len < min_len:
        raise ValueError("max_len 不能小于 min_len")

    if banned is None:
        banned = ()
    if not isinstance(banned, (list, tuple, set, frozenset)):
        raise TypeError("banned 必须是 list、tuple、set 或 frozenset")

    n = len(nums)
    for index in banned:
        if not isinstance(index, int) or isinstance(index, bool):
            raise TypeError("banned 中的下标必须全部为整数")
        if index < 0 or index >= n:
            raise ValueError(f"禁选下标 {index} 超出数组范围 [0, {n - 1}]")
    return list(nums), min_len, max_len, set(banned)""",
        font_size=8.4,
    )
    caption(doc, "代码 2-2  按禁选下标切分连续段")
    add_code_block(
        doc,
        """def _build_segments(nums, banned):
    segments = []
    current_start = None
    for index in range(len(nums)):
        if index in banned:
            if current_start is not None:
                segments.append((current_start, index - 1))
                current_start = None
        else:
            if current_start is None:
                current_start = index
    if current_start is not None:
        segments.append((current_start, len(nums) - 1))
    return segments""",
        font_size=8.4,
    )
    caption(doc, "代码 2-3  段内前缀和与枚举")
    add_code_block(
        doc,
        """def _best_in_segment(nums, seg_start, seg_end, min_len, max_len):
    seg_length = seg_end - seg_start + 1
    if seg_length < min_len:
        return None

    prefix = [0] * (seg_length + 1)
    for offset in range(seg_length):
        prefix[offset + 1] = prefix[offset] + nums[seg_start + offset]

    best, best_key = None, None
    last_start = seg_end - min_len + 1
    for start in range(seg_start, last_start + 1):
        max_length_here = min(max_len, seg_end - start + 1)
        for length in range(min_len, max_length_here + 1):
            end = start + length - 1
            total = prefix[end - seg_start + 1] - prefix[start - seg_start]
            key = (total, -length, -start)
            if best_key is None or key > best_key:
                best_key, best = key, (total, start, end, length)
    return best""",
        font_size=8.4,
    )
    caption(doc, "代码 2-4  主函数的全局择优")
    add_code_block(
        doc,
        """def max_subarray_with_bans(nums, min_len, max_len, banned=None):
    nums, min_len, max_len, banned = _validate_inputs(
        nums, min_len, max_len, banned
    )
    if not nums:
        return _none_result()

    segments = _build_segments(nums, banned)
    best, best_key = None, None
    for seg_start, seg_end in segments:
        candidate = _best_in_segment(
            nums, seg_start, seg_end, min_len, max_len
        )
        if candidate is None:
            continue
        total, start, end, length = candidate
        key = (total, -length, -start)
        if best_key is None or key > best_key:
            best_key, best = key, candidate

    if best is None:
        return _none_result()

    total, start, end, length = best
    return {
        "status": "ok",
        "total": total,
        "start": start,
        "end": end,
        "length": length,
        "subarray": list(nums[start:end + 1]),
    }""",
        font_size=8.4,
    )

    heading(doc, "2.5 关键设计说明", 2)
    body(
        doc,
        "（1）为什么先分段：禁选下标把数组切成若干互不相通的连续段，任何合法子数组都"
        "不能跨段。先分段可以把全局问题分解为若干独立的段内问题，避免在枚举时反复判断"
        "禁选下标。",
    )
    body(
        doc,
        "（2）为什么用前缀和：段内枚举的候选数量为 O((seg_length-min_len+1)×"
        "(max_len-min_len+1))，若每次用 sum 重新求和，复杂度会额外乘以子数组长度。"
        "前缀和把每个候选的求和降为 O(1)。",
    )
    body(
        doc,
        "（3）为什么用 (total, -length, -start) 作为 key：该元组按字典序比较，恰好实现"
        "“和最大 → 长度更短 → 起点更小”。由于同一组 (start, length) 唯一对应一个子数组，"
        "最优解唯一。",
    )
    body(
        doc,
        "（4）为什么复制：_validate_inputs 返回 list(nums) 的副本，结果中的 subarray 又"
        "用 list(nums[start:end+1]) 构造，因此调用方修改返回值不会影响输入数组，符合"
        "“切片副本”的约定。",
    )
    body(
        doc,
        "（5）为什么显式校验：题目没有规定非法输入的行为。若静默接受非法输入，测试预期"
        "会变得不确定；统一抛出 TypeError/ValueError 后，异常测试可以用 pytest.raises "
        "精确断言，也便于区分“参数错误”和“参数合法但无解”。",
    )


def section_3(doc):
    heading(doc, "三、黑盒测试用例设计", 1)
    heading(doc, "3.1 设计方法概述", 2)
    body(
        doc,
        "黑盒测试只依据题目描述，不关心代码实现。本实践综合使用四种方法：等价类划分"
        "保证“每一类输入至少覆盖一次”；边界值分析补充“边界及其邻域”；决策表覆盖"
        "“择优规则的组合”；场景法覆盖“典型业务流程”。四类方法互相补充，共设计 52 条"
        "黑盒用例。为便于阅读，表中使用如下缩写：{ok, total, start, end, length, "
        "[subarray]} 表示可行结果，{none} 表示不可行结果。",
    )

    heading(doc, "3.2 等价类划分", 2)
    body(
        doc,
        "按输入条件划分有效等价类和无效等价类，如表 3-1 所示。有效等价类覆盖正常数组、"
        "空数组、全负数组、单元素、含零、禁选分段、全部禁选等情形；无效等价类覆盖类型"
        "错误、范围错误和禁选下标错误。",
    )
    caption(doc, "表 3-1  输入等价类表")
    add_table(
        doc,
        ["输入条件", "有效等价类（编号）", "无效等价类（编号）"],
        [
            ["nums",
             "非空整数数组（V1）；空数组（V2）；全负数组（V3）；单元素（V4）；含零（V5）",
             "非数组/字符串（I1）；含非整数（I2）；含布尔值（I3）"],
            ["min_len",
             "1 ≤ min_len ≤ n（V6）；min_len > n（V7）",
             "0 或负数（I4）；非整数/布尔（I5）"],
            ["max_len",
             "min_len ≤ max_len ≤ n（V8）；max_len > n（V9）",
             "max_len < min_len（I6）；非整数/布尔（I7）"],
            ["banned",
             "空集合/None（V10）；部分内部下标（V11）；全部下标（V12）；含重复或无序（V13，白盒补充）",
             "越界（I8）；负数（I9）；含非整数（I10）；非容器（I11）"],
        ],
        widths=[2.4, 7.2, 6.0],
        font_size=9,
    )

    doc.add_page_break()
    caption(doc, "表 3-2  有效等价类测试用例")
    add_table(
        doc,
        ["编号", "nums", "min_len", "max_len", "banned", "预期输出", "覆盖"],
        [
            ["EP-01", "[1, -2, 3, 4, -1, 5]", "1", "6", "[]",
             "{ok, 11, 2, 5, 4, [3, 4, -1, 5]}", "V1"],
            ["EP-02", "[7]", "1", "1", "[]", "{ok, 7, 0, 0, 1, [7]}", "V4"],
            ["EP-03", "[-3, -1, -5]", "1", "3", "[]", "{ok, -1, 1, 1, 1, [-1]}", "V3"],
            ["EP-04", "[0, 0, 5, 0]", "1", "4", "[]", "{ok, 5, 2, 2, 1, [5]}", "V5"],
            ["EP-05", "[1, 10, 3, 4]", "1", "4", "[1]", "{ok, 7, 2, 3, 2, [3, 4]}", "V11"],
            ["EP-06", "[1, 2, 3]", "1", "3", "None", "{ok, 6, 0, 2, 3, [1, 2, 3]}", "V10"],
            ["EP-07", "[]", "1", "1", "[]", "{none}", "V2"],
            ["EP-08", "[1, 2]", "3", "4", "[]", "{none}", "V7"],
            ["EP-09", "[1, 2, 3]", "1", "3", "[0, 1, 2]", "{none}", "V12"],
            ["EP-10", "[-5, -2, -8]", "1", "3", "[1]", "{ok, -5, 0, 0, 1, [-5]}", "V3, V11"],
            ["EP-11", "[10**9, -10**9, 10**9]", "1", "2", "[]",
             "{ok, 10**9, 0, 0, 1, [10**9]}", "V1"],
            ["EP-12", "[5, -100, 4, 6, -100, 7]", "1", "2", "[1, 4]",
             "{ok, 10, 2, 3, 2, [4, 6]}", "V11"],
        ],
        widths=[1.2, 3.7, 1.5, 1.5, 1.3, 5.0, 1.4],
        font_size=8.5,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.CENTER],
    )

    caption(doc, "表 3-3  无效等价类测试用例")
    add_table(
        doc,
        ["编号", "输入", "预期异常", "覆盖", "说明"],
        [
            ["EP-13", "nums=\"123\"", "TypeError: nums", "I1", "nums 不是数组"],
            ["EP-14", "nums=[1, 2.5]", "TypeError: 整数", "I2", "元素不是整数"],
            ["EP-15", "nums=[1, True]", "TypeError: 整数", "I3", "布尔值不是合法整数"],
            ["EP-16", "[1], min_len=0", "ValueError: min_len", "I4", "最小长度小于 1"],
            ["EP-17", "[1], min_len=-1", "ValueError: min_len", "I4", "最小长度为负"],
            ["EP-18", "[1, 2], min_len=2, max_len=1", "ValueError: max_len", "I6",
             "最大长度小于最小长度"],
            ["EP-19", "[1, 2, 3], banned=[3]", "ValueError: 禁选下标", "I8", "下标越界"],
            ["EP-20", "[1, 2, 3], banned=[-1]", "ValueError: 禁选下标", "I9", "下标为负"],
            ["EP-21", "[1, 2], banned=[0.5]", "TypeError: 整数", "I10", "下标不是整数"],
            ["EP-22", "[1], banned=\"0\"", "TypeError: banned", "I11", "banned 不是容器"],
            ["EP-23", "[1], min_len=True", "TypeError: min_len", "I5", "布尔值不是合法整数"],
            ["EP-24", "[1], max_len=2.0", "TypeError: max_len", "I7", "最大长度不是整数"],
            ["EP-25", "nums=None", "TypeError: nums", "I1", "nums 为 None"],
        ],
        widths=[1.2, 5.2, 3.4, 1.2, 4.6],
        font_size=8.5,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.LEFT],
    )

    doc.add_page_break()
    heading(doc, "3.3 边界值分析", 2)
    body(
        doc,
        "边界值分析重点选取长度、下标和段长的上下边界。长度边界包括 min_len-1（非法）、"
        "min_len、min_len+1、max_len-1、max_len、max_len+1；下标边界包括 -1（非法）、0、"
        "n-1、n（非法）；段长边界包括 min_len-1（不可行）、min_len、min_len+1。"
        "此外还覆盖 max_len 大于数组长度、min_len 等于可用段长等组合边界。",
    )
    caption(doc, "表 3-4  边界值测试用例")
    add_table(
        doc,
        ["编号", "边界类型", "输入（nums, min_len, max_len, banned）", "预期输出"],
        [
            ["BV-01", "长度下界 min=max=1", "[5, -2, 7], 1, 1, []", "{ok, 7, 2, 2, 1, [7]}"],
            ["BV-02", "长度上界 min=max=n", "[1, -2, 3, 4], 4, 4, []",
             "{ok, 6, 0, 3, 4, [1, -2, 3, 4]}"],
            ["BV-03", "min=max=2", "[1, 2, 3, 4], 2, 2, []", "{ok, 7, 2, 3, 2, [3, 4]}"],
            ["BV-04", "max_len > n", "[1, 2, 3], 1, 10, []", "{ok, 6, 0, 2, 3, [1, 2, 3]}"],
            ["BV-05", "禁选首下标", "[1, 2, 3], 1, 3, [0]", "{ok, 5, 1, 2, 2, [2, 3]}"],
            ["BV-06", "禁选尾下标", "[1, 2, 3], 1, 3, [2]", "{ok, 3, 0, 1, 2, [1, 2]}"],
            ["BV-07", "相邻禁选", "[1, 2, 3, 4], 1, 4, [1, 2]", "{ok, 4, 3, 3, 1, [4]}"],
            ["BV-08", "禁选后段长不足", "[1, 2, 3], 2, 3, [1]", "{none}"],
            ["BV-09", "min_len 等于可用段长", "[1, 2, 9], 1, 2, [1]", "{ok, 9, 2, 2, 1, [9]}"],
            ["BV-10", "max_len 等于可用段长", "[1, 2, 3], 2, 3, [0]", "{ok, 5, 1, 2, 2, [2, 3]}"],
            ["BV-11", "禁选后仅剩单元素", "[9, 8, 7], 1, 3, [0, 2]", "{ok, 8, 1, 1, 1, [8]}"],
            ["BV-12", "空禁选集合", "[1, 2], 1, 2, []", "{ok, 3, 0, 1, 2, [1, 2]}"],
        ],
        widths=[1.2, 4.2, 5.6, 4.6],
        font_size=8.8,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "3.4 决策表法", 2)
    body(
        doc,
        "择优规则可以抽象为三个条件和一个动作：C1 候选和大于当前最优和；C2 候选和等于"
        "当前最优和且候选长度更短；C3 候选和、长度均与当前最优相同且候选起点更小。"
        "动作 A1 表示替换当前最优，A2 表示保持当前最优。决策表如表 3-5 所示，其中“—”"
        "表示无关项。",
    )
    caption(doc, "表 3-5  择优规则决策表")
    add_table(
        doc,
        ["规则", "C1 和更大", "C2 同和更短", "C3 同和同长起点更小", "动作", "测试用例"],
        [
            ["R1", "T", "—", "—", "A1 替换", "DT-01"],
            ["R2", "F", "T", "—", "A1 替换", "DT-02"],
            ["R3", "F", "F", "T", "A1 替换", "DT-03"],
            ["R4", "F", "F", "F", "A2 保持", "DT-04"],
        ],
        widths=[1.4, 2.4, 2.8, 4.2, 2.4, 2.2],
        font_size=9,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER] * 6,
    )
    caption(doc, "表 3-6  决策表测试用例")
    add_table(
        doc,
        ["编号", "输入（nums, min_len, max_len, banned）", "预期输出", "验证规则"],
        [
            ["DT-01", "[10, -1, -1, -1], 1, 4, []", "{ok, 10, 0, 0, 1, [10]}", "R1 和更大"],
            ["DT-02", "[2, -1, -1, 2], 1, 4, []", "{ok, 2, 0, 0, 1, [2]}", "R2 同和更短"],
            ["DT-03", "[1, 2, -5, 1, 2], 1, 5, []", "{ok, 3, 0, 1, 2, [1, 2]}",
             "R3 同和同长起点更小"],
            ["DT-04", "[-2, -2], 1, 2, []", "{ok, -2, 0, 0, 1, [-2]}", "R2/R3 全负同和"],
        ],
        widths=[1.4, 6.0, 4.8, 3.4],
        font_size=8.8,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "3.5 场景法", 2)
    body(
        doc,
        "场景法从业务流程出发，覆盖禁选分段、全负、不可行、多段择优等典型情形。"
        "表 3-7 中的 6 个场景与等价类、边界值用例互为补充。",
    )
    caption(doc, "表 3-7  场景测试用例")
    add_table(
        doc,
        ["编号", "场景", "输入（nums, min_len, max_len, banned）", "预期输出"],
        [
            ["SC-01", "禁选三段，中间段最优", "[5, -100, 4, 6, -100, 7], 1, 2, [1, 4]",
             "{ok, 10, 2, 3, 2, [4, 6]}"],
            ["SC-02", "禁选切掉峰值", "[1, 2, 3], 1, 3, [2]", "{ok, 3, 0, 1, 2, [1, 2]}"],
            ["SC-03", "全负含禁选", "[-1, -2, -3], 1, 2, [1]", "{ok, -1, 0, 0, 1, [-1]}"],
            ["SC-04", "唯一元素被禁选", "[1], 1, 1, [0]", "{none}"],
            ["SC-05", "禁选后只剩一段", "[1, 2, 3, 4], 2, 3, [1]", "{ok, 7, 2, 3, 2, [3, 4]}"],
            ["SC-06", "多段同和取短", "[2, -9, 1, 1], 1, 2, [1]", "{ok, 2, 0, 0, 1, [2]}"],
        ],
        widths=[1.4, 4.2, 5.8, 4.2],
        font_size=8.8,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "3.6 输出契约测试", 2)
    body(
        doc,
        "除了验证“算得对”，还要验证“返回得对”。输出契约测试检查字段完整性、类型、"
        "空值、切片副本和输入不被修改等约定，共 5 条用例。",
    )
    caption(doc, "表 3-8  输出契约测试用例")
    add_table(
        doc,
        ["编号", "检查点", "输入", "预期"],
        [
            ["CO-01", "字段完整性", "[1, 2, 3], 1, 3, []", "恰好 6 个字段，类型正确"],
            ["CO-02", "不可行字段", "[1], 1, 1, [0]", "5 个业务字段为 None，subarray=[]"],
            ["CO-03", "subarray 副本", "[1, 2, 3], 1, 3, []", "修改 subarray 不影响 nums"],
            ["CO-04", "输入不被修改", "[3, -1, 2], 1, 3, []", "nums 与调用前一致"],
            ["CO-05", "tuple 输入", "(1, 2, 3), 1, 3, None", "subarray 为 list"],
        ],
        widths=[1.4, 3.4, 5.6, 5.2],
        font_size=8.8,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "3.7 黑盒测试小结", 2)
    body(
        doc,
        "黑盒测试共 52 条用例：有效等价类 12 条、无效等价类 13 条、边界值 12 条、"
        "决策表 4 条、场景法 6 条、输出契约 5 条。用例编号 EP、BV、DT、SC、CO 与测试"
        "代码中的 pytest.param id 一一对应，便于从报告追溯到代码。黑盒测试的优势是从"
        "需求出发，不依赖实现；局限是无法保证覆盖所有分支，因此还需要白盒测试补充。",
    )


def section_4(doc):
    heading(doc, "四、白盒测试用例设计", 1)
    heading(doc, "4.1 控制流图与圈复杂度", 2)
    body(doc, "主函数的控制流图如图 4-1 所示。")
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(ASSETS / "fig_cfg.png"), width=Cm(12.5))
    figure_caption(doc, "图 4-1  主函数控制流图")
    body(
        doc,
        "白盒测试依据源代码的控制流。先画出主函数控制流图（图 4-1），计算圈复杂度，"
        "再按语句覆盖、判定覆盖、条件覆盖、基本路径和循环测试五个层面设计用例；"
        "同时用独立暴力实现作为测试预言，避免“用被测程序验证被测程序”。",
    )
    body(
        doc,
        "主函数包含 5 个判定节点：D1 nums 为空、D2 段循环、D3 候选为空、D4 候选优于"
        "当前最优、D5 最优为空。按 McCabe 公式，主函数的圈复杂度 V(G)=5+1=6；"
        "把输入校验的异常路径计入模块级控制流，则 V(G)=7。D4 是复合条件，条件覆盖"
        "会单独测试其中的两个原子条件，但在圈复杂度计算中按一个判定节点计。本文按 "
        "7 条基本路径设计，覆盖所有判定分支以及循环零次、一次、多次的情况。",
    )
    caption(doc, "表 4-1  基本路径测试用例")
    add_table(
        doc,
        ["路径", "输入（nums, min_len, max_len, banned）", "路径说明", "预期输出"],
        [
            ["P-01", "[], 1, 1, []", "D1=T，直接返回不可行", "{none}"],
            ["P-02", "[1, 2], 1, 2, [0, 1]", "D1=F，D2 循环 0 次，D5=T", "{none}"],
            ["P-03", "[1, 2], 2, 2, [0]", "D2 循环 1 次，D3=T，D5=T", "{none}"],
            ["P-04", "[1, 2, 3], 1, 3, []", "D2 1 次，D3=F，D4 A=T，D5=F",
             "{ok, 6, 0, 2, 3, [1, 2, 3]}"],
            ["P-05", "[1, -9, 5, -9, 3], 1, 1, [1, 3]", "D2 3 次，D4 先 A=T 后 B=T",
             "{ok, 5, 2, 2, 1, [5]}"],
            ["P-06", "[5, -9, 1, -9, 3], 1, 1, [1, 3]", "D2 3 次，D4 先 A=T 后 A=F、B=F",
             "{ok, 5, 0, 0, 1, [5]}"],
            ["P-07", "[1], 0, 1, []", "输入校验异常路径", "ValueError"],
        ],
        widths=[1.2, 5.4, 5.6, 3.4],
        font_size=8.5,
        aligns=[WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "4.2 语句覆盖", 2)
    body(
        doc,
        "语句覆盖要求程序中每条可执行语句至少执行一次。本实践通过黑盒用例、白盒路径"
        "用例和辅助函数直接测试共同覆盖全部语句，最终语句覆盖率为 100%。代表性覆盖"
        "关系如表 4-2 所示。",
    )
    caption(doc, "表 4-2  语句覆盖设计")
    add_table(
        doc,
        ["语句块", "位置", "覆盖用例"],
        [
            ["输入校验与异常", "_validate_inputs", "EP-13～EP-25、P-07"],
            ["禁选分段", "_build_segments", "S-01～S-09、P-02～P-06"],
            ["前缀和构造", "_best_in_segment", "TestBestInSegment 全部、P-04～P-06"],
            ["段内枚举与择优", "_best_in_segment", "TestBestInSegment 全部、P-04～P-06"],
            ["全局择优", "max_subarray_with_bans", "P-04～P-06"],
            ["不可行结果构造", "_none_result", "EP-07～EP-09、P-01～P-03"],
            ["可行结果与切片", "max_subarray_with_bans", "EP-01～EP-06、P-04～P-06"],
        ],
        widths=[3.6, 4.6, 7.4],
        font_size=9,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "4.3 判定覆盖", 2)
    body(
        doc,
        "判定覆盖要求每个判定的真、假分支都至少执行一次。主函数的 5 个判定和输入校验"
        "中的判定均设计了真、假用例，如表 4-3 所示。",
    )
    caption(doc, "表 4-3  判定覆盖设计")
    add_table(
        doc,
        ["判定", "真分支用例", "假分支用例", "说明"],
        [
            ["D1 if not nums", "EP-07 / P-01", "EP-01 / P-04", "空数组直接返回"],
            ["D2 段循环", "0 次：P-02", "1 次：P-04；多次：P-05", "循环零次、一次、多次"],
            ["D3 if candidate is None", "P-03", "P-04", "段长不足时跳过"],
            ["D4a best_key is None", "P-04", "P-05", "首个候选"],
            ["D4b key > best_key", "P-05", "P-06", "后续更优/更差"],
            ["D5 if best is None", "P-01 / P-02 / P-03", "P-04", "无可行解"],
            ["输入校验判定", "EP-13～EP-25", "EP-01～EP-12", "13 类非法输入"],
        ],
        widths=[4.6, 4.6, 3.8, 2.6],
        font_size=8.8,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    doc.add_page_break()
    heading(doc, "4.4 条件覆盖", 2)
    body(
        doc,
        "条件覆盖要求复合条件中的每个原子条件都取到真、假两种结果。例如 "
        "`not isinstance(min_len, int) or isinstance(min_len, bool)` 中，前者为真时"
        "min_len 是字符串，后者为真时 min_len 是布尔值，二者不能互相替代。主要原子"
        "条件的覆盖情况如表 4-4 所示。",
    )
    caption(doc, "表 4-4  条件覆盖设计")
    add_table(
        doc,
        ["复合条件", "原子条件", "真用例", "假用例"],
        [
            ["nums 类型检查", "not isinstance(nums, (list, tuple))", "EP-13 / EP-25", "EP-01"],
            ["nums 元素检查", "any(布尔或非整数)", "EP-14 / EP-15", "EP-01"],
            ["min_len 类型检查", "not isinstance(min_len, int) / isinstance(min_len, bool)",
             "EP-23", "EP-01"],
            ["max_len 类型检查", "not isinstance(max_len, int) / isinstance(max_len, bool)",
             "EP-24", "EP-01"],
            ["min_len 范围", "min_len < 1", "EP-16 / EP-17", "EP-01"],
            ["max_len 范围", "max_len < min_len", "EP-18", "EP-01"],
            ["banned 为 None", "banned is None", "EP-06", "EP-01"],
            ["banned 类型检查", "not isinstance(banned, ...)", "EP-22", "EP-01"],
            ["下标类型检查", "not isinstance(index, int) / isinstance(index, bool)",
             "EP-21", "EP-01"],
            ["下标范围", "index < 0 / index >= n", "EP-20 / EP-19", "EP-01"],
            ["段内择优", "best_key is None / key > best_key", "P-04 / P-05", "P-06"],
        ],
        widths=[3.4, 6.2, 3.0, 3.0],
        font_size=8.6,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
    )

    heading(doc, "4.5 循环测试", 2)
    body(
        doc,
        "循环测试关注循环执行的零次、一次和多次边界。对于 `_build_segments` 的扫描循环，"
        "空数组对应零次，单元素对应一次，多元素对应多次；对于 `_best_in_segment` 的"
        "start 循环和 length 循环，分别用“段长等于 min_len”“max_len 等于 min_len”"
        "构造一次循环，用更大的段和更大的 max_len 构造多次循环。具体用例见表 4-5。",
    )
    caption(doc, "表 4-5  循环测试设计")
    add_table(
        doc,
        ["循环", "0 次", "1 次", "多次"],
        [
            ["_build_segments 扫描循环", "S-01 空数组", "S-02 单元素", "S-03 / S-06"],
            ["_validate_inputs 禁选循环", "EP-06 / banned=None", "EP-19", "EP-09 / S-09"],
            ["_best_in_segment 外层 start", "—（提前返回）",
             "段长 = min_len（单候选）", "多候选用例"],
            ["_best_in_segment 内层 length", "—（至少执行一次）",
             "max_len = min_len（单长度）", "多长度用例"],
            ["主函数段循环", "P-02 全部禁选", "P-04 单段", "P-05 / P-06 多段"],
        ],
        widths=[4.4, 3.4, 4.4, 3.4],
        font_size=8.6,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "4.6 测试预言", 2)
    body(
        doc,
        "测试预言（oracle）用来判断被测程序的结果是否正确。本实践在白盒测试中实现了一个"
        "与被测代码完全独立的暴力版本：直接双重循环枚举所有 start/end，用 sum 求和，"
        "用 any 检查禁选，用同样的 (total, -length, -start) key 比较。它不调用被测程序的"
        "任何辅助函数，从而避免“自己验证自己”。核心代码如下：",
    )
    caption(doc, "代码 4-1  独立暴力测试预言")
    add_code_block(
        doc,
        """def _brute_force(nums, min_len, max_len, banned):
    best_key, best = None, None
    for start in range(len(nums)):
        for end in range(start, len(nums)):
            length = end - start + 1
            if length < min_len or length > max_len:
                continue
            if any(i in banned for i in range(start, end + 1)):
                continue
            total = sum(nums[start:end + 1])
            key = (total, -length, -start)
            if best_key is None or key > best_key:
                best_key, best = key, (total, start, end, length)
    if best is None:
        return none_result()
    total, start, end, length = best
    return ok_result(total, start, end, length,
                     list(nums[start:end + 1]))""",
        font_size=8.4,
    )
    body(
        doc,
        "随机用例使用固定随机种子 20261204，共生成 200 组输入：n 在 0～8 之间，元素在"
        "[-9, 9] 之间，min_len 在 1～max(n,1) 之间，max_len 在 min_len～max(min_len,n)"
        "之间，banned 以 25% 概率包含每个下标。这样既覆盖空数组、全负、全部禁选，也"
        "覆盖段长不足和多段择优。每组输入都与暴力预言逐字段比较。",
    )

    heading(doc, "4.7 白盒测试小结", 2)
    body(
        doc,
        "白盒测试共 63 条用例：输入校验 17 条、分段 9 条、段内求解 7 条、基本路径 8 条、"
        "循环边界 5 条、条件覆盖 9 条、测试预言 6 条、结果契约 2 条。最终语句覆盖率 100%，"
        "分支覆盖率 100%。需要强调的是，100% 覆盖只说明每条语句和每个分支都执行过，"
        "不说明预期值一定正确；因此本实践同时使用独立测试预言和黑盒预期输出进行交叉"
        "验证。",
    )


def section_5(doc):
    heading(doc, "五、pytest 自动化测试实现", 1)
    heading(doc, "5.1 项目结构与配置", 2)
    body(
        doc,
        "项目采用“被测代码放 src、测试代码放 tests、共享配置放项目根目录”的组织方式。"
        "pytest.ini 指定测试目录、测试文件命名、导入路径、标记注册和输出选项；"
        "pythonpath = src 使得测试文件可以直接 import max_subarray。",
    )
    caption(doc, "代码 5-1  pytest.ini")
    add_code_block(
        doc,
        """[pytest]
testpaths = tests
python_files = test_*.py
pythonpath = src
addopts = -ra --strict-markers
disable_test_id_escaping_and_forfeit_all_rights_to_community_support = true
markers =
    blackbox: 黑盒测试用例
    whitebox: 白盒测试用例
    smoke: 冒烟测试
    boundary: 边界值测试
    exception: 异常输入测试
    regression: 回归测试
    flaky: pytest-rerunfailures 重跑标记""",
        font_size=8.4,
    )
    body(
        doc,
 "其中 --strict-markers 要求所有自定义标记必须注册，避免拼写错误导致标记失效；"
        "disable_test_id_escaping... 使中文用例 id 在终端中正常显示，便于阅读测试报告。",
    )

    heading(doc, "5.2 Fixture 设计", 2)
    body(
        doc,
        "多个测试都需要“调用被测函数”和“准备典型数组”，因此把重复逻辑抽到 "
        "conftest.py 的 Fixture 中。call Fixture 负责补齐 max_len 并调用被测函数；"
        "typical_array 提供一组最大子数组为 [3, 4, -1, 5] 的典型输入。Fixture 由 "
        "pytest 自动注入，测试函数只需把 Fixture 名称写入参数。除 tests/conftest.py "
        "的 function 级 Fixture 外，optional_examples/conftest.py 还演示了 module "
        "作用域、Fixture 依赖、yield 清理和 @pytest.mark.usefixtures。",
    )
    caption(doc, "代码 5-2  conftest.py")
    add_code_block(
        doc,
        """import pytest

from max_subarray import max_subarray_with_bans


@pytest.fixture
def call():
    \"\"\"返回一个简化调用的函数，未指定 max_len 时默认取数组长度。\"\"\"

    def _call(nums, min_len=1, max_len=None, banned=None):
        if max_len is None:
            max_len = max(len(nums), 1)
        return max_subarray_with_bans(nums, min_len, max_len, banned)

    return _call


@pytest.fixture
def typical_array():
    \"\"\"典型混合数组，最大子数组为 [3, 4, -1, 5]。\"\"\"
    return [1, -2, 3, 4, -1, 5]""",
        font_size=8.4,
    )

    heading(doc, "5.3 参数化测试", 2)
    body(
        doc,
        "等价类、边界值和决策表用例的输入结构相同，使用 @pytest.mark.parametrize "
        "可以只用一个测试函数承载多组数据。每组数据用 pytest.param 包装，id 字段"
        "给出可读的中文用例名，执行报告会显示“EP-01 普通混合数组”而不是 "
        "nums0-min_len0-max_len0。",
    )
    caption(doc, "代码 5-3  参数化测试示例")
    add_code_block(
        doc,
        """@pytest.mark.parametrize(
    ("nums", "min_len", "max_len", "banned", "expected"),
    [
        pytest.param(
            [1, -2, 3, 4, -1, 5], 1, 6, [],
            ok_result(11, 2, 5, 4, [3, 4, -1, 5]),
            id="EP-01 普通混合数组",
        ),
        pytest.param(
            [-3, -1, -5], 1, 3, [],
            ok_result(-1, 1, 1, 1, [-1]),
            id="EP-03 全负数组",
        ),
    ],
)
def test_valid_equivalence_classes(
    self, call, nums, min_len, max_len, banned, expected
):
    assert call(nums, min_len, max_len, banned) == expected""",
        font_size=8.4,
    )

    heading(doc, "5.4 异常测试", 2)
    body(
        doc,
        "非法输入不应返回普通结果，而应抛出 TypeError 或 ValueError。pytest.raises "
        "既检查异常类型，也用 match 检查错误信息中的关键字；异常抛出后，后面的"
        "result 断言不会执行，测试自然通过。",
    )
    caption(doc, "代码 5-4  异常测试示例")
    add_code_block(
        doc,
        """with pytest.raises(exc_type, match=match):
    max_subarray_with_bans(nums, min_len, max_len, banned)""",
        font_size=8.6,
    )

    heading(doc, "5.5 标记与筛选", 2)
    body(
        doc,
        "黑盒测试文件使用模块级 pytestmark = pytest.mark.blackbox，白盒测试文件使用 "
        "pytest.mark.whitebox；关键场景额外标记 smoke，随机交叉验证标记 regression。"
        "这样可以在不同阶段选择执行范围：冒烟阶段只跑 smoke，回归阶段跑全部或"
        "regression。此外，optional_examples/test_marks.py 还演示了内置的 skip、"
        "skipif、xfail 和 filterwarnings，用于控制测试执行状态。",
    )
    caption(doc, "代码 5-5  自定义标记")
    add_code_block(
        doc,
        """pytestmark = pytest.mark.blackbox


class TestScenario:
    @pytest.mark.smoke
    def test_banned_splits_array_and_middle_segment_wins(self, call):
        result = call([5, -100, 4, 6, -100, 7], 1, 2, [1, 4])
        assert result == ok_result(10, 2, 3, 2, [4, 6])""",
        font_size=8.4,
    )
    body(doc, "常用筛选命令如下：")
    add_code_block(
        doc,
        """pytest -v -m blackbox
pytest -v -m whitebox
pytest -v -m smoke
pytest -v -m regression""",
        font_size=8.6,
    )

    heading(doc, "5.6 白盒测试代码的组织", 2)
    body(
        doc,
        "白盒测试需要访问私有辅助函数，因此测试文件直接导入 _validate_inputs、"
        "_build_segments、_best_in_segment 和 _none_result。测试类按覆盖目标划分："
        "TestValidateInputs、TestBuildSegments、TestBestInSegment、TestMainPaths、"
        "TestLoopBoundaries、TestConditionCoverage、TestReferenceOracle 和 "
        "TestResultContract，使“每条用例为哪个覆盖目标服务”一目了然。",
    )
    caption(doc, "代码 5-6  白盒测试的导入与组织")
    add_code_block(
        doc,
        """from max_subarray import (
    _best_in_segment,
    _build_segments,
    _none_result,
    _validate_inputs,
    max_subarray_with_bans,
)

pytestmark = pytest.mark.whitebox


class TestBuildSegments:
    @pytest.mark.parametrize(
        ("nums", "banned", "expected"),
        [
            pytest.param([], set(), [], id="S-01 空数组循环0次"),
            pytest.param([1, 2, 3], {1}, [(0, 0), (2, 2)], id="S-06 中间禁选"),
        ],
    )
    def test_segment_patterns(self, nums, banned, expected):
        assert _build_segments(nums, banned) == expected""",
        font_size=8.4,
    )

    heading(doc, "5.7 测试代码规模", 2)
    caption(doc, "表 5-1  测试代码规模")
    add_table(
        doc,
        ["文件", "行数", "用例数", "主要内容"],
        [
            ["tests/test_blackbox.py", "373", "52", "等价类、边界值、决策表、场景、契约"],
            ["tests/test_whitebox.py", "355", "63", "语句、判定、条件、路径、循环、预言"],
            ["tests/conftest.py", "27", "—", "call、typical_array 两个 Fixture"],
            ["tests/helpers.py", "29", "—", "ok_result、none_result 结果构造"],
            ["pytest.ini", "14", "—", "测试路径、标记、显示配置"],
            ["合计", "798", "115", "—"],
        ],
        widths=[4.8, 2.0, 2.2, 6.6],
        font_size=9,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.LEFT],
    )
    body(
        doc,
        "另有 optional_examples 演示代码 146 行，专门用于展示 Fixture 作用域、yield "
        "清理、skip/skipif/xfail/filterwarnings、pytest 钩子以及 pytest-mock、"
        "pytest-rerunfailures 等特性，不计入上述 798 行和 115 条正式用例。",
    )

    heading(doc, "5.8 执行命令", 2)
    body(doc, "完整执行、分类执行和覆盖率统计的命令如下：")
    add_code_block(
        doc,
        """# 执行全部测试
pytest -v

# 只执行黑盒测试
pytest -v -m blackbox

# 只执行白盒测试
pytest -v -m whitebox

# 统计语句与分支覆盖率
pytest --cov=src --cov-branch --cov-report=term-missing

# 演示 Fixture、mark 与插件
pytest optional_examples -v
pytest optional_examples -n 2
pytest optional_examples --html=optional_examples/report.html --self-contained-html""",
        font_size=8.6,
    )

    heading(doc, "5.9 插件与进阶特性实践", 2)
    body(
        doc,
        "除 pytest 本体外，本实践还使用了 5 个常用插件。插件安装后，pytest 会自动发现"
        "并注册对应的命令行选项、Fixture、钩子或标记，不需要修改被测代码。参数化、"
        "Fixture、mark、钩子与插件的对应位置如表 5-2 所示。配置方面，pytest.ini 负责"
        "声明式配置（测试路径、文件命名、导入路径、标记注册、默认参数），conftest.py "
        "负责 Fixture 和 pytest 钩子；两者配合，既不需要在每个测试文件里重复配置，也"
        "可以在收集阶段动态调整用例。",
    )
    caption(doc, "表 5-2  pytest 特性与代码位置")
    add_table(
        doc,
        ["特性", "使用位置", "说明"],
        [
            ["参数化",
             "tests/test_blackbox.py、tests/test_whitebox.py",
             "@pytest.mark.parametrize、pytest.param(id=...)"],
            ["Fixture",
             "tests/conftest.py、optional_examples/conftest.py",
             "call、typical_array；function/module 作用域、依赖、yield、usefixtures"],
            ["Mark",
             "pytest.ini、tests/test_*.py、optional_examples/test_marks.py",
             "blackbox/whitebox/smoke/regression；skip/skipif/xfail/filterwarnings"],
            ["Hook",
             "optional_examples/conftest.py",
             "pytest_collection_modifyitems：收集阶段把 smoke 用例排到前面"],
            ["插件",
             "requirements.txt、optional_examples/test_plugins.py",
             "pytest-cov、pytest-html、pytest-xdist、pytest-rerunfailures、pytest-mock"],
        ],
        widths=[2.4, 6.0, 7.2],
        font_size=8.6,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT],
    )
    caption(doc, "表 5-3  插件用途与执行命令")
    add_table(
        doc,
        ["插件", "用途", "命令或用法"],
        [
            ["pytest-cov", "统计语句与分支覆盖率",
             "pytest --cov=src --cov-branch"],
            ["pytest-html", "生成可视化 HTML 报告",
             "pytest --html=report.html --self-contained-html"],
            ["pytest-xdist", "多进程并行执行",
             "pytest -n 2"],
            ["pytest-rerunfailures", "失败后自动重跑",
             "@pytest.mark.flaky(reruns=2) 或 --reruns 2"],
            ["pytest-mock", "Mock、spy、patch",
             "mocker.spy(...)、mocker.patch(...)"],
            ["pytest 钩子（内置）", "收集阶段修改用例顺序",
             "pytest_collection_modifyitems(config, items)"],
            ["JUnit XML（内置）", "生成 XML 测试报告",
             "pytest --junitxml=report.xml"],
        ],
        widths=[3.4, 4.8, 7.4],
        font_size=8.6,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT,
                WD_ALIGN_PARAGRAPH.LEFT],
    )
    caption(doc, "代码 5-7  插件与进阶标记示例")
    add_code_block(
        doc,
        """# Fixture 作用域与 yield 清理
@pytest.fixture(scope="module")
def module_resource():
    return {"used": 0}

@pytest.fixture
def managed_resource(tmp_path):
    path = tmp_path / "demo.txt"
    path.write_text("demo", encoding="utf-8")
    yield {"path": path, "closed": False}
    path.unlink(missing_ok=True)

# skip / skipif / xfail / filterwarnings
@pytest.mark.skip(reason="演示 skip")
def test_skip():
    ...

@pytest.mark.skipif(sys.platform == "darwin", reason="演示 skipif")
def test_skipif():
    ...

@pytest.mark.xfail(reason="演示 xfail", strict=True)
def test_xfail():
    ...

@pytest.mark.filterwarnings("error::DeprecationWarning")
def test_filterwarnings():
    ...

# pytest-mock
def test_mocker_spy(mocker):
    spy = mocker.spy(module, "add")
    assert add(2, 3) == 5
    spy.assert_called_once_with(2, 3)

# pytest-rerunfailures
@pytest.mark.flaky(reruns=2, reruns_delay=0)
def test_rerun_until_pass():
    ...

# pytest 钩子：收集阶段把 smoke 用例排到前面
def pytest_collection_modifyitems(config, items):
    items.sort(key=lambda item: 0 if item.get_closest_marker("smoke") else 1)""",
        font_size=8.2,
    )
    body(
        doc,
        "optional_examples 不参与正式 115 条用例统计。单独执行 "
        "pytest optional_examples -v 的结果为 11 passed、2 skipped、1 xfailed、"
        "1 rerun；执行 pytest optional_examples -n 2 可验证并行；执行 "
        "--html=... 和 --junitxml=... 可分别生成 HTML 和 XML 报告。插件演示在 "
        "Python 3.9.6、pytest 8.4.2 环境下验证，正式 115 条用例在 Python 3.12.16、"
        "pytest 9.2.0 下执行。optional_examples/conftest.py 中的 "
        "pytest_collection_modifyitems 钩子演示了收集阶段修改用例顺序；如果需要"
        "自定义命令行参数，还可以在 conftest.py 中实现 pytest_addoption 钩子。",
    )


def section_6(doc):
    heading(doc, "六、动态测试执行与结果", 1)
    heading(doc, "6.1 执行环境", 2)
    caption(doc, "表 6-1  测试执行环境")
    add_table(
        doc,
        ["项目", "配置"],
        [
            ["操作系统", "macOS（darwin）"],
            ["Python", "3.12.16"],
            ["pytest", "9.2.0"],
            ["pytest-cov", "7.1.0"],
            ["coverage", "7.18.0"],
            ["被测代码", "max_subarray.py，194 行"],
            ["测试代码", "798 行（含 Fixture、辅助函数和配置）"],
            ["用例总数", "115 条"],
        ],
        widths=[4.6, 11.0],
        font_size=9.2,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "6.2 执行结果", 2)
    body(
        doc,
        "在项目根目录执行 pytest，共收集 115 条用例，全部通过，无失败、无跳过、"
        "无错误，耗时约 0.15 秒。汇总如表 6-2 所示，用例分布如图 6-1 所示。",
    )
    caption(doc, "表 6-2  测试执行结果汇总")
    add_table(
        doc,
        ["指标", "结果"],
        [
            ["collected", "115"],
            ["passed", "115"],
            ["failed", "0"],
            ["skipped", "0"],
            ["error", "0"],
            ["耗时", "约 0.15 s"],
        ],
        widths=[6.0, 9.6],
        font_size=9.2,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.LEFT],
    )
    caption(doc, "代码 6-1  pytest 执行输出")
    add_code_block(
        doc,
        """$ pytest -q
........................................................................ [ 62%]
...........................................                              [100%]
============================= 115 passed in 0.15s ==============================""",
        font_size=8.2,
    )
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(4)
    p.paragraph_format.space_after = Pt(2)
    p.paragraph_format.keep_with_next = True
    run = p.add_run()
    run.add_picture(str(ASSETS / "fig_distribution.png"), width=Cm(14.2))
    figure_caption(doc, "图 6-1  测试用例按设计方法分布")

    heading(doc, "6.3 覆盖率统计", 2)
    body(
        doc,
        "使用 pytest-cov 的 --cov-branch 选项同时统计语句覆盖和分支覆盖。被测文件共 80 "
        "条语句、52 个分支，全部执行，语句覆盖率和分支覆盖率均为 100%，没有遗漏行或"
        "部分分支。",
    )
    caption(doc, "表 6-3  覆盖率统计")
    add_table(
        doc,
        ["文件", "语句", "分支", "覆盖率"],
        [
            ["src/max_subarray.py", "80 / 80", "52 / 52", "100%"],
        ],
        widths=[6.0, 3.2, 3.2, 3.2],
        font_size=9.2,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.CENTER, WD_ALIGN_PARAGRAPH.CENTER],
    )
    caption(doc, "代码 6-2  覆盖率输出")
    add_code_block(
        doc,
        """Name                  Stmts   Miss Branch BrPart  Cover   Missing
-----------------------------------------------------------------
src/max_subarray.py      80      0     52      0   100%
-----------------------------------------------------------------
TOTAL                    80      0     52      0   100%""",
        font_size=8.4,
    )

    heading(doc, "6.4 分标记执行结果", 2)
    body(
        doc,
        "按标记分别执行，黑盒 52 条、白盒 63 条、冒烟 1 条、回归 1 条均全部通过，"
        "说明测试分类清晰，筛选功能正常。",
    )
    caption(doc, "表 6-4  分标记执行结果")
    add_table(
        doc,
        ["标记", "用例数", "结果"],
        [
            ["blackbox", "52", "52 passed"],
            ["whitebox", "63", "63 passed"],
            ["smoke", "1", "1 passed"],
            ["regression", "1", "1 passed"],
        ],
        widths=[5.2, 4.0, 6.4],
        font_size=9.2,
        aligns=[WD_ALIGN_PARAGRAPH.LEFT, WD_ALIGN_PARAGRAPH.CENTER,
                WD_ALIGN_PARAGRAPH.LEFT],
    )

    heading(doc, "6.5 结果分析", 2)
    body(
        doc,
        "（1）功能正确性：115 条用例覆盖了题目描述中的全部规则，包括长度上下界、禁选"
        "分段、同和取短、同和同长取小起点、不可行结果、全负数最大值和切片副本。最终"
        "全部通过，未发现被测程序的功能缺陷。",
    )
    body(
        doc,
        "（2）测试预言的作用：在调试测试用例阶段，曾有 3 条用例失败。复核后确认不是"
        "被测程序错误，而是手工推算预期值时漏掉了更长的同和子数组或更靠后的候选。"
        "使用独立暴力预言重新计算后，修正了这 3 条预期值。这说明“预期值错误”是测试"
        "阶段的常见风险，独立 oracle 能有效降低这种风险。",
    )
    body(
        doc,
        "（3）覆盖率的局限：100% 语句覆盖和分支覆盖只说明代码“被执行过”，不说明"
        "“执行结果都正确”，也不说明“所有输入组合都被覆盖”。例如，随机预言只覆盖 "
        "n≤8 的小规模输入，更大的数组、极端性能场景、并发或外部依赖都没有测试；"
        "此外没有进行变异测试，无法量化测试用例的缺陷检出能力。",
    )
    body(
        doc,
        "（4）改进方向：后续可以补充大规模随机测试、边界性能测试和变异测试；"
        "若需要线性时间复杂度，可以把段内枚举改为单调队列优化，并增加相应的"
        "对照测试。",
    )


def section_7(doc):
    heading(doc, "七、测试用例设计之体会", 1)
    body(
        doc,
        "通过本次实践，我对测试用例设计有三点体会。",
    )
    body(
        doc,
        "第一，测试用例设计首先是问题建模。等价类和边界值能把输入空间压缩为有限代表点，"
        "但本题的 min_len、max_len 与 banned 会相互影响：一个段是否可行，既取决于段长，"
        "也取决于禁选位置。只有先建立“禁选切段—段内枚举—全局择优”的模型，才能识别"
        "“段长不足”“全部禁选”“同和同长不同起点”等关键情形，否则容易只测普通数组"
        "而漏掉约束组合。",
    )
    body(
        doc,
        "第二，黑盒与白盒不是二选一，而是互补。黑盒从需求出发，能发现“实现正确但不符合"
        "规则”的问题；白盒从控制流出发，能补齐异常分支、循环零次/一次/多次等黑盒不易"
        "想到的路径。本实践把语句覆盖率和分支覆盖率都推到 100%，但 100% 覆盖不等于没有"
        "缺陷，它只说明“每行、每个分支都执行过”，不说明“每个预期都正确”。因此我同时"
        "使用独立的暴力实现作为测试预言，对 200 组随机输入交叉验证；调试阶段正是它帮助"
        "我发现 3 条手工推算错误的预期值。",
    )
    body(
        doc,
        "第三，测试代码也是代码，需要可读、可维护、可追溯。Fixture 抽出了重复的调用"
        "准备，parametrize 让一条测试函数承载多组数据，pytest.raises 把异常变成可断言"
        "的结果，自定义 mark 支持按黑盒、白盒、冒烟、回归筛选。用例编号 EP-01、BV-03、"
        "P-05 与报告表格一一对应，使“设计—实现—执行—报告”形成闭环。",
    )
    body(
        doc,
        "总之，测试用例设计的核心不是“堆数量”，而是用最小的代表集覆盖最大的风险空间，"
        "并让每条用例都能说明“为什么这样设计、覆盖了什么、失败了说明什么”。这次实践"
        "让我从“验证程序能跑”转向“设计能暴露错误的输入”，也让我理解了测试左移和"
        "可追溯性对软件质量的实际意义。",
    )


def appendices(doc):
    heading(doc, "附录 A  被测程序完整源代码", 1)
    body(doc, "文件：src/max_subarray.py，共 194 行。", first_indent=False)
    add_code_block(
        doc,
        (ROOT / "src/max_subarray.py").read_text(encoding="utf-8"),
        font_size=7.5,
        line_numbers=True,
        max_lines=40,
    )

    heading(doc, "附录 B  黑盒测试完整代码", 1)
    body(doc, "文件：tests/test_blackbox.py，共 373 行，52 条用例。", first_indent=False)
    add_code_block(
        doc,
        (ROOT / "tests/test_blackbox.py").read_text(encoding="utf-8"),
        font_size=7.3,
        line_numbers=True,
        max_lines=42,
    )

    heading(doc, "附录 C  白盒测试完整代码", 1)
    body(doc, "文件：tests/test_whitebox.py，共 355 行，63 条用例。", first_indent=False)
    add_code_block(
        doc,
        (ROOT / "tests/test_whitebox.py").read_text(encoding="utf-8"),
        font_size=7.3,
        line_numbers=True,
        max_lines=42,
    )

    heading(doc, "附录 D  Fixture、辅助函数与配置", 1)
    body(doc, "文件：tests/conftest.py，共 27 行。", first_indent=False)
    add_code_block(
        doc,
        (ROOT / "tests/conftest.py").read_text(encoding="utf-8"),
        font_size=7.6,
        line_numbers=True,
        max_lines=40,
    )
    body(doc, "文件：tests/helpers.py，共 29 行。", first_indent=False)
    add_code_block(
        doc,
        (ROOT / "tests/helpers.py").read_text(encoding="utf-8"),
        font_size=7.6,
        line_numbers=True,
        max_lines=40,
    )
    body(doc, "文件：pytest.ini，共 14 行。", first_indent=False)
    add_code_block(
        doc,
        (ROOT / "pytest.ini").read_text(encoding="utf-8"),
        font_size=7.6,
        line_numbers=True,
        max_lines=40,
    )

    heading(doc, "附录 E  汇报口述要点", 1)
    body(
        doc,
        "本附录把汇报时最常问的三组问题整理成口述提纲，可直接配合第五、六章使用。",
        first_indent=False,
    )

    heading(doc, "E.1  目的与项目概览", 2)
    body(
        doc,
        "这次实践的目的不是只写代码，而是完整走一遍“问题建模 → 测试用例设计 → "
        "pytest 自动化 → 动态执行 → 结果分析”。被测问题有 4 个输入、1 个字典输出，"
        "内部有分段、前缀和、双重循环；黑盒 52 条、白盒 63 条，共 115 条，语句和"
        "分支覆盖率都是 100%。",
    )

    heading(doc, "E.2  怎么运行自己的测试：只测一块、排除其他块", 2)
    body(
        doc,
        "项目分三块：黑盒 tests/test_blackbox.py、白盒 tests/test_whitebox.py、"
        "进阶演示 optional_examples/。只测一块时，最直接的是指定文件；也可以按 mark "
        "筛选；只测一条时用 nodeid 或 -k；先确认范围用 --collect-only。",
    )
    add_code_block(
        doc,
        """# 全部
pytest -v

# 只测黑盒 / 只测白盒
pytest tests/test_blackbox.py
pytest tests/test_whitebox.py
pytest -m blackbox
pytest -m whitebox

# 只测一条 / 只测某个编号
pytest tests/test_blackbox.py::TestScenario::test_banned_splits_array_and_middle_segment_wins
pytest -k "EP-01"

# 只测插件演示
pytest optional_examples

# 排除某一块
pytest --ignore=tests/test_whitebox.py
pytest -m "blackbox and not smoke"
pytest -k "not smoke"

# 先看会跑什么，不真正执行
pytest --collect-only -q""",
        font_size=8.2,
    )
    body(
        doc,
        "比如只想测黑盒，不跑白盒和 optional_examples，就用 pytest tests/test_blackbox.py "
        "或 pytest -m blackbox；如果只想测 EP-01，就用 pytest -k \"EP-01\"。",
    )

    heading(doc, "E.3  插件、钩子、配置", 2)
    body(
        doc,
        "插件方面：pytest-cov 统计语句/分支覆盖率；pytest-html 生成 HTML 报告；"
        "pytest-xdist 多进程并行；pytest-rerunfailures 失败重跑；pytest-mock 做 "
        "spy/patch；JUnit XML 由 pytest 内置支持。",
    )
    body(
        doc,
        "钩子方面：conftest.py 是 pytest 的本地插件/hook 容器，pytest 会自动发现。"
        "optional_examples/conftest.py 里的 pytest_collection_modifyitems 在收集阶段"
        "把 smoke 用例排到前面；常见钩子还有 pytest_configure、pytest_addoption，"
        "以及 Fixture 的 setup/teardown。",
    )
    body(
        doc,
        "配置方面：pytest.ini 负责声明式配置——testpaths 指定目录，python_files 指定"
        "命名，pythonpath 让测试能 import 被测代码，addopts 设置默认参数，markers "
        "注册标记并配合 --strict-markers。conftest.py 负责 Fixture 和钩子，不需要在"
        "每个测试文件里重复 import。",
    )

    heading(doc, "E.4  Mark、参数化、Fixture", 2)
    body(
        doc,
        "Mark：文件级用 pytestmark = pytest.mark.blackbox；单条用 @pytest.mark.smoke；"
        "执行用 -m，组合用 and/or/not；按名字用 -k；排除文件用 --ignore；先看收集用 "
        "--collect-only。",
    )
    add_code_block(
        doc,
        """pytest -m blackbox
pytest -m whitebox
pytest -m smoke
pytest -m "blackbox and not smoke"
pytest -k "EP-01"
pytest -k "not smoke\"""",
        font_size=8.4,
    )
    body(
        doc,
        "参数化：@pytest.mark.parametrize 把一组输入/预期传给同一个测试函数，"
        "pytest.param 的 id 会显示在报告里；一个函数被拆成多条独立用例，失败时能"
        "定位到具体数据。",
    )
    add_code_block(
        doc,
        """@pytest.mark.parametrize(
    ("nums", "min_len", "max_len", "banned", "expected"),
    [
        pytest.param(
            [1, -2, 3, 4, -1, 5], 1, 6, [],
            ok_result(11, 2, 5, 4, [3, 4, -1, 5]),
            id="EP-01 普通混合数组",
        ),
        pytest.param(
            [-3, -1, -5], 1, 3, [],
            ok_result(-1, 1, 1, 1, [-1]),
            id="EP-03 全负数组",
        ),
    ],
)
def test_valid_equivalence_classes(
    self, call, nums, min_len, max_len, banned, expected
):
    assert call(nums, min_len, max_len, banned) == expected""",
        font_size=8.2,
    )
    body(
        doc,
        "Fixture：@pytest.fixture 把函数变成 fixture；测试参数写 fixture 名，pytest "
        "自动注入；call 封装调用，typical_array 提供典型数据；默认 function 作用域，"
        "每个测试拿到新实例；yield 前准备、后清理；usefixtures 只取副作用不取返回值。",
    )
    add_code_block(
        doc,
        """@pytest.fixture
def call():
    def _call(nums, min_len=1, max_len=None, banned=None):
        if max_len is None:
            max_len = max(len(nums), 1)
        return max_subarray_with_bans(nums, min_len, max_len, banned)
    return _call""",
        font_size=8.4,
    )
    body(
        doc,
        "一句话总结：参数化解决多组数据复用，Fixture 解决准备/清理，mark 解决分类"
        "筛选，插件解决覆盖率/报告/并行/重跑/Mock，钩子和 pytest.ini 解决配置和"
        "执行流程。",
    )


def main():
    doc = setup_document()
    cover(doc)
    toc_pages = {}
    toc_file = ROOT / "report_assets" / "toc_pages.json"
    if toc_file.exists():
        toc_pages = json.loads(toc_file.read_text(encoding="utf-8"))
    toc_page(doc, toc_pages)
    section_1(doc)
    section_2(doc)
    section_3(doc)
    section_4(doc)
    section_5(doc)
    section_6(doc)
    section_7(doc)
    doc.save(OUT)
    print(f"saved: {OUT}")


if __name__ == "__main__":
    main()


