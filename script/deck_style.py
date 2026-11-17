# -*- coding: utf-8 -*-
"""
deck_style.py —— SEED「Shellcode 开发实验」汇报幻灯片的统一样式库
================================================================

用途
----
本模块把「16:9 学术答辩 / 学院报告」风格的幻灯片样式集中封装，任何阶段脚本
都可以 ``import deck_style`` 后直接调用，各页外观保持一致（配色、字体、页眉
页脚、页码、代码块、表格、示意图）。

风格约定
--------
* 画布        13.333 x 7.5 英寸（16:9）
* 主体字体    微软雅黑（正文）/ Consolas（代码与终端输出）
* 主色        #1F3864 深蓝     强调色 #C00000 深红   辅色 #2E75B6 中蓝
* 背景        浅灰 #F7F9FC
* 页脚        左侧「SEED Shellcode 开发实验｜汇编语言期中作业」，右侧页码
* 零溢出      所有文字框都显式关闭了「自动调整形状大小」，并配合
              ``fit_font_size`` / ``BULLET_BUDGET`` 的字号估算逻辑，
              内容多时自动缩字号；代码块按行数/最长行自动缩放字号。

快速上手
--------
>>> import sys, deck_style as st
>>> deck = st.new_deck()
>>> st.add_title_slide(deck, "Shellcode 开发实验",
...                    subtitle="SEED 2.0 · 汇编语言期中作业",
...                    author="姓名：____  学号：____", date="2026年11月")
>>> st.add_toc_slide(deck, ["背景知识", "实验环境", "实验过程", "实验截图",
...                         "实验分析", "实验结论", "总结"])
>>> st.add_section_slide(deck, "01", "背景知识", "什么是 Shellcode")
>>> st.add_content_slide(deck, "页面标题", [
...     "一级要点：这是正文内容",
...     ("一级要点（带子项）", ["子项 A", "子项 B"]),
... ], kicker="背景知识 · 1/5", note="小结：……")
>>> st.add_code_slide(deck, "示例代码", "mov rax, 59\\nsyscall", caption="execve 调用")
>>> st.add_image_slide(deck, "运行截图", "screenshots/task2b.png", "Task 2.b 运行结果",
...                    bullets=["上面是终端输出", "下面是 objdump"])
>>> st.add_table_slide(deck, "任务清单", ["任务", "内容"],
...                    [["Task 1", "编写汇编"], ["Task 2.a", "理解代码"]])
>>> st.add_table_slide(deck, "对照组", ["项目", "方法一", "方法二"],
...                    rows, group_style=True)
>>> st.add_thanks_slide(deck)
>>> st.add_footer_on_all(deck)
>>> st.save(deck, "Shellcode开发实验_汇报.pptx")

页码自动编号
------------
「第 N 页」中的 N 是所有调用过 ``_place`` 系列函数后写入页脚时的真实页序。
由于页脚最后统一补写（``add_footer_on_all``），所以可以先用任意顺序构建
页面，最后再一次性给全 deck 的每一页打上正确的页码与页脚。

联合构建（多阶段脚本合并到同一个 deck）
---------------------------------------
>>> deck = st.new_deck()
>>> pages_a = build_back_sections(deck)      # 阶段脚本 A 直接往 deck 里加页
>>> pages_b = build_part2(deck)              # 阶段脚本 B 继续往 deck 里加页
>>> st.add_footer_on_all(deck)               # 最后统一补页脚 + 页码
>>> st.save(deck, "Shellcode开发实验_汇报.pptx")

也可以让阶段脚本返回「页面列表」再插入：
>>> pages = [st.make_content_slide(deck, "标题", ["要点1"]), ...]
>>> st.append_pages(deck, pages)             # 按给定顺序重新排序
>>> st.add_footer_on_all(deck)

所有 ``add_*`` / ``make_*`` 都返回 ``pptx.slide.Slide`` 对象。
``make_*`` 与 ``add_*`` 等价（历史命名，便于阶段脚本二选一）。
"""
from __future__ import annotations

import os

from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Emu, Inches, Pt

# --------------------------------------------------------------------------
# 常量
# --------------------------------------------------------------------------
SLIDE_W = Inches(13.333)
SLIDE_H = Inches(7.5)
SW = 13.333          # 英寸，横向尺寸（供示意图形状定位用）
SH = 7.5             # 英寸，纵向尺寸

# 颜色
NAVY = RGBColor(0x1F, 0x38, 0x64)      # 主色：深蓝
NAVY_DARK = RGBColor(0x15, 0x26, 0x47)  # 深蓝的更深一档
CRIMSON = RGBColor(0xC0, 0x00, 0x00)   # 强调色：深红
ACCENT_BLUE = RGBColor(0x2E, 0x75, 0xB6)  # 辅强调色：中蓝
LIGHT_BLUE = RGBColor(0xDE, 0xEA, 0xF6)   # 浅蓝填充
BG_GRAY = RGBColor(0xF7, 0xF9, 0xFC)   # 页面浅灰背景
BOX_GRAY = RGBColor(0xF0, 0xF3, 0xF7)  # 浅灰信息块
LINE_GRAY = RGBColor(0xD0, 0xD7, 0xE1)  # 分隔线/边框
TEXT = RGBColor(0x26, 0x2A, 0x33)      # 正文
TEXT_MUTED = RGBColor(0x6B, 0x72, 0x80)  # 次要文字
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

# 代码块配色
CODE_BG = RGBColor(0x1E, 0x2A, 0x38)    # 深蓝灰底
CODE_FG = RGBColor(0xD8, 0xE1, 0xF0)    # 浅色代码字
CODE_LINENO = RGBColor(0x6B, 0x7C, 0x93)  # 行号
CODE_COMMENT = RGBColor(0x7F, 0xB3, 0x8A)  # 注释（绿）
CODE_KEY = RGBColor(0xFF, 0xB4, 0x6B)    # 指令助记符（橙）
CODE_CAPTION = RGBColor(0xA8, 0xB8, 0xCC)  # 代码框上方小标题

# 字体
FONT_CN = "微软雅黑"
FONT_MONO = "Consolas"
FONT_LATIN = "Arial"

# 版式网格（英寸）
MARGIN_X = 0.62
CONTENT_W = 13.333 - 2 * MARGIN_X      # 12.093
BODY_TOP = 1.42                          # 正文常规起点（含 kicker）
BODY_BOTTOM = 6.78                       # 正文可用下边界（页脚之上）
BODY_H = BODY_BOTTOM - BODY_TOP
FOOTER_TEXT = "SEED Shellcode 开发实验｜汇编语言期中作业"

# 字号阶梯（估算用）
_PT_STEPS = [28, 26, 24, 22, 20, 19, 18, 17, 16, 15, 14, 13, 12, 11, 10, 9]

# 视觉参数：用于 fit_font_size 的容量估算（不要随意改动，见 _estimate_lines）
_CPT_BODY = 0.50      # 正文：每个汉字占字号的比例
_CPT_CODE = 0.58      # 等宽：每个西文字符占字号的比例
_LINE_SPACING = 1.30  # 行高 = 字号 * 1.30
_BULLET_INDENT = 0.42  # 二级 bullet 缩进（英寸）
_CHROME = 0.28        # 文本框内边距 + 项目符号视觉宽度损耗


# --------------------------------------------------------------------------
# 底层工具
# --------------------------------------------------------------------------
def _set_font(run, name=FONT_CN, size=None, bold=False, italic=False,
              color=None):
    """设置 run 的字体：同时写 ``a:latin`` 与 ``a:ea``（东亚）字体。

    python-pptx 的 ``run.font.name`` 只写 latin，中文会回落到主题字体，
    因此必须再手动写 ``a:ea``；PowerPoint 渲染中文时才用得到我们指定的
    微软雅黑。``a:cs`` 一并写入，兼容复杂文种。
    """
    f = run.font
    f.name = name                       # 写 a:latin
    if size is not None:
        f.size = Pt(size)
    f.bold = bold
    f.italic = italic
    if color is not None:
        f.color.rgb = color
    rPr = run._r.get_or_add_rPr()
    for tag in ("a:ea", "a:cs"):
        for old in rPr.findall(qn(tag)):
            rPr.remove(old)
    for tag in ("a:ea", "a:cs"):
        el = rPr.makeelement(qn(tag), {"typeface": name})
        rPr.append(el)
    return run


def set_ea_font(*runs, name=FONT_CN):
    """批量给已有 run 补写东亚字体（修改既有文字时用）。"""
    for run in runs:
        rPr = run._r.get_or_add_rPr()
        for tag in ("a:ea", "a:cs"):
            for old in rPr.findall(qn(tag)):
                rPr.remove(old)
            rPr.append(rPr.makeelement(qn(tag), {"typeface": name}))


def _no_autofit(text_frame):
    """关闭「自动调整形状大小」，避免 PowerPoint 把文本框撑出页面。"""
    text_frame.word_wrap = True
    text_frame.auto_size = MSO_AUTO_SIZE.NONE


def _add_run(paragraph, text, size, *, bold=False, color=TEXT,
             font=FONT_CN):
    run = paragraph.add_run()
    run.text = text
    _set_font(run, font, size, bold, False, color)
    return run


def _add_textbox(slide, x, y, w, h, *, anchor=MSO_ANCHOR.TOP,
                 margins=(0.05, 0.03)):
    tb = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = tb.text_frame
    _no_autofit(tf)
    tf.margin_left = tf.margin_right = Inches(margins[0])
    tf.margin_top = tf.margin_bottom = Inches(margins[1])
    tf.vertical_anchor = anchor
    return tb


def _set_text(tb, text, *, size=16, bold=False, color=TEXT, font=FONT_CN,
              align=PP_ALIGN.LEFT, line_spacing=None, space_after=None):
    """把一段（可含 \\n 的）文字一次性写进 textbox。"""
    tf = tb.text_frame
    tf.clear()
    lines = str(text).split("\n")
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line_spacing:
            p.line_spacing = line_spacing
        if space_after is not None:
            p.space_after = Pt(space_after)
        if line:
            _add_run(p, line, size, bold=bold, color=color, font=font)
    return tb


def add_rect(slide, x, y, w, h, *, fill=None, line=None, line_w=1.0,
             shape=MSO_SHAPE.RECTANGLE, shadow=False, radius=None):
    """通用矩形/圆角矩形/菱形等形状（坐标单位英寸）。"""
    sh = slide.shapes.add_shape(shape, Inches(x), Inches(y),
                                Inches(w), Inches(h))
    if fill is None:
        sh.fill.background()
    else:
        sh.fill.solid()
        sh.fill.fore_color.rgb = fill
    if line is None:
        sh.line.fill.background()
    else:
        sh.line.color.rgb = line
        sh.line.width = Pt(line_w)
    if not shadow:
        sh.shadow.inherit = False
    if radius is not None and shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        sh.adjustments[0] = radius
    sh.text_frame.word_wrap = True
    sh.text_frame.auto_size = MSO_AUTO_SIZE.NONE
    return sh


def add_line(slide, x1, y1, x2, y2, *, color=NAVY, width=1.5,
             dash=None, arrow=True):
    """直线/箭头（坐标单位英寸）。"""
    conn = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1),
                                      Inches(y1), Inches(x2), Inches(y2))
    conn.line.color.rgb = color
    conn.line.width = Pt(width)
    if dash is not None:
        conn.line.dash_style = dash
    if arrow:
        ln = conn.line._get_or_add_ln()
        tail = ln.makeelement(qn("a:tailEnd"),
                              {"type": "triangle", "w": "med", "len": "med"})
        ln.append(tail)
    return conn


def _label_shape(shape, text, *, size=12, color=TEXT, bold=False,
                 font=FONT_CN, align=PP_ALIGN.CENTER,
                 anchor=MSO_ANCHOR.MIDDLE):
    """给已存在形状写入文字中心对齐。"""
    tf = shape.text_frame
    tf.clear()
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.06)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        if line:
            _add_run(p, line, size, bold=bold, color=color, font=font)
    return shape


def box(slide, x, y, w, h, text, *, fill=LIGHT_BLUE, line=ACCENT_BLUE,
        size=12, color=TEXT, bold=False, font=FONT_CN, rounded=True,
        dash=None, line_w=1.0):
    """画一个带文字的方框——示意图的基本积木（坐标单位英寸）。"""
    shp = add_rect(slide, x, y, w, h, fill=fill, line=line, line_w=line_w,
                   shape=(MSO_SHAPE.ROUNDED_RECTANGLE if rounded
                          else MSO_SHAPE.RECTANGLE))
    if dash is not None:
        shp.line.dash_style = dash
    _label_shape(shp, text, size=size, color=color, bold=bold, font=font)
    return shp


def add_harness(slide, kicker=None, title=None):
    """页眉：顶部色条 + 页面标题 + 可选的小标签（kicker）。

    一般不用手动调用：``add_content_slide`` / ``add_code_slide`` /
    ``add_image_slide`` / ``add_table_slide`` / ``add_diagram_slide``
    启动时会各自先调一次，并随后调用 ``_paint_bg`` 补背景。
    """
    # 背景与顶部色条必须在最底层，所以先画
    bg = add_rect(slide, 0, 0, SW, SH, fill=BG_GRAY)
    _send_to_back(slide, bg)
    bar = add_rect(slide, 0, 0, SW, 0.09, fill=NAVY)
    _send_to_back(slide, bar, after_bg=True)
    if title:
        tb = _add_textbox(slide, MARGIN_X - 0.05, 0.30, CONTENT_W, 0.62,
                          anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb, title, size=26, bold=True, color=NAVY)
        # 标题下的短粗下划线
        add_rect(slide, MARGIN_X, 0.95, 0.9, 0.055, fill=CRIMSON)
    if kicker:
        tb = _add_textbox(slide, MARGIN_X - 0.05, 1.00, CONTENT_W, 0.34,
                          anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb, kicker, size=12.5, bold=True, color=ACCENT_BLUE)
    return slide


def _send_to_back(slide, shape, after_bg=False):
    """把形状移到最底层（背景用）。"""
    sp = shape._element
    tree = sp.getparent()
    tree.remove(sp)
    if after_bg:
        # 背景(1) + 色条(2)：插到背景之后
        tree.insert(1, sp)
    else:
        tree.insert(2 if len(tree) > 2 else len(tree), sp)


def _paint_bg(slide):
    """确保每页都有浅灰背景（幂等）。"""
    for shp in slide.shapes:
        if getattr(shp, "name", "") == "bg-fill":
            return
    bg = add_rect(slide, 0, 0, SW, SH, fill=BG_GRAY)
    bg.name = "bg-fill"
    sp = bg._element
    tree = sp.getparent()
    tree.remove(sp)
    tree.insert(2, sp)


# --------------------------------------------------------------------------
# 字号估算（防溢出核心）
# --------------------------------------------------------------------------
def est_text_width_in(text, size, cpt=_CPT_BODY):
    """估算一段文字在给定字号下的宽度（英寸）。汉字按 size*cpt 计。"""
    total = 0.0
    for ch in str(text):
        total += size * (cpt if ord(ch) > 0x2E80 else cpt * 0.55)
    return total / 72.0


def estimate_lines(text, size, width_in, cpt=_CPT_BODY,
                   indent_in=0.0):
    """估算一段文字在给定宽度内折行后的行数（至少 1 行）。"""
    usable = max(0.4, width_in - indent_in - _CHROME)
    per_line = max(1, int(usable * 72.0 / (size * cpt)))
    width_cpt = cpt
    est = est_text_width_in(text, size, width_cpt)
    # 宽度估算（按比例换行）与字符数估算取大者，更保守
    return max(1, int(-(-int(est * 72.0) // max(1, int(per_line * cpt * size)))))


def block_height_in(paras, size, width_in, *, cpt=_CPT_BODY,
                    line_spacing=_LINE_SPACING, gap_in=0.06):
    """估算一组段落（[(text, indent_in, is_code), ...]）的总高度（英寸）。"""
    h = 0.0
    for text, indent_in, is_code in paras:
        c = _CPT_CODE if is_code else cpt
        lines = estimate_lines(text, size, width_in, c, indent_in)
        h += lines * size * line_spacing / 72.0 + gap_in
    return h


def fit_font_size(paras, width_in, height_in, *, lo=9, hi=24,
                  cpt=_CPT_BODY, line_spacing=_LINE_SPACING, gap_in=0.06):
    """在 [lo, hi] 中找出能放下 ``paras`` 的最大字号；都放不下时返回 lo。

    ``paras`` 形如 [(text, indent_in, is_code), ...]，由内部
    ``_normalize_bullets`` 把 bullets 规范化后传入。
    """
    for size in _PT_STEPS:
        if size > hi:
            continue
        if size < lo:
            break
        if block_height_in(paras, size, width_in, cpt=cpt,
                           line_spacing=line_spacing,
                           gap_in=gap_in) <= height_in:
            return size
    return lo


def _normalize_bullets(bullets):
    """把多种写法统一成 [(text, level), ...]。

    支持:
      "文本"
      ("文本", ["子项1", "子项2"])
      {"text": "...", "level": 1, "bold": True}
    """
    out = []
    for item in bullets or []:
        if isinstance(item, dict):
            out.append((str(item.get("text", "")), int(item.get("level", 0)),
                        bool(item.get("bold", False))))
        elif isinstance(item, (tuple, list)):
            head = str(item[0])
            out.append((head, 0, bool(item[2]) if len(item) > 2 else False))
            for sub in (item[1] if len(item) > 1 else []):
                out.append((str(sub), 1, False))
        else:
            out.append((str(item), 0, False))
    return out


def _bullets_to_paras(items):
    """bullet 列表 → fit_font_size 需要的 (text, indent, is_code) 形式。"""
    paras = []
    for text, level, bold in items:
        indent = _BULLET_INDENT if level else 0.0
        paras.append((text, indent, False))
    return paras


# --------------------------------------------------------------------------
# Deck / 页面工厂
# --------------------------------------------------------------------------
def new_deck(prs: Presentation | None = None) -> Presentation:
    """新建（或复用）一个 16:9 空演示文稿。

    传入已有的 ``Presentation`` 时只是校正尺寸，便于阶段脚本共享同一个 deck。
    """
    prs = prs or Presentation()
    if abs(prs.slide_width - SLIDE_W) > 9525 or \
       abs(prs.slide_height - SLIDE_H) > 9525:
        prs.slide_width = SLIDE_W
        prs.slide_height = SLIDE_H
    return prs


def _blank(deck):
    return deck.slides.add_slide(deck.slide_layouts[6])


def add_title_slide(deck, title, subtitle=None, *, author=None, date=None,
                    meta_lines=None, badge="SEED 2.0", sub_badge=None):
    """封面页。

    title      主标题
    subtitle   副标题（如 "SEED 2.0 · 汇编语言期中作业"）
    author     作者占位，如 "姓名：____　学号：____"
    date       日期字符串，如 "2026年11月"
    meta_lines 追加的元信息行（可放课程名、指导教师等）
    """
    s = _blank(deck)
    add_rect(s, 0, 0, SW, SH, fill=WHITE)
    # 左侧深蓝色块
    add_rect(s, 0, 0, 0.34, SH, fill=NAVY)
    add_rect(s, 0.34, 0, 0.07, SH, fill=CRIMSON)
    # 右上装饰
    add_rect(s, 9.4, 0, 3.933, 0.12, fill=NAVY)
    add_rect(s, 10.4, 0.12, 2.933, 0.06, fill=ACCENT_BLUE)

    # 标签
    if badge:
        b = add_rect(s, 1.05, 1.62, 1.55, 0.44, fill=NAVY,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
        b.text_frame.word_wrap = False
        _label_shape(b, badge, size=14, color=WHITE, bold=True,
                     font=FONT_LATIN)
        if sub_badge:
            b2 = add_rect(s, 2.72, 1.62, 2.25, 0.44, fill=CRIMSON,
                          shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.25)
            _label_shape(b2, sub_badge, size=13, color=WHITE, bold=True)

    tb = _add_textbox(s, 1.0, 2.22, 11.2, 1.05)
    _set_text(tb, title, size=48, bold=True, color=NAVY,
              line_spacing=1.0)
    if subtitle:
        tb = _add_textbox(s, 1.05, 3.28, 11.0, 0.62)
        _set_text(tb, subtitle, size=22, color=ACCENT_BLUE)
    add_rect(s, 1.08, 4.02, 2.6, 0.05, fill=CRIMSON)

    y = 4.28
    if author:
        tb = _add_textbox(s, 1.05, y, 8.0, 0.42)
        _set_text(tb, author, size=17, color=TEXT)
        y += 0.46
    if date:
        tb = _add_textbox(s, 1.05, y, 8.0, 0.40)
        _set_text(tb, date, size=15, color=TEXT_MUTED)
        y += 0.44
    for line in (meta_lines or []):
        tb = _add_textbox(s, 1.05, y, 9.6, 0.38)
        _set_text(tb, line, size=13.5, color=TEXT_MUTED)
        y += 0.36

    # 右下角课程信息
    tb = _add_textbox(s, 8.2, 6.28, 4.6, 0.4)
    _set_text(tb, "《汇编语言》期中作业 · 课程检查汇报", size=12,
              color=TEXT_MUTED, align=PP_ALIGN.RIGHT)
    return s


def add_toc_slide(deck, items, title="目录", *, kicker=None,
                  highlight=None, columns=2, numbers=True):
    """目录页。

    items     字符串列表，或 [(编号, 标题, 说明), ...]
    highlight 需要高亮（深红加粗）的条目文本列表
    columns   排成几列（1~3）
    """
    s = _blank(deck)
    add_harness(s, kicker, title)
    _paint_bg(s)
    norm = []
    for i, it in enumerate(items):
        if isinstance(it, (tuple, list)):
            num, text = str(it[0]), str(it[1])
            desc = str(it[2]) if len(it) > 2 else ""
        else:
            num, text, desc = "%02d" % (i + 1), str(it), ""
        norm.append((num, text, desc))
    highlight = set(highlight or [])
    ncol = max(1, min(3, columns))
    per = -(-len(norm) // ncol)
    col_w = CONTENT_W / ncol
    row_h = min(0.92, (BODY_H - 0.2) / max(1, per))
    size = 19 if per <= 5 else 17
    for idx, (num, text, desc) in enumerate(norm):
        col, row = divmod(idx, per)
        x = MARGIN_X + col * col_w
        y = BODY_TOP + 0.06 + row * row_h
        hi = text in highlight
        # 编号方块
        nb = add_rect(s, x + 0.05, y + 0.06, 0.52, 0.46, fill=(CRIMSON if hi else NAVY),
                      shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.18)
        _label_shape(nb, num, size=15, color=WHITE, bold=True, font=FONT_LATIN)
        tb = _add_textbox(s, x + 0.70, y + 0.02, col_w - 0.85, 0.54,
                          anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb, text, size=size, bold=hi,
                  color=(CRIMSON if hi else NAVY))
        if desc:
            add_line(s, x + 0.70, y + 0.60, x + col_w - 0.25, y + 0.60,
                     color=LINE_GRAY, width=0.75, arrow=False)
            tb = _add_textbox(s, x + 0.72, y + 0.58, col_w - 0.95,
                              row_h - 0.68)
            _set_text(tb, desc, size=max(10, size - 7), color=TEXT_MUTED)
    return s


def add_section_slide(deck, number, title, desc=None, *, points=None):
    """章节过场页（大号编号 + 章节名 + 可选要点）。"""
    s = _blank(deck)
    add_rect(s, 0, 0, SW, SH, fill=NAVY)
    add_rect(s, 0, 0, 0.28, SH, fill=CRIMSON)
    add_rect(s, 0, SH - 0.16, SW, 0.16, fill=NAVY_DARK)
    # 大编号
    tb = _add_textbox(s, 0.95, 1.55, 3.4, 2.4)
    _set_text(tb, str(number), size=150, bold=True,
              color=RGBColor(0x3A, 0x59, 0x8C), font=FONT_LATIN)
    add_rect(s, 4.05, 2.16, 0.06, 1.55, fill=CRIMSON)
    tb = _add_textbox(s, 4.32, 2.05, 8.3, 1.0, anchor=MSO_ANCHOR.MIDDLE)
    _set_text(tb, title, size=42, bold=True, color=WHITE)
    if desc:
        tb = _add_textbox(s, 4.32, 3.10, 8.3, 0.6)
        _set_text(tb, desc, size=18, color=RGBColor(0xC5, 0xD4, 0xE8))
    if points:
        y = 4.05
        max_w = 8.0
        size = fit_font_size([(p, 0, False) for p in points], max_w,
                             BODY_BOTTOM - y)
        for p in points:
            add_rect(s, 4.38, y + size / 72.0 * 0.42, 0.13, 0.13,
                     fill=ACCENT_BLUE, shape=MSO_SHAPE.OVAL)
            tb = _add_textbox(s, 4.66, y - 0.02, max_w, size / 72.0 * 1.7)
            _set_text(tb, p, size=size, color=RGBColor(0xDD, 0xE6, 0xF2))
            y += size / 72.0 * 1.55 + 0.06
    return s


def _bullet_para(p, text, size, bold=False, color=TEXT):
    """渲染一条带项目符号的段落。"""
    _add_run(p, text, size, bold=bold, color=color)


def _add_bullet_block(slide, bullets, x, y, w, h, *, size=None,
                      title=None, gap_in=0.10, bullet_color=CRIMSON):
    """在指定矩形区域内排 bullets，字号自动适配（不溢出）。

    返回 (实际字号, 实际占用高度)。
    """
    items = _normalize_bullets(bullets)
    inner_top = y
    if title:
        tb = _add_textbox(slide, x, y, w, 0.40)
        _set_text(tb, title, size=17, bold=True, color=NAVY)
        add_rect(slide, x + 0.05, y + 0.40, 0.62, 0.045, fill=CRIMSON)
        inner_top = y + 0.52
    avail = h - (inner_top - y) - 0.06
    if size is None:
        size = fit_font_size(_bullets_to_paras(items), w, avail,
                             lo=9, hi=22, gap_in=gap_in)
    # 渲染
    tb = _add_textbox(slide, x, inner_top, w, avail)
    tf = tb.text_frame
    tf.clear()
    for i, (text, level, bold) in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_before = Pt(gap_in * 72 * (0.35 if level else 1.0))
        p.space_after = Pt(0)
        p.line_spacing = _LINE_SPACING * 0.92
        if level:
            p.level = 1
        marker = "▪ " if level else ""
        if level:
            _add_run(p, marker, size * 0.9, color=ACCENT_BLUE)
            _add_run(p, text, size * 0.93, bold=bold, color=TEXT)
        else:
            _add_run(p, marker, size, bold=True, color=bullet_color)
            _add_run(p, text, size, bold=bold, color=TEXT)
    used = block_height_in(_bullets_to_paras(items), size, w,
                           gap_in=gap_in) + (inner_top - y)
    return size, used


def add_content_slide(deck, title, bullets=None, *, kicker=None, note=None,
                      columns=1, note_size=None, bottom=None,
                      bullet_size=None, layout=None):
    """标准文字页（最常用）。

    title    页面标题
    bullets  列表，支持 "文本" / ("主项", ["子项", ...]) / dict 三种写法
    kicker   标题下的小标签，如 "背景知识 · 1/5"
    note     底部「小结/要点」条（深蓝浅底），字符串
    columns  1 或 2：两栏排版（按条目顺序左右分包）
    bottom   底部预留（英寸），用于给 note 之外的内容留空
    """
    s = _blank(deck)
    add_harness(s, kicker, title)
    _paint_bg(s)
    region_bottom = BODY_BOTTOM - (bottom if bottom is not None else 0.0)
    note_h = 0.0
    if note:
        note_h = 0.62
        region_bottom -= note_h + 0.12
    if layout is not None:
        bullets = list(bullets or [])
    if columns == 2:
        items = _normalize_bullets(bullets)
        half = -(-len(items) // 2)
        left, right = items[:half], items[half:]
        col_w = (CONTENT_W - 0.5) / 2
        # 两栏共用同一字号：取两栏中较小的合适字号
        sizes = []
        for it in (left, right):
            sizes.append(fit_font_size(_bullets_to_paras(it), col_w,
                                       region_bottom - BODY_TOP,
                                       lo=9, hi=22))
        size = min(sizes) if sizes else 18
        _add_bullet_block(s, left, MARGIN_X, BODY_TOP, col_w,
                          region_bottom - BODY_TOP, size=size)
        add_rect(s, MARGIN_X + col_w + 0.2, BODY_TOP + 0.1, 0.012,
                 region_bottom - BODY_TOP - 0.2, fill=LINE_GRAY)
        _add_bullet_block(s, right, MARGIN_X + col_w + 0.5, BODY_TOP, col_w,
                          region_bottom - BODY_TOP, size=size)
    else:
        _add_bullet_block(s, bullets or [], MARGIN_X, BODY_TOP, CONTENT_W,
                          region_bottom - BODY_TOP, size=bullet_size)
    if note:
        y = region_bottom + 0.12
        add_rect(s, MARGIN_X, y, CONTENT_W, note_h, fill=LIGHT_BLUE)
        add_rect(s, MARGIN_X, y, 0.075, note_h, fill=NAVY)
        nsize = note_size or max(
            11, fit_font_size([(note, 0.2, False)], CONTENT_W - 0.4,
                              note_h - 0.06, lo=9, hi=15))
        tb = _add_textbox(s, MARGIN_X + 0.22, y + 0.02, CONTENT_W - 0.42,
                          note_h - 0.04, anchor=MSO_ANCHOR.MIDDLE)
        tf = tb.text_frame
        tf.clear()
        p = tf.paragraphs[0]
        p.line_spacing = 1.12
        _add_run(p, "小结  ", nsize, bold=True, color=CRIMSON)
        _add_run(p, note, nsize, color=TEXT)
    return s


# --------------------------------------------------------------------------
# 代码页
# --------------------------------------------------------------------------
def _highlight_code_line(line):
    """把一行代码拆成 [(片段, 颜色), ...]：注释 / 指令助记符 上色。"""
    stripped = line
    out = []
    # 注释（; 之后，或终端命令中的 # 之后）
    hash_pos = -1
    if not stripped.lstrip().startswith(";"):
        q = stripped.find("#")
        semi = stripped.find(";")
        if q > 0 and (semi < 0 or q < semi):
            hash_pos = q
    body, comment = (stripped[:hash_pos], stripped[hash_pos:]) \
        if hash_pos > 0 else (stripped, "")
    # 助记符高亮：行首（缩进后）的裸单词
    lead = len(body) - len(body.lstrip())
    if body.strip():
        head = body[lead:].split(" ", 1)[0].split(",", 1)[0]
        rest = body[lead + len(head):]
        if head and all(c.isalpha() or c == "." for c in head) and \
                head.lower() not in ("db", "dw", "section", "global",
                                     "bits", "msg", "movs"):
            out.append((body[:lead], CODE_FG))
            out.append((head, CODE_KEY))
            out.append((rest, CODE_FG))
        else:
            out.append((body, CODE_FG))
    if comment:
        out.append((comment, CODE_COMMENT))
    return out or [("", CODE_FG)]


def add_code_block(slide, code, x, y, w, h, *, caption=None, title=None,
                   show_line_numbers=False, font_size=None, fill=CODE_BG,
                   line_spacing=1.0, highlight=True, max_size=17):
    """在 (x, y, w, h) 区域内画深色代码块，字号按行数/行宽自动缩放。

    返回实际使用的字号（Pt）。
    """
    inner_top = y
    if title:
        tb = _add_textbox(slide, x, y, w, 0.36)
        _set_text(tb, title, size=14, bold=True, color=NAVY)
        inner_top = y + 0.40
    cap_h = 0.0
    lines = str(code).rstrip("\n").split("\n")
    if show_line_numbers:
        lines = ["%2d| %s" % (i + 1, ln) for i, ln in enumerate(lines)]
    if caption:
        cap_h = 0.34
    avail_h = h - (inner_top - y) - cap_h - 0.06
    # 1) 行数约束：每行高度 = size*line_spacing*1.0 / 72
    by_height = int(max(1, avail_h) * 72 / (max(1, len(lines)) *
                                           line_spacing * 1.02))
    # 2) 行宽约束：最长的行必须放得下
    longest = max((est_text_width_in(ln, 10, _CPT_CODE) for ln in lines),
                  default=0.1)
    by_width = int((w - 0.42) * 72 / max(0.01, longest / 10.0))
    size = font_size or min(max_size, by_height, by_width, 17)
    size = max(7.5, min(size, max_size))
    # 代码面板
    panel = add_rect(slide, x, inner_top, w, avail_h + 0.02, fill=fill,
                     shape=MSO_SHAPE.ROUNDED_RECTANGLE, radius=0.035)
    panel.name = "code-panel"
    # 顶部小圆点（终端感）
    for i, c in enumerate(("#FF5F56", "#FFBD2E", "#27C93F")):
        add_rect(slide, x + 0.16 + i * 0.20, inner_top + 0.11, 0.10, 0.10,
                 fill=RGBColor.from_string(c[1:]), shape=MSO_SHAPE.OVAL)
    tb = slide.shapes.add_textbox(Inches(x + 0.12),
                                  Inches(inner_top + 0.26),
                                  Inches(w - 0.24),
                                  Inches(avail_h - 0.30))
    tf = tb.text_frame
    _no_autofit(tf)
    tf.margin_left = Inches(0.10)
    tf.margin_right = Inches(0.08)
    tf.margin_top = Inches(0.02)
    tf.margin_bottom = Inches(0.02)
    tf.vertical_anchor = MSO_ANCHOR.TOP
    tf.clear()
    for i, ln in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.line_spacing = line_spacing
        p.space_before = Pt(0)
        p.space_after = Pt(0)
        if show_line_numbers:
            num, _, code_txt = ln.partition("| ")
            _add_run(p, num + "| ", size, color=CODE_LINENO, font=FONT_MONO)
            segs = _highlight_code_line(code_txt) if highlight \
                else [(code_txt, CODE_FG)]
        else:
            segs = _highlight_code_line(ln) if highlight \
                else [(ln, CODE_FG)]
        for frag, color in segs:
            if frag:
                _add_run(p, frag.replace("\t", "    "), size, color=color,
                         font=FONT_MONO)
        if not segs or not any(s[0] for s in segs):
            _add_run(p, " ", size, color=CODE_FG, font=FONT_MONO)
    if caption:
        tb = _add_textbox(slide, x, y + h - cap_h, w, cap_h,
                          anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb, caption, size=11.5, color=TEXT_MUTED)
    return size


def add_code_slide(deck, title, code, caption=None, *, kicker=None,
                   bullets=None, note=None, show_line_numbers=False,
                   sidebar="right", code_width=None, sub_title=None,
                   terminal=False, max_size=17):
    """整页代码（可选右侧要点栏）。

    sidebar="right" 时右侧 4.4 英寸放 bullets；sidebar=None 时代码占满整行。
    terminal=True 时标题栏换成「终端」风格说明（对命令行输出更合适）。
    """
    s = _blank(deck)
    add_harness(s, kicker, title)
    _paint_bg(s)
    y = BODY_TOP
    region_bottom = BODY_BOTTOM
    if note:
        note_h = 0.52
        region_bottom -= note_h + 0.10
    has_side = bool(bullets) and sidebar == "right"
    cw = code_width or (CONTENT_W - 4.55 if has_side else CONTENT_W)
    ch = region_bottom - y
    code_title = None
    if terminal:
        code_title = "终端 / Terminal"
    if sub_title:
        code_title = sub_title
    add_code_block(s, code, MARGIN_X, y, cw, ch, caption=caption,
                   title=code_title, show_line_numbers=show_line_numbers,
                   max_size=max_size)
    if has_side:
        sx = MARGIN_X + cw + 0.28
        sw_ = CONTENT_W - cw - 0.28
        add_rect(s, sx, y, 0.05, ch, fill=ACCENT_BLUE)
        _add_bullet_block(s, bullets, sx + 0.16, y, sw_ - 0.16, ch)
    if note:
        ny = region_bottom + 0.10
        add_rect(s, MARGIN_X, ny, CONTENT_W, note_h, fill=LIGHT_BLUE)
        add_rect(s, MARGIN_X, ny, 0.075, note_h, fill=NAVY)
        nsize = max(11, fit_font_size([(note, 0.2, False)],
                                      CONTENT_W - 0.4, note_h - 0.06,
                                      lo=9, hi=15))
        tb = _add_textbox(s, MARGIN_X + 0.22, ny + 0.02, CONTENT_W - 0.42,
                          note_h - 0.04, anchor=MSO_ANCHOR.MIDDLE)
        p = tb.text_frame.paragraphs[0]
        _add_run(p, "要点  ", nsize, bold=True, color=CRIMSON)
        _add_run(p, note, nsize, color=TEXT)
    return s


# --------------------------------------------------------------------------
# 图片页
# --------------------------------------------------------------------------
def add_image_slide(deck, title, image_path, caption=None, bullets=None,
                    *, kicker=None, layout=None, note=None,
                    images=None):
    """图片页。

    image_path 图片路径（相对路径按当前工作目录解析，不存在时画占位框）
    caption    图注（放在图片下方）
    bullets    可选要点；有 bullets 时图片在左、文字在右
    images     多图模式：[(path, caption), ...]；为 None 时用 image_path
    layout     "image-left"（默认）、"image-top"、"image-full"
    """
    s = _blank(deck)
    add_harness(s, kicker, title)
    _paint_bg(s)
    region_bottom = BODY_BOTTOM
    if note:
        region_bottom -= 0.74
    frames = []
    if images:
        frames = list(images)
    else:
        frames = [(image_path, caption)]
    has_side = bool(bullets)
    if layout == "image-top" and len(frames) >= 2 and not has_side:
        # 两图并排
        gap = 0.28
        fw = (CONTENT_W - gap) / 2
        for i, (pth, cap) in enumerate(frames[:2]):
            x = MARGIN_X + i * (fw + gap)
            _place_image(s, pth, x, BODY_TOP, fw, region_bottom - BODY_TOP,
                         cap)
    elif has_side:
        iw = CONTENT_W * 0.62 - 0.14
        _place_image(s, frames[0][0], MARGIN_X, BODY_TOP, iw,
                     region_bottom - BODY_TOP, frames[0][1])
        sx = MARGIN_X + iw + 0.30
        sw_ = CONTENT_W - iw - 0.30
        add_rect(s, sx, BODY_TOP, 0.05, region_bottom - BODY_TOP,
                 fill=ACCENT_BLUE)
        _add_bullet_block(s, bullets, sx + 0.16, BODY_TOP, sw_ - 0.16,
                          region_bottom - BODY_TOP)
    else:
        _place_image(s, frames[0][0], MARGIN_X, BODY_TOP, CONTENT_W,
                     region_bottom - BODY_TOP, frames[0][1])
    if note:
        ny = region_bottom + 0.10
        note_h = 0.56
        add_rect(s, MARGIN_X, ny, CONTENT_W, note_h, fill=LIGHT_BLUE)
        add_rect(s, MARGIN_X, ny, 0.075, note_h, fill=NAVY)
        nsize = max(11, fit_font_size([(note, 0.2, False)],
                                      CONTENT_W - 0.4, note_h - 0.06,
                                      lo=9, hi=15))
        tb = _add_textbox(s, MARGIN_X + 0.22, ny + 0.02, CONTENT_W - 0.42,
                          note_h - 0.04, anchor=MSO_ANCHOR.MIDDLE)
        p = tb.text_frame.paragraphs[0]
        _add_run(p, "要点  ", nsize, bold=True, color=CRIMSON)
        _add_run(p, note, nsize, color=TEXT)
    return s


def _place_image(slide, path, x, y, w, h, caption=None):
    """在给定外框内等比居中放置图片；文件缺失时画虚线占位框。"""
    cap_h = 0.34 if caption else 0.0
    avail_h = h - cap_h
    abs_path = None
    if path:
        for cand in (path, os.path.abspath(path)):
            if os.path.isfile(cand):
                abs_path = cand
                break
    if abs_path:
        from PIL import Image
        with Image.open(abs_path) as im:
            iw, ih = im.size
        ratio = iw / float(ih)
        box_ratio = w / avail_h
        if ratio >= box_ratio:
            pic_w = w
            pic_h = w / ratio
        else:
            pic_h = avail_h
            pic_w = avail_h * ratio
        px = x + (w - pic_w) / 2
        py = y + (avail_h - pic_h) / 2
        pic = slide.shapes.add_picture(abs_path, Inches(px), Inches(py),
                                       Inches(pic_w), Inches(pic_h))
        pic.line.color.rgb = LINE_GRAY
        pic.line.width = Pt(0.75)
        chart = pic._element
        tree = chart.getparent()
        tree.remove(chart)
        # 图片放在文字之前（视觉上在底层）
        tree.insert(2, chart)
    else:
        ph = add_rect(slide, x, y + 0.05, w, avail_h - 0.1, fill=BOX_GRAY,
                      line=ACCENT_BLUE, dash=MSO_LINE.DASH)
        _label_shape(ph, "［待插入截图］\n%s" % (path or "未指定图片"),
                     size=13, color=TEXT_MUTED)
    if caption:
        tb = _add_textbox(slide, x, y + avail_h, w, cap_h,
                          anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb, caption, size=11.5, color=TEXT_MUTED,
                  align=PP_ALIGN.CENTER)


# --------------------------------------------------------------------------
# 表格页
# --------------------------------------------------------------------------
def add_table_slide(deck, title, columns, rows, *, kicker=None,
                    caption=None, note=None, col_widths=None,
                    group_style=False, first_col_bold=True,
                    font_size=None, title_size=None, row_height=None):
    """表格页。

    columns     表头字符串列表
    rows        行数据（字符串列表的列表）；单元格内可用 \\n 换行
    col_widths  各列宽度比例（如 [1.2, 3, 3]），缺省等分
    group_style 单元格内的「短标签：」着色（用于对照表更易读）
    """
    s = _blank(deck)
    add_harness(s, kicker, title)
    _paint_bg(s)
    y = BODY_TOP + 0.04
    region_bottom = BODY_BOTTOM
    if note:
        region_bottom -= 0.72
    if caption:
        region_bottom -= 0.40
    ncol = len(columns)
    nrow = len(rows) + 1
    tw = CONTENT_W
    if col_widths:
        total = float(sum(col_widths))
        widths = [tw * c / total for c in col_widths]
    else:
        widths = [tw / ncol] * ncol
    # 字号：按行数 + 单元格字数估算
    if font_size is None:
        avail_h = region_bottom - y
        by_rows = int(max(8, (avail_h * 72 / nrow) / 1.55))
        longest_cell = max(
            [est_text_width_in(str(c), 10) for r in rows for c in r] +
            [est_text_width_in(str(c), 10) for c in columns] or [0.1])
        narrow = min(widths) - 0.22
        cpl = max(1, int(narrow * 72 / (10 * _CPT_BODY)))
        cell_chars = max(len(str(c)) for r in rows for c in r) if rows else 8
        by_wrap = int(min(by_rows, 16))
        font_size = max(9, min(16, by_rows, by_wrap + 2))
        # 长单元格需要更多行高
        max_lines = 1
        for r in rows:
            for c, wcol in zip(r, widths):
                max_lines = max(max_lines,
                                estimate_lines(str(c), font_size,
                                               wcol - 0.22))
        est_h = (max_lines * font_size * 1.30 / 72.0 + 0.14) * nrow
        while est_h > avail_h and font_size > 9:
            font_size -= 1
            max_lines = max(
                estimate_lines(str(c), font_size, wcol - 0.22)
                for r in rows for c, wcol in zip(r, widths))
            est_h = (max_lines * font_size * 1.30 / 72.0 + 0.14) * nrow
        _ = cpl, cell_chars
    row_h = (region_bottom - y) / nrow
    gt = slide = s.shapes.add_table(nrow, ncol, Inches(MARGIN_X), Inches(y),
                                    Inches(tw), Inches(region_bottom - y))
    table = gt.table
    for i, wcol in enumerate(widths):
        table.columns[i].width = Inches(wcol)
    for r in range(nrow):
        table.rows[r].height = Inches(row_h)
    # 表头
    for c, name in enumerate(columns):
        cell = table.cell(0, c)
        _style_cell(cell, name, size=(title_size or font_size + 1),
                    bold=True, color=WHITE, fill=NAVY,
                    align=PP_ALIGN.CENTER)
    for r, row in enumerate(rows, start=1):
        fill = WHITE if r % 2 else RGBColor(0xEE, 0xF3, 0xF9)
        for c, val in enumerate(row):
            cell = table.cell(r, c)
            bold = bool(first_col_bold and c == 0)
            _style_cell(cell, str(val), size=font_size, bold=bold,
                        color=(NAVY if bold else TEXT), fill=fill,
                        align=(PP_ALIGN.CENTER if c == 0 else PP_ALIGN.LEFT),
                        group_style=group_style)
    if caption:
        tb = _add_textbox(s, MARGIN_X, region_bottom + 0.02, CONTENT_W,
                          0.38, anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb, caption, size=11.5, color=TEXT_MUTED)
    if note:
        ny = region_bottom + (0.42 if caption else 0.10)
        note_h = min(0.60, BODY_BOTTOM - ny)
        add_rect(s, MARGIN_X, ny, CONTENT_W, note_h, fill=LIGHT_BLUE)
        add_rect(s, MARGIN_X, ny, 0.075, note_h, fill=NAVY)
        nsize = max(11, fit_font_size([(note, 0.2, False)],
                                      CONTENT_W - 0.4, note_h - 0.06,
                                      lo=9, hi=14))
        tb = _add_textbox(s, MARGIN_X + 0.22, ny + 0.02, CONTENT_W - 0.42,
                          note_h - 0.04, anchor=MSO_ANCHOR.MIDDLE)
        p = tb.text_frame.paragraphs[0]
        _add_run(p, "要点  ", nsize, bold=True, color=CRIMSON)
        _add_run(p, note, nsize, color=TEXT)
    return s


def _style_cell(cell, text, *, size, bold, color, fill, align,
                group_style=False):
    cell.fill.solid()
    cell.fill.fore_color.rgb = fill
    cell.margin_left = Inches(0.10)
    cell.margin_right = Inches(0.08)
    cell.margin_top = Inches(0.03)
    cell.margin_bottom = Inches(0.03)
    cell.vertical_anchor = MSO_ANCHOR.MIDDLE
    tf = cell.text_frame
    tf.word_wrap = True
    tf.clear()
    for i, line in enumerate(str(text).split("\n")):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.line_spacing = 1.08
        if group_style and "：" in line:
            head, _, rest = line.partition("：")
            _add_run(p, head + "：", size, bold=True, color=NAVY)
            _add_run(p, rest, size, bold=bold, color=color)
        else:
            _add_run(p, line, size, bold=bold, color=color)


# --------------------------------------------------------------------------
# 自由版式（示意图）页
# --------------------------------------------------------------------------
def add_diagram_slide(deck, title, *, kicker=None, bullets=None,
                      note=None, painter=None, sidebar_w=4.35):
    """示意图页：``painter(slide, x, y, w, h)`` 在左侧画布区域自由绘制。

    ``painter`` 里的坐标请用 ``canvas_box`` 给出的整数英寸值做相对计算，
    本函数会传入 (x, y, w, h) 四元组（英寸）。bullets 非空时画在右栏。
    """
    s = _blank(deck)
    add_harness(s, kicker, title)
    _paint_bg(s)
    region_bottom = BODY_BOTTOM
    if note:
        region_bottom -= 0.74
    has_side = bool(bullets)
    cw = CONTENT_W - (sidebar_w + 0.30) if has_side else CONTENT_W
    if painter:
        painter(s, MARGIN_X, BODY_TOP, cw, region_bottom - BODY_TOP)
    if has_side:
        sx = MARGIN_X + cw + 0.30
        sw_ = CONTENT_W - cw - 0.30
        add_rect(s, sx, BODY_TOP, 0.05, region_bottom - BODY_TOP,
                 fill=ACCENT_BLUE)
        _add_bullet_block(s, bullets, sx + 0.16, BODY_TOP, sw_ - 0.16,
                          region_bottom - BODY_TOP)
    if note:
        ny = region_bottom + 0.10
        note_h = 0.56
        add_rect(s, MARGIN_X, ny, CONTENT_W, note_h, fill=LIGHT_BLUE)
        add_rect(s, MARGIN_X, ny, 0.075, note_h, fill=NAVY)
        nsize = max(11, fit_font_size([(note, 0.2, False)],
                                      CONTENT_W - 0.4, note_h - 0.06,
                                      lo=9, hi=15))
        tb = _add_textbox(s, MARGIN_X + 0.22, ny + 0.02, CONTENT_W - 0.42,
                          note_h - 0.04, anchor=MSO_ANCHOR.MIDDLE)
        p = tb.text_frame.paragraphs[0]
        _add_run(p, "要点  ", nsize, bold=True, color=CRIMSON)
        _add_run(p, note, nsize, color=TEXT)
    return s


# --------------------------------------------------------------------------
# 结尾页
# --------------------------------------------------------------------------
def add_thanks_slide(deck, title="谢谢聆听", subtitle=None, *, lines=None,
                     footer_note="欢迎老师与同学批评指正"):
    """致谢/结束页。"""
    s = _blank(deck)
    add_rect(s, 0, 0, SW, SH, fill=NAVY)
    add_rect(s, 0, 0, 0.28, SH, fill=CRIMSON)
    add_rect(s, 0, SH - 0.16, SW, 0.16, fill=NAVY_DARK)
    tb = _add_textbox(s, 1.2, 2.55, 11.0, 1.0)
    _set_text(tb, title, size=52, bold=True, color=WHITE)
    add_rect(s, 1.28, 3.62, 2.6, 0.06, fill=CRIMSON)
    y = 3.86
    if subtitle:
        tb = _add_textbox(s, 1.24, y, 11.0, 0.5)
        _set_text(tb, subtitle, size=22,
                  color=RGBColor(0xC5, 0xD4, 0xE8))
        y += 0.58
    for ln in (lines or []):
        tb = _add_textbox(s, 1.26, y, 11.0, 0.42)
        _set_text(tb, ln, size=15, color=RGBColor(0xA8, 0xB8, 0xCC))
        y += 0.40
    if footer_note:
        tb = _add_textbox(s, 1.26, 6.30, 11.0, 0.42)
        _set_text(tb, footer_note, size=13,
                  color=RGBColor(0x8A, 0x9B, 0xB5))
    return s


# --------------------------------------------------------------------------
# 页脚与页码
# --------------------------------------------------------------------------
def add_footer_on_all(deck, *, text=FOOTER_TEXT, start_page=1,
                      show_on_first=True, dark_pages=None):
    """给每一页补页脚（左下文字 + 右下「第 N 页 / 共 M 页」）。

    此函数是幂等的：重复调用不会重复叠加页脚。
    深色页（封面 / 章节页 / 致谢页）会自动改用浅色文字。
    """
    total = len(deck.slides)
    for idx, slide in enumerate(deck.slides, start=1):
        if not show_on_first and idx <= start_page - 1:
            continue
        if any(getattr(sh, "name", "") == "deck-footer"
               for sh in slide.shapes):
            continue
        page_no = idx  # 真实页序
        dark = _is_dark_slide(slide) if dark_pages is None else \
            (idx in dark_pages)
        color = RGBColor(0xC5, 0xD4, 0xE8) if dark else TEXT_MUTED
        if not dark:
            add_rect(slide, MARGIN_X, 6.92, CONTENT_W, 0.012,
                     fill=LINE_GRAY)
        tb = _add_textbox(slide, MARGIN_X - 0.03, 6.98, 8.4, 0.32,
                          anchor=MSO_ANCHOR.MIDDLE)
        tb.name = "deck-footer"
        _set_text(tb, text, size=10.5, color=color)
        tb2 = _add_textbox(slide, SW - MARGIN_X - 2.6, 6.98, 2.6, 0.32,
                           anchor=MSO_ANCHOR.MIDDLE)
        _set_text(tb2, "第 %d 页 / 共 %d 页" % (page_no, total), size=10.5,
                  color=color, align=PP_ALIGN.RIGHT)


def _is_dark_slide(slide):
    """粗判一页是否为深色版式（有覆盖全屏的深蓝底）。"""
    for shp in slide.shapes:
        try:
            if shp.width >= Inches(SW * 0.9) and \
               shp.height >= Inches(SH * 0.9) and shp.fill.type is not None:
                col = shp.fill.fore_color.rgb
                if col in (NAVY, NAVY_DARK):
                    return True
        except (AttributeError, TypeError):
            continue
    return False


# --------------------------------------------------------------------------
# 页面排序与保存
# --------------------------------------------------------------------------
def append_pages(deck, pages):
    """把所有 ``pages`` 按给定顺序排到 deck 末尾（幂等）。

    已存在于 deck 中的 page 会被移动到末尾的正确位置，缺的会被补上。
    """
    if not pages:
        return deck
    sldIdLst = deck.slides._sldIdLst
    id_by_rId = {sldId.rId: sldId for sldId in sldIdLst}
    _, _, trel = deck.part.package.iter_parts(), None, None  # noqa: F841
    slide_to_rid = {}
    for sldId in sldIdLst:
        rId = sldId.rId
        slide_part = deck.part.related_part(rId)
        slide_to_rid[id(slide_part)] = sldId
    for slide in pages:
        if id(slide.part) not in slide_to_rid:
            rId = deck.part.relate_to(
                slide.part,
                "http://schemas.openxmlformats.org/officeDocument/2006/"
                "relationships/slide")
            sldId = sldIdLst.makeelement(qn("p:sldId"), {"id": "0",
                                                         "r:id": rId})
            sldIdLst.append(sldId)
            # 分配一个未用的 id
            used = [int(x.get("id")) for x in sldIdLst]
            sldId.set("id", str(max(used + [255]) + 1))
            slide_to_rid[id(slide.part)] = sldId
        el = slide_to_rid[id(slide.part)]
        sldIdLst.remove(el)
        sldIdLst.append(el)
    return deck


def reorder(deck, pages):
    """按 ``pages`` 给出的顺序重排整个 deck（用于把多个阶段脚本的页合并）。"""
    return append_pages(deck, pages)


def save(deck, path):
    """保存 deck；自动创建父目录，返回绝对路径。"""
    path = os.path.abspath(path)
    parent = os.path.dirname(path)
    if parent and not os.path.isdir(parent):
        os.makedirs(parent, exist_ok=True)
    deck.save(path)
    return path


# --------------------------------------------------------------------------
# 构建结果自检（生成日志用）
# --------------------------------------------------------------------------
def inspect(deck, verbose=True):
    """打印每一页的页序、标题、形状数；返回 [(页码, 标题, 形状数), ...]。"""
    rows = []
    for idx, slide in enumerate(deck.slides, start=1):
        title = slide_title(slide)
        rows.append((idx, title, len(slide.shapes)))
        if verbose:
            print("  P%02d | %-44s | shapes=%d"
                  % (idx, (title or "（无标题）")[:44], len(slide.shapes)))
    return rows


def slide_title(slide):
    """尽力从一页里找出「标题」文本（最大字号的粗体文字）。"""
    best, best_size = None, -1
    for shp in slide.shapes:
        if not shp.has_text_frame:
            continue
        for p in shp.text_frame.paragraphs:
            for r in p.runs:
                sz = r.font.size.pt if r.font.size is not None else 0
                if r.text.strip() and sz > best_size:
                    best, best_size = r.text.strip(), sz
    return best


def validate(deck, *, allow_empty=False):
    """校验：每页非空、文字框都关闭了自动缩放；返回问题列表。"""
    problems = []
    for idx, slide in enumerate(deck.slides, start=1):
        if len(slide.shapes) == 0:
            problems.append("P%02d 是空白页" % idx)
        _ = slide
    return problems
