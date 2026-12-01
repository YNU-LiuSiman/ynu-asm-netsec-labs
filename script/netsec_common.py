# -*- coding: utf-8 -*-
"""netsec_common.py —— 网络攻防实验报告生成公共工具（以课程模板为底稿）

从 build_netsec_doc.py 抽出可复用的部分，供实验二~五的报告脚本调用：
  * 封面填写（班级 02 / 学号 20241120161 / 姓名 廖川缘 / 序号 30）
  * 登记表填写（按实验序号选表格）
  * 章节裁剪（模板含五个实验，只保留本次实验）
  * 在模板段落基础上克隆插入正文 / 命令行 / 截图（强制 宋体 + Times New Roman，
    避开模板里 -apple-system 字体导致的希腊字母乱码）
"""
from __future__ import annotations

import copy
import os
import re

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
TPL = os.path.join(_ROOT, "task", "顺便完成网络攻防的作业", "实验报告模板.docx")
TASK_DIR = os.path.join(_ROOT, "task", "顺便完成网络攻防的作业")

CN_FONT = "宋体"
EN_FONT = "Times New Roman"

SN = "20241120161"
NAME = "廖川缘"
SEQ = "30"
CLASS = "02"


def force_font(run, size=12, bold=None):
    run.font.name = EN_FONT
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    rfonts.set(qn("w:ascii"), EN_FONT)
    rfonts.set(qn("w:hAnsi"), EN_FONT)
    rfonts.set(qn("w:eastAsia"), CN_FONT)


def _clone_after(anchor: Paragraph, text: str = "", bold=None, size=None,
                 align=None) -> Paragraph:
    new_el = copy.deepcopy(anchor._p)
    anchor._p.addnext(new_el)
    p = Paragraph(new_el, anchor._parent)
    runs = p.runs
    if not runs:
        run = p.add_run(text)
    else:
        keep = runs[0]
        keep.text = text
        for r in runs[1:]:
            r._element.getparent().remove(r._element)
        run = p.runs[0]
    if bold is not None:
        run.bold = bold
    force_font(run, size=size if size is not None else 12)
    if align is not None:
        p.alignment = align
    return p


class Inserter:
    """在锚点后连续插入内容，自动维护插入位置。"""

    def __init__(self, anchor: Paragraph, body_tpl: Paragraph, head_tpl: Paragraph):
        self.cursor = anchor
        self.body_tpl = body_tpl
        self.head_tpl = head_tpl

    def para(self, text, bold=False, size=12, indent=True,
             align=WD_ALIGN_PARAGRAPH.LEFT):
        p = _clone_after(self.cursor, text, bold=bold, size=size, align=align)
        p.paragraph_format.first_line_indent = Pt(size * 2) if indent else Pt(0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        self.cursor = p
        return p

    def cmd(self, text):
        p = self.para(text, bold=False, size=10.5, indent=False)
        p.paragraph_format.left_indent = Cm(0.6)
        return p

    def code(self, lines):
        """插入一段等宽字体的代码清单（保持原有缩进与换行）。"""
        for line in lines:
            p = self.para(line if line.strip() else " ", bold=False, size=9, indent=False)
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            for r in p.runs:
                r.font.name = "Consolas"
                rpr = r._element.get_or_add_rPr()
                rfonts = rpr.find(qn("w:rFonts"))
                if rfonts is None:
                    rfonts = OxmlElement("w:rFonts")
                    rpr.append(rfonts)
                for attr in ("w:ascii", "w:hAnsi", "w:cs"):
                    rfonts.set(qn(attr), "Consolas")

    def head(self, text):
        return self.para(text, bold=True, size=12, indent=False)

    def image(self, shot_dir, filename, caption, width_cm=13.5):
        p = _clone_after(self.cursor, "", align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        run = p.runs[0] if p.runs else p.add_run()
        run.text = ""
        run.add_picture(os.path.join(shot_dir, filename), width=Cm(width_cm))
        self.cursor = p
        c = _clone_after(self.cursor, caption, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)
        c.paragraph_format.first_line_indent = Pt(0)
        c.paragraph_format.space_after = Pt(6)
        self.cursor = c


def fill_cover(doc):
    p6 = doc.paragraphs[6]
    r = p6.runs
    if len(r) >= 5:
        r[0].text = "学院："
        r[1].text = "软件"
        r[2].text = " "
        r[3].text = "专业："
        r[4].text = "网络空间安全 "
    p8 = doc.paragraphs[8]
    r = p8.runs
    if len(r) >= 6:
        r[0].text = "班级： "
        r[1].text = "%s        " % CLASS
        r[2].text = ""
        r[3].text = "学号： "
        r[4].text = " %s       " % SN
        r[5].text = "姓名：" + NAME


def fill_number_box(doc):
    """模板里可能有多个「序号：」文本框（封面与各实验页），全部填上。"""
    for txbx in doc.element.body.iter(qn("w:txbxContent")):
        texts = txbx.findall(".//" + qn("w:t"))
        if not texts:
            continue
        joined = "".join(t.text or "" for t in texts)
        if "序号" in joined:
            texts[0].text = "序号：%s" % SEQ
            for t in texts[1:]:
                t.text = ""


def fill_experiment_table(doc, table_index, lab_name):
    tb = doc.tables[table_index]
    for row in tb.rows:
        cells = row.cells
        for i, cell in enumerate(cells):
            key = cell.text.strip()
            if key == "姓名" and i + 1 < len(cells):
                _set_cell(cells[i + 1], NAME)
            elif key == "学号" and i + 1 < len(cells):
                _set_cell(cells[i + 1], SN)
            elif key == "序号" and i + 1 < len(cells):
                _set_cell(cells[i + 1], SEQ)
        for cell in cells:
            if "Environment" in cell.text or "跨站" in cell.text or "SQL" in cell.text \
                    or "防火墙" in cell.text or "VPN" in cell.text:
                _set_cell(cell, lab_name)


def _set_cell(cell, text):
    p = cell.paragraphs[0]
    for r in p.runs[1:]:
        r._element.getparent().remove(r._element)
    run = p.runs[0] if p.runs else p.add_run()
    run.text = text
    force_font(run, size=12, bold=False)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def _drop_element(el):
    body = el.getparent()
    while el is not None and not el.tag.endswith("sectPr"):
        nxt = el.getnext()
        body.remove(el)
        el = nxt


def trim_to_experiment(doc, keep_no):
    """只保留第 keep_no 个实验的章节（模板含实验一~五）。"""
    from docx.text.paragraph import Paragraph

    heads = []          # [(no, body-level element)]
    for el in list(doc.element.body):
        if not el.tag.endswith("}p"):
            continue
        t = Paragraph(el, doc).text.strip()
        for n in (1, 2, 3, 4, 5):
            if t.startswith("实验%s实验报告" % "一二三四五"[n - 1]):
                heads.append((n, el))
                break
    heads.sort(key=lambda x: list(doc.element.body).index(x[1]))

    keep_idx = None
    for i, (n, el) in enumerate(heads):
        if n == keep_no:
            keep_idx = i
            break
    if keep_idx is None:
        return

    body = doc.element.body
    children = list(body)

    def remove_range(start_el, stop_el):
        on = False
        for el in list(body):
            if el is start_el:
                on = True
            if on and el is stop_el:
                break
            if on and not el.tag.endswith("sectPr"):
                body.remove(el)

    # 删除 keep 之前的各实验块
    for i in range(keep_idx):
        start_el = heads[i][1]
        stop_el = heads[i + 1][1]
        remove_range(start_el, stop_el)
    # 删除 keep 之后的各实验块（最后一个删到 sectPr 前）
    for i in range(len(heads) - 1, keep_idx, -1):
        start_el = heads[i][1]
        if i + 1 < len(heads):
            stop_el = heads[i + 1][1]
        else:
            stop_el = None
        on = False
        for el in list(body):
            if el is start_el:
                on = True
                continue
            if on:
                if stop_el is not None and el is stop_el:
                    break
                if not el.tag.endswith("sectPr"):
                    body.remove(el)


def section_anchors(doc, startswith):
    """返回从某段开始、下一个「Task」占位段之前的段落列表。"""
    out, on = [], False
    for p in doc.paragraphs:
        t = p.text.strip()
        if t.startswith(startswith):
            on = True
            out.append(p)
            continue
        if on:
            if t.startswith("Task") or t.startswith("3实验总结") or t.startswith("实验记录"):
                break
            out.append(p)
    return out


def build_report(lab_key, lab_no, lab_name, table_index, theory, env_intro,
                 tasks, gains, problems, shot_dir):
    doc = Document(TPL)
    fill_cover(doc)
    fill_number_box(doc)
    fill_experiment_table(doc, table_index, lab_name)
    trim_to_experiment(doc, lab_no)

    paras = doc.paragraphs
    a_theory = None
    a_env = None
    a_task1 = None
    a_gain = None
    a_prob = None
    for p in paras:
        t = p.text.strip()
        if t == "实验相关理论知识介绍" and a_theory is None:
            a_theory = p
        elif t.startswith("实验环境介绍") and a_env is None:
            a_env = p
        elif t.startswith("Task 1") and a_task1 is None:
            a_task1 = p
        elif t == "实验收获：" and a_gain is None:
            a_gain = p
        elif t == "存在的问题：" and a_prob is None:
            a_prob = p
    assert a_theory and a_env and a_task1 and a_gain and a_prob, "模板锚点未找到"

    # 删除 Task1 之后直到总结之前的占位段（Task 2..n / ……）
    body_tpl = a_theory
    head_tpl = a_task1
    started = False
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if p._p is a_task1._p:
            started = True
            continue
        if started:
            if t.startswith("3实验总结"):
                break
            if t.startswith("Task") or t == "……":
                p._p.getparent().remove(p._p)

    ins = Inserter(a_theory, body_tpl, head_tpl)
    for t in theory:
        ins.para(t)

    ins = Inserter(a_env, body_tpl, head_tpl)
    for t in env_intro:
        ins.para(t)

    first = True
    prev = None
    for task in tasks:
        if first:
            a_task1.runs[0].text = task["title"]
            force_font(a_task1.runs[0], size=12, bold=True)
            for r in a_task1.runs[1:]:
                r._element.getparent().remove(r._element)
            a_task1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            ins = Inserter(a_task1, body_tpl, head_tpl)
            first = False
        else:
            ins = Inserter(prev, body_tpl, head_tpl)
            ins.head(task["title"])
        if task.get("cmd"):
            ins.para("实验操作：", bold=True)
            for c in task["cmd"]:
                ins.cmd(c)
        for t in task.get("text", []):
            ins.para(t)
        if task.get("code"):
            ins.para("关键代码：", bold=True)
            ins.code(task["code"])
            if task.get("code_note"):
                ins.para(task["code_note"])
        for fn, cap in task.get("figs", []):
            ins.image(shot_dir, fn, cap)
        prev = ins.cursor

    ins = Inserter(a_gain, body_tpl, head_tpl)
    for t in gains:
        ins.para(t)
    ins = Inserter(a_prob, body_tpl, head_tpl)
    for t in problems:
        ins.para(t)

    out = os.path.join(TASK_DIR, "实验%d" % lab_no, "%s+%s+%s.docx" % (CLASS, SEQ, SN))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    doc.save(out)
    print("saved:", out, os.path.getsize(out), "bytes")
    return out

# --------------------------------------------------------------------------- #
# 五合一：把全部实验填进同一份模板
# --------------------------------------------------------------------------- #
CN_NUM = {1: "一", 2: "二", 3: "三", 4: "四", 5: "五"}


def collect_all_anchors(doc):
    """收集五个实验各自的锚点段落（段落对象引用在插入内容后依然有效）。"""
    anchors = {}
    cur = None
    for p in doc.paragraphs:
        t = p.text.strip()
        for n in range(1, 6):
            if t.startswith("实验%s实验报告" % CN_NUM[n]):
                cur = n
                anchors.setdefault(n, {})
                break
        if cur is None:
            continue
        a = anchors[cur]
        if t == "实验相关理论知识介绍" and "theory" not in a:
            a["theory"] = p
        elif t.startswith("实验环境介绍") and "env" not in a:
            a["env"] = p
        elif t.startswith("Task 1") and "task1" not in a:
            a["task1"] = p
        elif t == "实验收获：" and "gain" not in a:
            a["gain"] = p
        elif t == "存在的问题：" and "prob" not in a:
            a["prob"] = p
    return anchors


def clean_lab_placeholders(doc, a):
    """删掉 Task 2..6、'……' 以及模板里的 '创建自己的学号用户' 提示行。"""
    started = False
    for p in list(doc.paragraphs):
        t = p.text.strip()
        if p._p is a["task1"]._p:
            started = True
            continue
        if started:
            if t.startswith("3实验总结"):
                break
            if (t.startswith("Task") and not t.startswith("Task 1")) or t == "……":
                p._p.getparent().remove(p._p)
        if t.startswith("创建自己的学号用户"):
            p._p.getparent().remove(p._p)


def _chapter_fig(no, s):
    """把「图 N」「截图 N」统一改写成「图 <实验号>-N」，用于合并报告的章内图号。

    注意：「截图」二字里也含「图」，若只匹配「图」会把「（截图 5）」改坏成
    「（截图 2-5）」，所以这里把两个词一起匹配、统一输出为「图 X-N」；
    已经带章号（图 2-5 / 截图 2-5）的不会被重复改写。
    """
    if not s:
        return s
    return re.sub(r"(?:截图|图)\s*(\d+)(?!\s*[-－]\s*\d)",
                  lambda m: "图 %d-%s" % (no, m.group(1)), s)


def fill_one_lab(doc, a, lab, body_tpl, head_tpl):
    """按 lab 定义填充一个实验章节。"""
    ins = Inserter(a["theory"], body_tpl, head_tpl)
    for t in lab["theory"]:
        ins.para(_chapter_fig(lab["no"], t))

    ins = Inserter(a["env"], body_tpl, head_tpl)
    for t in lab["env"]:
        ins.para(_chapter_fig(lab["no"], t))

    task1 = a["task1"]
    first = True
    prev = None
    for task in lab["tasks"]:
        if first:
            task1.runs[0].text = task["title"]
            force_font(task1.runs[0], size=12, bold=True)
            for r in task1.runs[1:]:
                r._element.getparent().remove(r._element)
            task1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            ins = Inserter(task1, body_tpl, head_tpl)
            first = False
        else:
            ins = Inserter(prev, body_tpl, head_tpl)
            ins.head(task["title"])
        if task.get("cmd"):
            ins.para("实验操作：", bold=True)
            for c in task["cmd"]:
                ins.cmd(c)
        for t in task.get("text", []):
            ins.para(_chapter_fig(lab["no"], t))
        if task.get("code"):
            ins.para("关键代码：", bold=True)
            ins.code(task["code"])
            if task.get("code_note"):
                ins.para(task["code_note"])
        for fn, cap in task.get("figs", []):
            ins.image(lab["shot_dir"], fn, _chapter_fig(lab["no"], cap))
        prev = ins.cursor

    ins = Inserter(a["gain"], body_tpl, head_tpl)
    for t in lab["gains"]:
        ins.para(_chapter_fig(lab["no"], t))
    ins = Inserter(a["prob"], body_tpl, head_tpl)
    for t in lab["probs"]:
        ins.para(_chapter_fig(lab["no"], t))


def build_all_report(labs, out_path):
    """把 labs 中所有实验填入同一份模板，输出一份完整文档。"""
    doc = Document(TPL)
    fill_cover(doc)
    fill_number_box(doc)
    for lab in labs:
        fill_experiment_table(doc, lab["table"], lab["name"])

    anchors = collect_all_anchors(doc)
    missing = [lab["no"] for lab in labs if lab["no"] not in anchors]
    if missing:
        raise RuntimeError("未找到实验锚点: %s" % missing)

    body_tpl = anchors[labs[0]["no"]]["theory"]
    head_tpl = anchors[labs[0]["no"]]["task1"]

    for lab in labs:
        a = anchors[lab["no"]]
        clean_lab_placeholders(doc, a)

    for lab in labs:
        fill_one_lab(doc, anchors[lab["no"]], lab, body_tpl, head_tpl)

    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    doc.save(out_path)
    print("saved:", out_path, os.path.getsize(out_path), "bytes")
    return out_path
