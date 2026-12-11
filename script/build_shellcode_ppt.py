# -*- coding: utf-8 -*-
"""
生成《汇编语言》期中作业汇报 PPT（16:9 宽屏，13 页）：
- 整合全部精确裁剪的 SEED 2.0 实测截图 (screenshots/ppt_cropped/)
- 整合 5 张 Excalidraw 手绘白板风格原理与对比思维图 (screenshots/ppt_excalidraw/)
输出：task/汇编语言/《汇编语言》期中汇报_Shellcode开发实验_廖川缘.pptx
"""
import os
from PIL import Image
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
CROP_DIR = os.path.join(ROOT, "screenshots", "ppt_cropped")
EXC_DIR = os.path.join(ROOT, "screenshots", "ppt_excalidraw")
OUT_PPT = os.path.join(ROOT, "task", "汇编语言", "《汇编语言》期中汇报_Shellcode开发实验_廖川缘.pptx")

# 主题色板（深海蓝 + 清爽白板灰 + 语义强调色）
C_NAVY = RGBColor(20, 48, 92)
C_BLUE = RGBColor(25, 113, 194)
C_GREEN = RGBColor(43, 138, 62)
C_AMBER = RGBColor(217, 119, 6)
C_RED = RGBColor(201, 42, 42)
C_PURPLE = RGBColor(107, 33, 168)
C_TEXT = RGBColor(30, 41, 59)
C_MUTED = RGBColor(100, 116, 139)
C_BG = RGBColor(248, 250, 252)
C_WHITE = RGBColor(255, 255, 255)
C_BORDER = RGBColor(203, 213, 225)
C_SOFT_BLUE = RGBColor(239, 246, 255)
C_SOFT_GREEN = RGBColor(240, 253, 244)
C_SOFT_AMBER = RGBColor(255, 251, 235)
C_SOFT_PURPLE = RGBColor(250, 245, 255)

FONT_ZH = "Microsoft YaHei"
FONT_MONO = "Consolas"


def set_bg(slide, color=C_BG):
    bg = slide.background
    fill = bg.fill
    fill.solid()
    fill.fore_color.rgb = color


def add_rect(slide, l, t, w, h, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=True):
    shape_type = MSO_SHAPE.ROUNDED_RECTANGLE if rounded else MSO_SHAPE.RECTANGLE
    shp = slide.shapes.add_shape(shape_type, Inches(l), Inches(t), Inches(w), Inches(h))
    if rounded and len(shp.adjustments) > 0:
        shp.adjustments[0] = 0.04
    if fill_color is not None:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill_color
    else:
        shp.fill.background()
    if line_color is not None:
        shp.line.color.rgb = line_color
        shp.line.width = Pt(line_pt)
    else:
        shp.line.fill.background()
    return shp


def add_textbox(slide, l, t, w, h, text="", size=14, bold=False, color=C_TEXT, align=PP_ALIGN.LEFT, font_name=FONT_ZH, valign=MSO_ANCHOR.TOP):
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = valign
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    p = tf.paragraphs[0]
    p.alignment = align
    r = p.add_run()
    r.text = text
    r.font.name = font_name
    r.font.size = Pt(size)
    r.font.bold = bold
    r.font.color.rgb = color
    return tb


def add_bullets(slide, l, t, w, h, items, size=13, line_spacing=1.22):
    """items: list of (bold_prefix, text, prefix_color_or_None)"""
    tb = slide.shapes.add_textbox(Inches(l), Inches(t), Inches(w), Inches(h))
    tf = tb.text_frame
    tf.word_wrap = True
    tf.margin_left = Inches(0.06)
    tf.margin_right = Inches(0.06)
    tf.margin_top = Inches(0.04)
    tf.margin_bottom = Inches(0.04)
    for idx, (pref, body, pcol) in enumerate(items):
        p = tf.paragraphs[0] if idx == 0 else tf.add_paragraph()
        p.space_after = Pt(5)
        p.line_spacing = line_spacing
        if pref:
            r0 = p.add_run()
            r0.text = pref
            r0.font.name = FONT_ZH
            r0.font.size = Pt(size)
            r0.font.bold = True
            r0.font.color.rgb = pcol if pcol else C_NAVY
        r1 = p.add_run()
        r1.text = body
        r1.font.name = FONT_ZH
        r1.font.size = Pt(size)
        r1.font.color.rgb = C_TEXT
    return tb


def fit_picture(slide, img_path, l, t, max_w, max_h, caption=None, border=True):
    """保持原图宽高比居中放入指定矩形区域，可选下方配简洁图题。"""
    assert os.path.exists(img_path), f"Missing image: {img_path}"
    cap_h = 0.28 if caption else 0.0
    avail_h = max_h - cap_h
    with Image.open(img_path) as im:
        iw, ih = im.size
    ratio = iw / ih
    if max_w / avail_h > ratio:
        ph = avail_h
        pw = ph * ratio
    else:
        pw = max_w
        ph = pw / ratio
    px = l + (max_w - pw) / 2
    py = t + (avail_h - ph) / 2

    if border:
        add_rect(slide, px - 0.03, py - 0.03, pw + 0.06, ph + 0.06, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.0, rounded=False)
    slide.shapes.add_picture(img_path, Inches(px), Inches(py), width=Inches(pw), height=Inches(ph))
    if caption:
        add_textbox(slide, l, py + ph + 0.04, max_w, 0.25, caption, size=10.5, bold=True, color=C_MUTED, align=PP_ALIGN.CENTER)


def add_header(slide, tag, title, page_num, total_pages=13):
    set_bg(slide, C_BG)
    # 顶部蓝色细条
    add_rect(slide, 0, 0, 13.333, 0.08, fill_color=C_NAVY, line_color=None, rounded=False)
    # 左侧模块标签胶囊
    pill = add_rect(slide, 0.45, 0.24, 1.85, 0.34, fill_color=C_NAVY, line_color=None, rounded=True)
    if len(pill.adjustments) > 0:
        pill.adjustments[0] = 0.35
    add_textbox(slide, 0.45, 0.24, 1.85, 0.34, tag, size=11, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    # 页面主标题
    add_textbox(slide, 2.42, 0.20, 9.8, 0.44, title, size=21, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)
    # 右上页码
    add_textbox(slide, 12.15, 0.24, 0.75, 0.34, f"{page_num:02d} / {total_pages}", size=11, bold=True, color=C_MUTED, align=PP_ALIGN.RIGHT, valign=MSO_ANCHOR.MIDDLE)
    # 标题底部分割线
    add_rect(slide, 0.45, 0.70, 12.43, 0.02, fill_color=C_BORDER, line_color=None, rounded=False)


def add_styled_table(slide, l, t, w, h, headers, rows, col_ratios, font_size=10.5):
    tbl_shp = slide.shapes.add_table(len(rows) + 1, len(headers), Inches(l), Inches(t), Inches(w), Inches(h))
    tbl = tbl_shp.table
    for ci, r_ratio in enumerate(col_ratios):
        tbl.columns[ci].width = Inches(w * r_ratio)

    for ci, h_txt in enumerate(headers):
        cell = tbl.cell(0, ci)
        cell.fill.solid()
        cell.fill.fore_color.rgb = C_NAVY
        cell.vertical_anchor = MSO_ANCHOR.MIDDLE
        p = cell.text_frame.paragraphs[0]
        p.alignment = PP_ALIGN.CENTER
        r = p.add_run()
        r.text = h_txt
        r.font.name = FONT_ZH
        r.font.size = Pt(font_size)
        r.font.bold = True
        r.font.color.rgb = C_WHITE

    for ri, row in enumerate(rows):
        bg_c = C_WHITE if ri % 2 == 0 else RGBColor(241, 245, 249)
        for ci, val in enumerate(row):
            cell = tbl.cell(ri + 1, ci)
            cell.fill.solid()
            cell.fill.fore_color.rgb = bg_c
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.CENTER if ci in (0, len(row) - 1) else PP_ALIGN.LEFT
            r = p.add_run()
            r.text = val
            r.font.name = FONT_MONO if ("0x" in val or "rax" in val or ".s" in val or ".bin" in val) else FONT_ZH
            r.font.size = Pt(font_size - 0.5)
            r.font.bold = (ci == 0)
            r.font.color.rgb = C_NAVY if ci == 0 else C_TEXT
    return tbl_shp


def build_ppt():
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]
    TOTAL = 13

    # ================= P1: 封面页 =================
    s1 = prs.slides.add_slide(blank)
    set_bg(s1, C_NAVY)
    # 右侧装饰几何块
    add_rect(s1, 9.6, 0, 3.733, 7.5, fill_color=RGBColor(26, 63, 118), line_color=None, rounded=False)
    add_rect(s1, 10.4, 1.0, 2.4, 5.5, fill_color=RGBColor(35, 84, 152), line_color=None, rounded=True)
    add_textbox(s1, 10.55, 2.2, 2.1, 3.0, "x86-64\nNASM\nELF64\nsyscall\nPIC\nZero-Free", size=22, bold=True, color=RGBColor(147, 197, 253), align=PP_ALIGN.CENTER, font_name=FONT_MONO)

    add_rect(s1, 0.85, 1.45, 2.5, 0.42, fill_color=RGBColor(37, 99, 235), line_color=None, rounded=True)
    add_textbox(s1, 0.85, 1.45, 2.5, 0.42, "《汇编语言》期中作业汇报", size=13, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
    add_textbox(s1, 0.85, 2.15, 8.5, 1.5, "SEED 2.0 amd64\nShellcode 开发实验", size=40, bold=True, color=C_WHITE)
    add_textbox(s1, 0.85, 3.85, 8.3, 0.7, "从 ELF 目标文件、重定位机制到位置无关与零字节消除的汇编实战", size=16, color=RGBColor(191, 219, 254))
    add_rect(s1, 0.85, 4.85, 7.2, 0.04, fill_color=RGBColor(59, 130, 246), line_color=None, rounded=False)

    add_textbox(s1, 0.85, 5.15, 8.2, 1.2,
                "汇报人：廖川缘     |     学号：20241120161\n"
                "专业班级：网络空间安全 2 班     |     实验环境：SEED Ubuntu 20.04 (x86-64, ASLR=2)",
                size=14, color=RGBColor(226, 232, 240))

    # ================= P2: 目录与汇报主线 =================
    s2 = prs.slides.add_slide(blank)
    add_header(s2, "OVERVIEW", "汇报目录与实验总体推进脉络", 2, TOTAL)
    cards = [
        ("01", "背景约束与 Task 1", "工具链与重定位剖析",
         "• amd64 syscall 调用约定\n• nasm + ld + objcopy 剥离\n• 揭秘 61.5% 零字节与重定位失效", C_BLUE, C_SOFT_BLUE),
        ("02", "Task 2 方法一", "jmp-call-pop 代码段取址",
         "• 利用 call 压栈动态求取地址\n• 4 大手法彻底消除 0x00 (64B->60B)\n• 复杂命令 125B & 环境变量 174B", C_PURPLE, C_SOFT_PURPLE),
        ("03", "Task 3 方法二", "push / rsp 栈上动态构造",
         "• 8 字节切片逆序压栈 & rsp 取址\n• 无需代码段可写 (--omagic)\n• 复杂命令压缩至 89B (省 28.8%)", C_GREEN, C_SOFT_GREEN),
        ("04", "对比总结与安全启示", "底层机制与纵深防御",
         "• 全任务 6 个版本量化对照表\n• 两种方法适用场景与优劣剖析\n• W^X / NX / ASLR / seccomp 防护", C_AMBER, C_SOFT_AMBER),
    ]
    for i, (num, tag, sub, desc, edge_c, bg_c) in enumerate(cards):
        cx = 0.50 + i * 3.12
        add_rect(s2, cx, 1.15, 2.94, 4.45, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.2)
        add_rect(s2, cx, 1.15, 2.94, 0.14, fill_color=edge_c, line_color=None, rounded=False)
        add_rect(s2, cx + 0.24, 1.50, 0.72, 0.56, fill_color=bg_c, line_color=edge_c, line_pt=1.5)
        add_textbox(s2, cx + 0.24, 1.50, 0.72, 0.56, num, size=20, bold=True, color=edge_c, align=PP_ALIGN.CENTER, valign=MSO_ANCHOR.MIDDLE)
        add_textbox(s2, cx + 0.24, 2.22, 2.46, 0.40, tag, size=17, bold=True, color=C_NAVY)
        add_textbox(s2, cx + 0.24, 2.62, 2.46, 0.36, sub, size=13, bold=True, color=edge_c)
        add_rect(s2, cx + 0.24, 3.05, 2.46, 0.02, fill_color=C_BORDER, line_color=None, rounded=False)
        add_textbox(s2, cx + 0.24, 3.22, 2.46, 2.15, desc, size=12.5, color=C_TEXT)

    add_rect(s2, 0.50, 5.90, 12.33, 1.05, fill_color=C_SOFT_BLUE, line_color=C_BLUE, line_pt=1.2)
    add_bullets(s2, 0.70, 6.02, 11.9, 0.85, [
        ("核心目标：", "把课堂汇编指令与寄存器知识落实到一段可脱离 ELF 容器独立运行的机器码上，并通过 GDB 内存验证与手绘白板图讲透「动态取址」与「零字节消除」两大思想。", C_BLUE),
    ], size=13.5)

    # ================= P3: 背景约束 + Excalidraw 图 1 =================
    s3 = prs.slides.add_slide(blank)
    add_header(s3, "BACKGROUND", "amd64 系统调用约定与 Shellcode 两大核心约束", 3, TOTAL)
    # 左侧：系统调用约定小表 + 环境卡
    add_rect(s3, 0.45, 0.92, 4.15, 2.15, fill_color=C_WHITE, line_color=C_BORDER)
    add_textbox(s3, 0.60, 1.02, 3.85, 0.35, "实验环境（SEED Ubuntu 20.04）", size=14, bold=True, color=C_NAVY)
    add_bullets(s3, 0.60, 1.38, 3.85, 1.6, [
        ("架构/工具：", "x86-64 / nasm 2.14.02 / ld / gdb", C_BLUE),
        ("安全配置：", "ASLR = 2（全开，栈/堆地址随机）", C_RED),
        ("核心指令：", "syscall（rax=调用号, rdi/rsi/rdx）", C_GREEN),
    ], size=12)

    add_styled_table(
        s3, 0.45, 3.22, 4.15, 3.85,
        ["调用号", "系统调用", "关键参数寄存器"],
        [
            ["rax=1", "write", "rdi=fd, rsi=buf, rdx=len"],
            ["rax=59", "execve", "rdi=file, rsi=argv, rdx=envp"],
            ["rax=60", "exit", "rdi=status (0=正常退出)"],
        ],
        [0.24, 0.24, 0.52],
        font_size=10.5,
    )
    # 右侧：Excalidraw 图 1
    fit_picture(s3, os.path.join(EXC_DIR, "fig1_constraints.png"), 4.78, 0.90, 8.10, 6.20,
                "图 1（手绘白板）为什么常规 ELF 不能直接当 Shellcode？—— 两大约束", border=True)

    # ================= P4: Task 1 工具链与机器码剥离 =================
    s4 = prs.slides.add_slide(blank)
    add_header(s4, "TASK 1", "汇编工具链贯通与纯机器码提取（hello.s → 39 B）", 4, TOTAL)
    add_rect(s4, 0.45, 0.88, 12.43, 0.52, fill_color=C_SOFT_BLUE, line_color=C_BLUE, line_pt=1.0)
    add_textbox(s4, 0.60, 0.94, 12.1, 0.40,
                "实测链条：hello.s (444 B) ─[nasm -f elf64]→ hello.o (848 B) ─[ld]→ hello (8888 B)  |  objcopy 剥离 .text = 39 B 纯机器码",
                size=13, bold=True, color=C_NAVY, valign=MSO_ANCHOR.MIDDLE)

    # 左上：hello.s 源码裁剪图
    fit_picture(s4, os.path.join(CROP_DIR, "t1_hello_source.png"), 0.45, 1.54, 6.15, 2.85,
                "裁剪截图：hello.s 源码（write(1, msg, 14) + exit(0)）")
    # 左下：编译链接运行 + objcopy 提取 39B 裁剪图
    fit_picture(s4, os.path.join(CROP_DIR, "t1_compile_run.png"), 0.45, 4.50, 6.15, 1.25,
                "裁剪截图：nasm 汇编 → ld 链接 → ./hello 输出 rc=0")
    fit_picture(s4, os.path.join(CROP_DIR, "t1_extract_39b.png"), 0.45, 5.82, 6.15, 1.40,
                "裁剪截图：objcopy 剥离 .text 段（纯机器码正好 39 字节）")
    # 右侧：xxd 十六进制定位 .text (0x200) + 讲解卡
    fit_picture(s4, os.path.join(CROP_DIR, "t1_xxd.png"), 6.80, 1.54, 6.08, 4.10,
                "裁剪截图：xxd 核验目标文件，.text 的 39 B 位于偏移 0x200 处")
    add_rect(s4, 6.80, 5.75, 6.08, 1.47, fill_color=C_WHITE, line_color=C_BORDER)
    add_bullets(s4, 6.95, 5.83, 5.80, 1.32, [
        ("三种剥离方式相互印证：", "objdump -d 冒号后字节、xxd 偏移 0x200、objcopy --only-section=.text 结果完全一致。", C_BLUE),
        ("手册勘误实测：", "手册写 mov rdx, 15，实验包实为 14（13 字符 + '\\n'），14 才不溢出 0x00。", C_AMBER),
    ], size=11.5)

    # ================= P5: Task 1 重定位机制与 0 字节发现 =================
    s5 = prs.slides.add_slide(blank)
    add_header(s5, "TASK 1", "重定位剖析与 61.5% 零字节量化发现", 5, TOTAL)
    # 左侧上下两张裁剪核心图
    fit_picture(s5, os.path.join(CROP_DIR, "t1_objdump.png"), 0.45, 0.92, 6.10, 2.75,
                "裁剪截图：hello.o 反汇编（mov rsi, 0x0 占 8 个 0x00）")
    fit_picture(s5, os.path.join(CROP_DIR, "t1_relocation.png"), 0.45, 3.78, 6.10, 3.45,
                "裁剪截图：readelf -r 重定位记录 vs 链接后改写为 0x402000")

    # 右侧：发现卡 + 零字节统计表
    add_rect(s5, 6.75, 0.92, 6.13, 2.55, fill_color=C_SOFT_AMBER, line_color=C_AMBER, line_pt=1.2)
    add_textbox(s5, 6.92, 1.02, 5.80, 0.35, "关键发现：为什么剥离的 hello.bin 无法单独跑？", size=14, bold=True, color=C_AMBER)
    add_bullets(s5, 6.92, 1.40, 5.80, 1.98, [
        ("1. 地址尚未确定：", "汇编阶段 msg 在 .rodata 的地址未知，nasm 只能将 mov rsi, msg 填为 8 个 0x00，并在 .rela.text 偏移 7 处登记 R_X86_64_64。", C_RED),
        ("2. 必须依赖链接器：", "只有 ld 链接时才把 0x402000 填回指令；脱离链接器即指向非法地址 0x0。", C_BLUE),
        ("3. 满屏零字节：", "39 B 中竟含 24 个 0x00（61.5%），一经 strcpy 必被截断！", C_NAVY),
    ], size=12)

    add_styled_table(
        s5, 6.75, 3.65, 6.13, 3.55,
        ["hello.o 指令", "机器码", "0 字节数", "来源说明"],
        [
            ["mov edi, 1", "bf 01 00 00 00", "3", "32 位立即数高位补零"],
            ["mov rsi, msg", "48 be 00*8", "8", "未重定位符号占位"],
            ["mov edx, 14", "ba 0e 00 00 00", "3", "32 位立即数高位补零"],
            ["mov eax, 1 / 60", "b8 01/3c 00 00 00", "3 + 3", "系统调用号高位补零"],
            ["mov edi, 0", "bf 00 00 00 00", "4", "立即数 0 编码"],
            ["合计", "39 字节", "24 (61.5%)", "必须消除并自取址"],
        ],
        [0.26, 0.28, 0.16, 0.30],
        font_size=10,
    )

    # ================= P6: Task 2 方法一思想 Excalidraw 图 2 =================
    s6 = prs.slides.add_slide(blank)
    add_header(s6, "TASK 2 · PRINCIPLE", "方法一核心思想：jmp - call - pop 动态取址", 6, TOTAL)
    fit_picture(s6, os.path.join(EXC_DIR, "fig2_jmp_call_pop.png"), 0.45, 0.88, 12.43, 5.45, None, border=True)
    add_rect(s6, 0.45, 6.42, 12.43, 0.80, fill_color=C_WHITE, line_color=C_BLUE, line_pt=1.0)
    add_bullets(s6, 0.65, 6.48, 12.05, 0.70, [
        ("思想精髓：", "不写死地址，而是用 call 把紧跟其后的数据区当作返回地址压栈，再由 pop rbx 接住，最后以 rbx 为基址原地构造 argv[]；test 需加 ld --omagic 使 .text 可写。", C_BLUE),
    ], size=12.5)

    # ================= P7: Task 2.a GDB 实测验证 =================
    s7 = prs.slides.add_slide(blank)
    add_header(s7, "TASK 2.a", "mysh64 官方示例运行与 GDB 内存实测验证", 7, TOTAL)
    fit_picture(s7, os.path.join(CROP_DIR, "t2a_objdump.png"), 0.45, 0.90, 5.75, 4.15,
                "裁剪截图：mysh64.o 反汇编（带 12 个 0x00 及 AAAA/BBBB 占位）")
    fit_picture(s7, os.path.join(CROP_DIR, "t2a_run_shell.png"), 0.45, 5.15, 5.75, 2.05,
                "裁剪截图：ld --omagic 链接运行 ./mysh64 成功弹出 shell (id=seed)")

    # 右侧：两张核心 GDB 裁剪图 + 解读
    fit_picture(s7, os.path.join(CROP_DIR, "t2a_gdb_rbx.png"), 6.40, 0.90, 6.48, 2.25,
                "裁剪截图：GDB 单步 pop rbx 后，rbx = 0x4000a8 精准指向 \"/bin/sh\"")
    fit_picture(s7, os.path.join(CROP_DIR, "t2a_gdb_argv.png"), 6.40, 3.25, 6.48, 2.40,
                "裁剪截图：GDB 查看 rbx+8，确认 argv[0]=0x4000a8，argv[1]=0x0")
    add_rect(s7, 6.40, 5.75, 6.48, 1.45, fill_color=C_SOFT_GREEN, line_color=C_GREEN, line_pt=1.2)
    add_bullets(s7, 6.55, 5.83, 6.18, 1.30, [
        ("GDB 实证结果：", "断点在 one (0x400082) 后单步执行 pop rbx，rip=0x400083，rbx 恰好等于数据区 0x4000a8。", C_GREEN),
        ("数据区原地改写：", "原 'AAAAAAAA'/'BBBBBBBB' 占位在运行期被改写为 argv[0]=0x4000a8、argv[1]=0，随后 syscall 成功。", C_NAVY),
    ], size=12)

    # ================= P8: Task 2.b 消除 0 字节 =================
    s8 = prs.slides.add_slide(blank)
    add_header(s8, "TASK 2.b", "消除 0x00 字节四大技巧与去零实测对比（64 B → 60 B）", 8, TOTAL)
    fit_picture(s8, os.path.join(EXC_DIR, "fig3_zero_elimination.png"), 0.42, 0.90, 7.60, 4.15,
                "图 3（手绘白板）消除 0x00 字节四大改写手法总结")
    fit_picture(s8, os.path.join(CROP_DIR, "t2b_run_shell.png"), 0.42, 5.15, 7.60, 2.05,
                "裁剪截图：去零版 mysh64_z 功能完全不变，同样拿到 shell")

    # 右侧：原始 12 个零 vs 去零 0 个零 裁剪对比图
    fit_picture(s8, os.path.join(CROP_DIR, "t2a_zeros_orig.png"), 8.18, 0.90, 4.70, 2.25,
                "裁剪截图：原始 mysh64.o（64 字节，含 12 个零字节）")
    fit_picture(s8, os.path.join(CROP_DIR, "t2b_zerocheck.png"), 8.18, 3.25, 4.70, 3.95,
                "裁剪截图：去零对比（64 B / 12 零 → 60 B / 0 零）与 xxd 全览")

    # ================= P9: Task 2.c & 2.d 复杂命令与环境变量 =================
    s9 = prs.slides.add_slide(blank)
    add_header(s9, "TASK 2.c & 2.d", "多参数复杂命令与环境变量传递（argv[4] & envp[4]）", 9, TOTAL)
    # 左栏 Task 2.c
    add_rect(s9, 0.45, 0.88, 6.08, 6.32, fill_color=C_WHITE, line_color=C_BLUE, line_pt=1.3)
    add_textbox(s9, 0.62, 0.98, 5.75, 0.36, "Task 2.c：执行 /bin/bash -c \"echo hello; ls -la\"", size=14.5, bold=True, color=C_BLUE)
    add_bullets(s9, 0.62, 1.36, 5.75, 1.05, [
        ("数据区布局：", "3 个串用 0xFF 占位，运行时 mov byte [rbx+off], al 批量填 0；随后构造 4 指针 argv[0..3]。", C_NAVY),
        ("量化成果：", "机器码 125 字节，0 个零字节，成功回显 hello 与目录列表。", C_GREEN),
    ], size=11.5)
    fit_picture(s9, os.path.join(CROP_DIR, "t2c_run.png"), 0.62, 2.45, 5.75, 2.55,
                "裁剪截图：mysh_bash64 编译运行输出 hello 与 ls -la")
    fit_picture(s9, os.path.join(CROP_DIR, "t2c_zerocheck.png"), 0.62, 5.08, 5.75, 2.00,
                "裁剪截图：mysh_bash64 体积 125 B，count(0) = 0")

    # 右栏 Task 2.d
    add_rect(s9, 6.80, 0.88, 6.08, 6.32, fill_color=C_WHITE, line_color=C_PURPLE, line_pt=1.3)
    add_textbox(s9, 6.97, 0.98, 5.75, 0.36, "Task 2.d：execve 传递环境变量数组 envp[]", size=14.5, bold=True, color=C_PURPLE)
    add_bullets(s9, 6.97, 1.36, 5.75, 1.05, [
        ("核心扩展：", "程序改为 /usr/bin/env，除 argv[0..1] 置入 rdi/rsi 外，构造 envp[0..3] 指针数组并用 lea rdx, [rbx+0x41] 传参。", C_NAVY),
        ("量化成果：", "机器码 174 字节，0 个零字节，按序输出 aaa/bbb/ccc。", C_GREEN),
    ], size=11.5)
    fit_picture(s9, os.path.join(CROP_DIR, "t2d_run.png"), 6.97, 2.45, 5.75, 2.15,
                "裁剪截图：/usr/bin/env 精准输出三个自定义环境变量")
    fit_picture(s9, os.path.join(CROP_DIR, "t2d_zerocheck.png"), 6.97, 4.70, 5.75, 2.38,
                "裁剪截图：myenv64 体积 174 B，count(0) = 0")

    # ================= P10: Task 3 方法二思想 Excalidraw 图 4 =================
    s10 = prs.slides.add_slide(blank)
    add_header(s10, "TASK 3 · PRINCIPLE", "方法二核心思想：利用栈帧（push / rsp）动态构造数据", 10, TOTAL)
    fit_picture(s10, os.path.join(EXC_DIR, "fig4_push_rsp_stack.png"), 0.45, 0.88, 12.43, 5.45, None, border=True)
    add_rect(s10, 0.45, 6.42, 12.43, 0.80, fill_color=C_WHITE, line_color=C_GREEN, line_pt=1.0)
    add_bullets(s10, 0.65, 6.48, 12.05, 0.70, [
        ("核心突破：", "彻底摆脱「修改代码段」的限制！把字符串和 argv[] 全放在天然可写的栈区，官方 /bin//sh 仅需 30 B，复杂命令 bash -c 无需 --omagic 即可直接编译运行。", C_GREEN),
    ], size=12.5)

    # ================= P11: Task 3.a 实测结果与体积飞跃 =================
    s11 = prs.slides.add_slide(blank)
    add_header(s11, "TASK 3.a", "bash_sh64 实测验证：89 字节零 0x00 实现同等复杂命令", 11, TOTAL)
    fit_picture(s11, os.path.join(CROP_DIR, "t3a_run.png"), 0.45, 0.92, 6.45, 3.65,
                "裁剪截图：常规 ld 链接（无需 --omagic）运行 bash_sh64 成功输出 hello 与目录")
    fit_picture(s11, os.path.join(CROP_DIR, "t3a_zerocheck.png"), 0.45, 4.68, 6.45, 2.52,
                "裁剪截图：objcopy 抽出 .text 仅 89 字节，0 个零字节")

    # 右侧：量化飞跃分析与编码技巧卡
    add_rect(s11, 7.12, 0.92, 5.76, 2.75, fill_color=C_SOFT_GREEN, line_color=C_GREEN, line_pt=1.4)
    add_textbox(s11, 7.30, 1.04, 5.40, 0.40, "体积对比飞跃：125 B → 89 B（压缩 28.8%）", size=16, bold=True, color=C_GREEN)
    add_bullets(s11, 7.30, 1.50, 5.40, 2.05, [
        ("为何体积更短？", "省去了 jmp-call-pop 跳转指令、0xFF 运行时修补序列，以及原本在数据区的 AAAAAAAA/BBBBBBBB 占位空间。", C_NAVY),
        ("代码与数据分离：", "objdump 反汇编不会再把 ASCII 字符串误解成乱码指令，且可直接在标准只读 .text 段下运行。", C_BLUE),
    ], size=12.5)

    add_rect(s11, 7.12, 3.85, 5.76, 3.35, fill_color=C_WHITE, line_color=C_BORDER, line_pt=1.1)
    add_textbox(s11, 7.30, 3.96, 5.40, 0.36, "Task 3.a 逆序压栈核心编码技巧（无零构造）", size=14.5, bold=True, color=C_NAVY)
    add_bullets(s11, 7.30, 4.38, 5.40, 2.70, [
        ("1. 尾字节用低位寄存器：", "例如 '/bin/bash' 共 9 B：先 xor rax,rax; mov al,'h'; push rax 压入 'h'+7个0，再 push '/bin/bas' 小端序机器码！", C_AMBER),
        ("2. 短串凑偶或 ax 压栈：", "'-c' 仅 2 B，先清 rax 再 mov ax, 0x632d ('-c') 压入 8 B 栈槽，自然带末尾 0x00 且机器码零 00。", C_BLUE),
        ("3. 等长命令块反转：", "'echo hello; ls -la' 切为 'echo hel'+'lo; ls -'+'la\\0'，逐块倒序压入。", C_PURPLE),
    ], size=12)

    # ================= P12: 两种方法本质对比与安全防御 (Excalidraw 图 5) =================
    s12 = prs.slides.add_slide(blank)
    add_header(s12, "COMPARE & DEFENSE", "两种取址方法对比总结与底层安全防御启示", 12, TOTAL)
    fit_picture(s12, os.path.join(EXC_DIR, "fig5_method_compare.png"), 0.45, 0.88, 12.43, 6.28,
                "图 5（手绘白板）call/pop vs push/rsp 全面对比与操作系统纵深防御映射", border=True)

    # ================= P13: 量化数据总表与汇报结语 =================
    s13 = prs.slides.add_slide(blank)
    add_header(s13, "SUMMARY", "全实验量化数据汇总与核心结论", 13, TOTAL)
    add_styled_table(
        s13, 0.45, 0.92, 12.43, 3.15,
        ["实验任务", "源文件", "取址方案", "机器码长度", "0x00 个数", "实测验证结果"],
        [
            ["Task 1", "hello.s", "符号重定位 (.rodata)", "39 B", "24 (61.5%)", "不可脱离链接器单独运行"],
            ["Task 2.a", "mysh64.s", "方法一 (call/pop)", "64 B", "12", "成功拿到 /bin/sh（需 --omagic）"],
            ["Task 2.b", "mysh64_z.s", "方法一 (去零版)", "60 B", "0", "功能不变，全部零字节消除"],
            ["Task 2.c", "mysh_bash64.s", "方法一 (复杂命令)", "125 B", "0", "成功执行 echo hello; ls -la"],
            ["Task 2.d", "myenv64.s", "方法一 (环境变量)", "174 B", "0", "env 正确输出 aaa/bbb/ccc"],
            ["Task 3.a", "bash_sh64.s", "方法二 (push/rsp)", "89 B", "0", "无需 --omagic，体积再省 28.8%"],
        ],
        [0.12, 0.17, 0.21, 0.13, 0.13, 0.24],
        font_size=10.5,
    )

    add_rect(s13, 0.45, 4.25, 8.20, 2.85, fill_color=C_WHITE, line_color=C_BORDER)
    add_textbox(s13, 0.65, 4.36, 7.80, 0.36, "本次期中实验的三点核心收获", size=15, bold=True, color=C_NAVY)
    add_bullets(s13, 0.65, 4.78, 7.80, 2.25, [
        ("1. 透彻理解链接与重定位：", "亲手对照 hello.o 与 hello 看出编译器如何填 0 与登记 R_X86_64_64，理解为何位置无关代码是动态运行基石。", C_BLUE),
        ("2. 熟练驾驭指令编码级优化：", "通过 xor 清零、al/ax 低位传送、0xFF 回填与小端序切片，深刻掌握机器码字节长度与编码规律。", C_GREEN),
        ("3. 建立攻防一体的系统视角：", "从实验环境限制反推 W^X/NX、ASLR 与安全函数规范的防护原理，做到知其然更知其所以然。", C_AMBER),
    ], size=12)

    add_rect(s13, 8.85, 4.25, 4.03, 2.85, fill_color=C_NAVY, line_color=None)
    add_textbox(s13, 9.05, 4.65, 3.63, 1.2, "汇报完毕\n感谢各位老师批评指正！", size=22, bold=True, color=C_WHITE, align=PP_ALIGN.CENTER)
    add_textbox(s13, 9.05, 6.05, 3.63, 0.80, "汇报人：廖川缘 (20241120161)\n网络空间安全 2 班", size=12.5, color=RGBColor(191, 219, 254), align=PP_ALIGN.CENTER)

    prs.save(OUT_PPT)
    print("Successfully built PPT:", OUT_PPT)


if __name__ == "__main__":
    build_ppt()
