# -*- coding: utf-8 -*-
"""
build_asm_lab_doc.py —— 《汇编语言实验》（实验一～四）Word 报告生成器

时间   : 2026-12-05
原因   : 以 docs/汇编语言实验.docx 为只读底稿，自动填入封面与 4 张实验登记表信息、
         各实验重要源码与分析、密码算法描述、x86/x64 反汇编逐行解析、全部真实截图与
         图注、各实验小结，输出排版规范的最终 Word 报告。
结果   : 输出至 task/汇编语言/《汇编语言实验》报告_20241120161_廖川缘.docx。
"""
import os
import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt, RGBColor

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TMPL = os.path.join(ROOT, "docs", "汇编语言实验.docx")
OUT_DOCX = os.path.join(ROOT, "task", "汇编语言", "《汇编语言实验》报告_20241120161_廖川缘.docx")
SRC_DIR = os.path.join(ROOT, "script", "asm_lab_sources")
SHOT_DIR = os.path.join(ROOT, "screenshots", "asm_lab")

STUDENT_NAME = "廖川缘"
STUDENT_ID = "20241120161"
STUDENT_NO = "30"


def read_src(filename):
    with open(os.path.join(SRC_DIR, filename), "r", encoding="utf-8") as f:
        return f.read().rstrip()


def set_run_font(run, cn="宋体", en="Times New Roman", size_pt=10.5, bold=False, color=None):
    run.bold = bold
    run.font.size = Pt(size_pt)
    run.font.name = en
    rPr = run._element.get_or_add_rPr()
    rFonts = rPr.find(qn("w:rFonts"))
    if rFonts is None:
        rFonts = OxmlElement("w:rFonts")
        rPr.insert(0, rFonts)
    rFonts.set(qn("w:ascii"), en)
    rFonts.set(qn("w:hAnsi"), en)
    rFonts.set(qn("w:eastAsia"), cn)
    if color is not None:
        run.font.color.rgb = RGBColor(*color)


def shade_paragraph(p, fill_hex="F5F7FA", border_hex="D0D7DE"):
    pPr = p._p.get_or_add_pPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"), "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"), fill_hex)
    pPr.append(shd)
    pBdr = OxmlElement("w:pBdr")
    for side in ("top", "left", "bottom", "right"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"), "single")
        b.set(qn("w:sz"), "4")
        b.set(qn("w:space"), "4")
        b.set(qn("w:color"), border_hex)
        pBdr.append(b)
    pPr.append(pBdr)


def insert_p_after(ref_p):
    new_p = OxmlElement("w:p")
    ref_p._p.addnext(new_p)
    return docx.text.paragraph.Paragraph(new_p, ref_p._parent)


class Builder:
    def __init__(self, doc):
        self.doc = doc

    def add_body(self, anchor, text, bold_prefix=None, indent=True):
        p = insert_p_after(anchor)
        pf = p.paragraph_format
        pf.space_before = Pt(2)
        pf.space_after = Pt(4)
        pf.line_spacing = 1.25
        if indent:
            pf.first_line_indent = Cm(0.74)
        if bold_prefix:
            r0 = p.add_run(bold_prefix)
            set_run_font(r0, size_pt=10.5, bold=True)
        r = p.add_run(text)
        set_run_font(r, size_pt=10.5)
        return p

    def add_code(self, anchor, code_text, title=None):
        cur = anchor
        if title:
            p_t = insert_p_after(cur)
            p_t.paragraph_format.space_before = Pt(4)
            p_t.paragraph_format.space_after = Pt(2)
            p_t.paragraph_format.keep_with_next = True
            rt = p_t.add_run(title)
            set_run_font(rt, cn="黑体", en="Times New Roman", size_pt=9.5, bold=True, color=(31, 78, 121))
            cur = p_t
        p = insert_p_after(cur)
        pf = p.paragraph_format
        pf.space_before = Pt(2)
        pf.space_after = Pt(5)
        pf.line_spacing = 1.08
        pf.left_indent = Cm(0.3)
        pf.right_indent = Cm(0.3)
        pf.keep_together = False  # 长代码块允许跨页避免大段留白
        shade_paragraph(p)
        r = p.add_run(code_text)
        set_run_font(r, cn="宋体", en="Consolas", size_pt=8.5, color=(24, 24, 24))
        return p

    def add_figure(self, anchor, rel_path, caption, width_cm=15.0):
        img_path = os.path.join(SHOT_DIR, rel_path)
        if not os.path.exists(img_path):
            return self.add_body(anchor, f"【待补图：{rel_path} — {caption}】", indent=False)
        p_img = insert_p_after(anchor)
        p_img.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_img.paragraph_format.space_before = Pt(4)
        p_img.paragraph_format.space_after = Pt(2)
        p_img.paragraph_format.keep_with_next = True
        p_img.add_run().add_picture(img_path, width=Cm(width_cm))

        p_cap = insert_p_after(p_img)
        p_cap.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p_cap.paragraph_format.space_before = Pt(0)
        p_cap.paragraph_format.space_after = Pt(6)
        rc = p_cap.add_run(caption)
        set_run_font(rc, cn="宋体", en="Times New Roman", size_pt=9.5, bold=False, color=(64, 64, 64))
        return p_cap


def fill_tables_and_cover(doc):
    # 封面学号与姓名（[P6]）
    for p in doc.paragraphs[:15]:
        if "学号：" in p.text and "姓名：" in p.text:
            p.text = ""
            r = p.add_run(f"学号：{STUDENT_ID}         姓名：{STUDENT_NAME}")
            set_run_font(r, cn="宋体", en="Times New Roman", size_pt=14, bold=False)
            break

    # 4 张实验登记表（Table 1..4）
    for tbl in doc.tables[1:]:
        if len(tbl.rows) >= 1 and len(tbl.rows[0].cells) >= 8:
            cells = tbl.rows[0].cells
            for idx, val in ((1, STUDENT_NAME), (3, STUDENT_ID), (7, STUDENT_NO)):
                cells[idx].text = ""
                p = cells[idx].paragraphs[0]
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
                r = p.add_run(val)
                set_run_font(r, size_pt=10.5)


def replace_placeholder(p, new_text=None):
    """清空模板占位提示语，若提供 new_text 则原地改写，否则删除该占位段并返回前一段。"""
    if new_text is not None:
        p.text = ""
        p.paragraph_format.first_line_indent = Cm(0.74)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(4)
        p.paragraph_format.line_spacing = 1.25
        r = p.add_run(new_text)
        set_run_font(r, size_pt=10.5)
        return p
    prev = p._p.getprevious()
    parent = p._parent
    p._p.getparent().remove(p._p)
    return docx.text.paragraph.Paragraph(prev, parent)


def main():
    doc = docx.Document(TMPL)
    fill_tables_and_cover(doc)
    b = Builder(doc)

    # 先按索引定位关键段落（在插入新段落前锁定对象引用）
    ps = list(doc.paragraphs)
    # 校验关键锚点，确保与模板一致
    assert "此位置插入实验源码与分析" in ps[137].text
    assert "此位置插入密码算法描述" in ps[142].text
    assert "分析c语言if对应的汇编语句" in ps[161].text
    assert "参数如何传递" in ps[169].text
    assert "实验三 小结" in ps[193].text
    assert "实验四 小结" in ps[209].text

    # ==================== 实验一：Windows 内联汇编编程 ====================
    # 内容1 源码与分析
    cur = replace_placeholder(ps[137])
    cur = b.add_code(cur, read_src("exp1_1_array.c"), "代码 1-1：exp1_1_array.c（Win32 MSVC 内联汇编数组统计）")
    cur = b.add_body(
        cur,
        "源码分析：在 Visual Studio Win32（x86）平台关闭优化（/Od）下使用 __asm 块编写全部统计逻辑。"
        "首先以 lea esi, wx 获取数组首地址，用 eax、ebx 分别保存当前最大值与最小值并初始化为 wx[0]，"
        "用 edx、edi 分别统计正数和负数个数。循环体中通过 cmp ecx, eax / jle 与 cmp ecx, ebx / jge "
        "执行带符号整数比较更新极值，再以 cmp ecx, 0 配合 jg/jl 区分正数与负数（元素 0 既不计入正数也不计入负数），"
        "每轮指针 esi 递增 4 字节遍历全部 10 个 32 位 int 元素，最后写回 C 变量输出。"
    )

    # 内容1 结果与分析
    cur = replace_placeholder(ps[139])
    cur = b.add_figure(cur, "exp1/01-array-build-run.png", "图 1-1 Visual Studio 2026 中 Exp1_1_Array 编译链接成功与运行结果")
    cur = b.add_body(
        cur,
        "结果分析：在 Visual Studio 2026（Debug | Win32）中重新生成解决方案零错误零警告，运行后输出数组 "
        "wx[10] = {25, -14, 0, 89, -37, 12, -5, 64, 3, -21}，求得最大值 max = 89、最小值 min = -37、"
        "正数个数 = 5（25, 89, 12, 64, 3）、负数个数 = 4（-14, -37, -5, -21），0 未被误计，与人工验算完全一致。"
    )

    # 内容2 密码算法描述
    cur = replace_placeholder(ps[142])
    cur = b.add_body(
        cur,
        "算法设计分为两个阶段，核心运算全部由 x86 内联汇编指令完成：（1）种子混合阶段：将 32 位状态寄存器 eax "
        "初始化为黄金分割常数 0x9E3779B9，逐字节读取姓名拼音并执行循环左移（rol eax, 5）、异或（xor）与常数加扰；"
        "随后逐字节读取学号，执行循环右移（ror eax, 7）、异或及线性同余扰动（eax = eax * 1664525 + 1013904223），"
        "使输入字符的任意微小改动都能雪崩扩散至整个 32 位状态字。（2）多类字符映射阶段：循环生成 16 位密码，每位先以 "
        "rol(eax, 3) ^ (eax >> 11) + 0x27D4EB2D 迭代状态，再按位置索引 i % 4 轮换映射到大写字母（24 个去混淆字符）、"
        "小写字母（25 个）、数字（10 个）和特殊符号（13 个）四类字符表（通过无符号除法 div 取余查表），从而保证输出密码"
        "同时覆盖四类字符、具备较高的字符集复杂度与确定性可复现特性。"
    )

    # 内容2 源码与分析
    cur = replace_placeholder(ps[144])
    cur = b.add_code(cur, read_src("exp1_2_passwd.c"), "代码 1-2：exp1_2_passwd.c（Win32 MSVC 内联汇编 16 位密码生成器）")
    cur = b.add_body(
        cur,
        "源码分析：C 语言仅负责调用 scanf_s 读入姓名拼音与学号及 printf 打印最终结果。内联汇编使用 movzx edx, byte ptr [esi] "
        "零扩展读取每个字符避免符号位污染，使用 rol/ror 与 imul 构造非线性混淆，并在取模映射前执行 xor edx, edx 清零高 32 位以防止 "
        "32 位无符号除法 div esi 触发除溢出异常（#DE），同时用 push eax / pop eax 保护迭代状态字不被商覆盖。"
    )

    # 内容2 结果与分析
    cur = replace_placeholder(ps[146])
    cur = b.add_figure(cur, "exp1/02-passwd-build-run.png", "图 1-2 Visual Studio 2026 中 Exp1_2_Passwd 编译运行与 16 位密码生成结果")
    cur = b.add_body(
        cur,
        "结果分析：在 Visual Studio 2026 中编译链接成功后，输入姓名拼音 liaochuanyuan 与学号 20241120161，"
        "程序生成 16 位密码 Wk8&Mv7!Jm9=Gr5^。该密码包含大写字母（W/M/J/G）、小写字母（k/v/m/r）、"
        "数字（8/7/9/5）和特殊符号（&/!/=/^）共四类字符，满足高复杂度密码生成要求。"
    )

    # 内容3 源码与分析
    cur = replace_placeholder(ps[149])
    cur = b.add_code(cur, read_src("exp1_3_msgbox.c"), "代码 1-3：exp1_3_msgbox.c（x86 内联汇编直接调用 MessageBoxA）")
    cur = b.add_body(
        cur,
        "源码分析：Windows API 函数 MessageBoxA 采用 __stdcall（WINAPI）调用约定：参数须按从右向左顺序依次压栈"
        "（uType -> lpCaption -> lpText -> hWnd），调用完毕后由被调用函数自身执行 ret 16 平衡栈空间，因此 caller 无需再执行 add esp。"
        "代码中通过函数指针变量 pMsgBox 保存 MessageBoxA 入口地址，使用 call dword ptr [pMsgBox] 间接调用，并将 eax 中的返回值存入 mb_res。"
    )

    # 内容3 结果与分析
    cur = replace_placeholder(ps[151])
    cur = b.add_figure(cur, "exp1/03-msgbox-build-run.png", "图 1-3 Visual Studio 2026 中 Exp1_3_MsgBox 编译链接成功与 MessageBoxA 对话框弹出")
    cur = b.add_body(
        cur,
        "结果分析：在 Visual Studio 2026 中成功编译链接并运行后，系统正确弹出标题为“汇编语言实验一 - 廖川缘 (20241120161)”、"
        "带信息图标与个人学号姓名正文的 Windows 标准对话框，点击“确定”后返回值 eax 为 1（IDOK），验证了 __stdcall 栈传参与 API 调用机制。"
    )

    # 实验一 小结
    replace_placeholder(
        ps[153],
        "本次实验遇到了三个典型问题并已逐一解决：（1）MSVC 编译器仅在 Win32（x86）平台支持 __asm 内联汇编块，x64 下会报不支持内联汇编错误，"
        "将项目平台显式锁定为 Win32 后编译通过；（2）在内容 3 中最初将返回值 C 变量命名为 ret，触发 MSVC 警告 C4405（与汇编指令助记符重名），"
        "重命名为 mb_res 后消除告警；（3）密码生成器使用 div 指令取余前必须先 xor edx, edx 清零 edx，否则残留高位会导致整数溢出异常。"
        "通过本次实践，掌握了 Win32 内联汇编与 C 语言混合编程、寄存器保护及 __stdcall Windows API 调用规范。"
    )

    # ==================== 实验二：C 语言程序调试与逆向分析 ====================
    # 内容1：if / switch / for
    cur = replace_placeholder(ps[161])
    cur = b.add_figure(cur, "exp2/01-ctrl-if-disasm.png", "图 2-1 Visual Studio 2026 反汇编窗口中 if 结构的汇编实现（/Od 禁止优化）")
    cur = b.add_code(
        cur,
        "; if (wx1 == wx2) ... else ...\n"
        "mov  DWORD PTR _wx1$[ebp], 1       ; wx1 = 1\n"
        "mov  DWORD PTR _wx2$[ebp], 2       ; wx2 = 2\n"
        "mov  eax, DWORD PTR _wx1$[ebp]     ; 取出 wx1\n"
        "cmp  eax, DWORD PTR _wx2$[ebp]     ; 比较 wx1 与 wx2，影响 ZF 标志位\n"
        "jne  SHORT $LN7@main               ; 若不相等(ZF=0)则跳至 else 分支\n"
        "push OFFSET $SG76216               ; \"wx1 equal wx2.\\n\"\n"
        "call _printf\n"
        "add  esp, 4\n"
        "jmp  SHORT $LN8@main               ; 跳过 else 分支\n"
        "$LN7@main:\n"
        "push OFFSET $SG76217               ; \"wx1 unequal wx2.\\n\"\n"
        "call _printf\n"
        "add  esp, 4\n"
        "$LN8@main:",
        "清单 2-1：if-else 结构反汇编指令摘录"
    )
    cur = b.add_body(
        cur,
        "if-else 汇编框架分析：编译器采用“反向条件跳转”策略。先用 cmp 比较 wx1 与 wx2，若条件不成立（jne）直接跳过 if 语句块进入 else 标号 $LN7@main；"
        "若条件成立则顺序执行 if 分支，并在其末尾附加一条无条件跳转 jmp $LN8@main 绕过 else 分支，实现二路分支汇聚。"
    )

    cur = replace_placeholder(ps[163])
    cur = b.add_figure(cur, "exp2/02-ctrl-switch-for-disasm.png", "图 2-2 Visual Studio 2026 反汇编窗口中 switch 跳表与 for 循环的汇编实现")
    cur = b.add_code(
        cur,
        "; switch (i) —— cases: 1, 2, 4/5, 8 (跨度 1..8，MSVC 生成 8 项跳转表)\n"
        "mov  edx, DWORD PTR _i$[ebp]\n"
        "mov  DWORD PTR tv65[ebp], edx\n"
        "mov  eax, DWORD PTR tv65[ebp]\n"
        "sub  eax, 1                        ; 归一化索引：idx = i - 1\n"
        "mov  DWORD PTR tv65[ebp], eax\n"
        "cmp  DWORD PTR tv65[ebp], 7        ; 无符号范围检查：0 <= idx <= 7\n"
        "ja   SHORT $LN14@main              ; 超出 [1,8] 直接跳至 default\n"
        "mov  ecx, DWORD PTR tv65[ebp]\n"
        "jmp  DWORD PTR $LN16@main[ecx*4]   ; 查 4 字节地址跳转表 O(1) 分发\n"
        "; 跳转表 $LN16@main[0..7] 对应 case 1..8：\n"
        "; [0]->$LN9(case1), [1]->$LN10(case2), [2]->$LN14(default),\n"
        "; [3]->$LN11(case4), [4]->$LN11(case5), [5,6]->$LN14(default), [7]->$LN13(case8)",
        "清单 2-2：switch 结构跳转表反汇编摘录"
    )
    cur = b.add_body(
        cur,
        "switch 汇编框架分析：由于 case 值（1、2、4、5、8）较密集，即使在 /Od 禁止优化下，MSVC 仍为其构造了包含 8 个表项的间接跳转表 $LN16@main。"
        "先将变量减去最小值 1，再用一条无符号比较 ja 同时拦截小于 1 与大于 8 的越界值（负数经无符号解释必然大于 7），"
        "随后通过 jmp DWORD PTR $LN16@main[ecx*4] 一步跳转到对应分支。其中 case 4 与 case 5 共享入口 $LN11@main，空洞值 3、6、7 均指向 default 标号 $LN14@main，"
        "每个 case 末尾的 break 对应一条 jmp $LN2@main 跳出整个 switch 结构。"
    )

    cur = replace_placeholder(ps[165])
    cur = b.add_code(
        cur,
        "; for (i = 0; i < 100; i++)\n"
        "mov  DWORD PTR _i$[ebp], 0         ; 1. 初始化表达式 i = 0\n"
        "jmp  SHORT $LN6@main               ; 首次进入直接跳过步进段，转条件判断\n"
        "$LN4@main:\n"
        "mov  eax, DWORD PTR _i$[ebp]       ; 4. 步进表达式 i++\n"
        "add  eax, 1\n"
        "mov  DWORD PTR _i$[ebp], eax\n"
        "$LN6@main:\n"
        "cmp  DWORD PTR _i$[ebp], 100       ; 2. 循环条件判断 i < 100 (0x64)\n"
        "jge  SHORT $LN5@main               ; 若 i >= 100 则跳出循环\n"
        "; ... 循环体 printf(\"i=%d\\n\", i) ...\n"
        "jmp  SHORT $LN4@main               ; 3. 回跳至步进段进入下一轮\n"
        "$LN5@main:",
        "清单 2-3：for 循环四要素反汇编摘录"
    )
    cur = b.add_body(
        cur,
        "for 汇编框架分析：标准 for 循环被翻译为“初始化 -> 无条件跳过步进 -> 条件判断（不满足则 jge 跳出）-> 循环体 -> 回跳步进”的四段式结构。"
        "这种布局把初始化与首次判断分离，保证了即使初始条件不满足也能零次执行循环体，且每次迭代只需一次条件跳转加一次无条件回跳。"
    )

    # 内容2：x86 函数调用
    cur = b.add_figure(ps[168], "exp2/03-call-x86-disasm.png", "图 2-3 Visual Studio 2026（Win32/x86）反汇编窗口中 wx = test(a, b, c) 调用过程")
    b.add_body(
        ps[169],
        "答：x86 下 MSVC 默认采用 __cdecl 调用约定。调用前 main 将实参按从右向左顺序依次压栈：先 push c（4）、再 push b（3）、最后 push a（2），"
        "进入 test 后通过 [ebp+8]、[ebp+0Ch]、[ebp+10h] 分别读取 x、y、z。返回值 wx 在 test 返回前通过 mov eax, DWORD PTR _wx$[ebp] 放入 32 位寄存器 eax，"
        "返回 main 后由 mov DWORD PTR _wx$[ebp], eax 写入局部变量 wx。",
        indent=True
    )
    b.add_body(
        ps[170],
        "答：栈平衡由被调用者帧恢复与调用者平栈共同完成：（1）test 内部通过 push ebp; mov ebp, esp; push ecx 开辟 4 字节局部空间，"
        "退出前执行 mov esp, ebp; pop ebp 精确恢复调用前的栈帧；（2）call _test 压入的 4 字节返回地址由 test 末尾的 ret 0 弹出；"
        "（3）压栈传递的 3 个 int 参数（共 12 字节）由调用者 main 在 call _test 之后立即执行 add esp, 12（0Ch）清理，从而确保调用前后 esp 完全相等。",
        indent=True
    )
    b.add_body(
        ps[171],
        "答：main 执行 call _test 时，CPU 自动将下一条指令（add esp, 12）的 32 位地址压入栈顶并将 eip 置为 _test 入口地址；"
        "test 执行完毕时，esp 正好指向该返回地址，ret 0 指令从栈顶弹出返回地址并装入 eip，使程序无缝回到 main 的 add esp, 12 处继续执行。",
        indent=True
    )

    # 内容2：x64 函数调用
    cur = b.add_figure(ps[173], "exp2/04-call-x64-disasm.png", "图 2-4 Visual Studio 2026（x64）反汇编窗口中 wx = test(a, b, c) 调用过程")
    b.add_body(
        ps[174],
        "答：Windows x64 统一采用 Microsoft x64 fastcall ABI。前 4 个整型/指针参数依次通过寄存器 rcx、rdx、r8、r9 传递："
        "调用 test(a, b, c) 前 main 执行 mov r8d, c[rsp]、mov edx, b[rsp]、mov ecx, a[rsp] 装入三个参数（未通过 push 压栈）；"
        "在 /Od 调试模式下，test 入口处先将 ecx/edx/r8d 溢写到调用者预留的 32 字节影子空间（Shadow Space：[rsp+8]、[rsp+10h]、[rsp+18h]）以便调试查看。"
        "返回值仍通过 eax（rax 低 32 位）带回，main 以 mov DWORD PTR wx$[rsp], eax 接收。",
        indent=True
    )
    b.add_body(
        ps[175],
        "答：x64 不在调用点临时 push/add 调整栈指针，而是采用“固定栈帧 + 16 字节对齐”机制：main 在函数序言中一次性执行 sub rsp, 72（48h）"
        "预留好局部变量和 32 字节影子空间，直到 main 退出才执行 add rsp, 72；test 内部执行 sub rsp, 24 开辟自身局部帧，返回前以 add rsp, 24 恢复。"
        "因此 call test 压入 8 字节返回地址、ret 0 弹出 8 字节返回地址后，调用前后的 rsp 严格保持一致。",
        indent=True
    )
    b.add_body(
        ps[176],
        "答：与 x86 原理一致但位宽扩展为 64 位：call test 将紧随其后的指令（mov DWORD PTR wx$[rsp], eax）的 64 位地址压入栈顶并跳转至 test；"
        "test 执行 add rsp, 24 回收局部栈帧后，栈顶即保存的 64 位返回地址，ret 0 将其弹出送入 rip 寄存器，控制权精确返回 caller 继续执行。",
        indent=True
    )

    # 实验二 小结
    b.add_body(
        ps[178],
        "本次实验遇到并解决了两类问题：（1）任务书源码中存在两处笔误（scanf_v 与中文引号、以及 printf(\"i=d%\\n\",i)），"
        "调试前已修正为 scanf_s(\"%d\", &i) 与 printf(\"i=%d\\n\", i)；（2）Visual Studio 默认开启基本运行时检查与“仅我的代码”调试桩，"
        "反汇编中会夹杂大量校验跳转，关闭优化（/Od）并关闭 JMC 后反汇编结构清晰直观。通过对比 x86 与 x64 反汇编，深入理解了"
        "if/switch 跳表/for 的底层编译模式，以及 __cdecl 栈传参平栈与 x64 寄存器传参 + 32 字节影子空间的本质差异。"
    )

    # ==================== 实验三：Linux 内联汇编编程 ====================
    # 内容1 冒泡排序
    cur = replace_placeholder(ps[184])
    cur = b.add_code(cur, read_src("exp3_1_bubble.c"), "代码 3-1：exp3_1_bubble.c（Linux gcc AT&T 内联汇编冒泡排序）")
    cur = b.add_body(
        cur,
        "源码分析：在 SEED Ubuntu 20.04（x86_64）下使用 gcc 扩展内联汇编实现 10 个带符号整数的升序冒泡排序。"
        "AT&T 语法与 Intel 语法核心区别在于：源操作数在前、目的操作数在后，寄存器需加 %% 前缀，立即数加 $ 前缀。"
        "外层循环用 ecx 控制未排序边界（n-1 递减至 1），内层循环用 edx 作为下标 j，通过变址寻址 (%[arr], %%rdx, 4) 与 4(%[arr], %%rdx, 4) "
        "读取相邻元素 wx[j] 与 wx[j+1]，执行 cmpl %%ebx, %%eax 后若 wx[j] <= wx[j+1]（jle）则跳过交换，否则写回内存完成交换。"
        "破坏列表（clobber list）显式声明了 eax/ebx/ecx/edx/cc/memory，避免 gcc 寄存器分配冲突或内存缓存误优化。"
    )

    cur = replace_placeholder(ps[186])
    cur = b.add_figure(cur, "exp3/01-bubble-build-run.png", "图 3-1 SEED Ubuntu 中 exp3_1_bubble 编译链接成功与冒泡排序运行结果")
    cur = b.add_figure(cur, "exp3/02-bubble-gdb.png", "图 3-2 gdb 调试 exp3_1_bubble 查看排序后数组 wx 及 AT&T 内联汇编反汇编")
    cur = b.add_body(
        cur,
        "结果分析：gcc -g -O0 -Wall 零警告编译链接生成 20K ELF 可执行文件。运行后原始数组 "
        "{42, -7, 19, 0, -23, 88, 5, 16, -1, 31} 被准确升序排列为 {-23, -7, -1, 0, 5, 16, 19, 31, 42, 88}。"
        "在 gdb 中于第 47 行断下后，p wx 验证内存结果完全正确，x/12i outer_loop 显示出与源码一一对应的 AT&T 机器指令。"
    )

    # 内容2 四则运算
    cur = replace_placeholder(ps[189])
    cur = b.add_code(cur, read_src("exp3_2_arith.c"), "代码 3-2：exp3_2_arith.c（Linux gcc AT&T 内联汇编四则运算）")
    cur = b.add_body(
        cur,
        "源码分析：函数 calc_asm 使用 AT&T 扩展内联汇编计算 wx = (wx1 + wx4) * (wx3 - wx2) / 10。"
        "先以 movl/addl 在 eax 中求得 wx1 + wx4，以 movl/subl 在 ebx 中求得 wx3 - wx2，再用 imull %%ebx, %%eax 计算带符号乘积。"
        "除法阶段最关键的是先执行 cltd 指令将 eax 的符号位扩展至 edx（组成 64 位被除数 edx:eax），再由 idivl %%ecx 完成带符号整数除以 10，"
        "从而保证被除数为正数或负数时商均向零正确取整。"
    )

    cur = replace_placeholder(ps[191])
    cur = b.add_figure(cur, "exp3/03-arith-build-run.png", "图 3-3 SEED Ubuntu 中 exp3_2_arith 编译链接成功与两组正负测试结果")
    cur = b.add_figure(cur, "exp3/04-arith-gdb.png", "图 3-4 gdb 调试 calc_asm 反汇编指令与返回寄存器 eax=0xa0 (160) 验证")
    cur = b.add_body(
        cur,
        "结果分析：测试组 1（wx1=25, wx2=12, wx3=52, wx4=15）算得 wx = 40 * 40 / 10 = 160；"
        "测试组 2（wx1=-10, wx2=25, wx3=5, wx4=30）算得 wx = 20 * (-20) / 10 = -40，两组结果均与 C 语言表达式验证完全一致。"
        "gdb 反汇编清晰呈现 add/sub/imul/cltd/idiv 指令序列，finish 后 eax = 0xa0（十进制 160）。"
    )

    # 实验三 小结
    b.add_body(
        ps[193],
        "本次实验重点克服了三个易错点：（1）AT&T 语法中 cmpl %%ebx, %%eax 计算的是 eax - ebx，与 Intel 语法操作数顺序相反，编写条件跳转 jle 时必须仔细核对；"
        "（2）在 x86_64 模式下数组变址寻址需使用 64 位索引寄存器 %%rdx（而非 32 位 %%edx），先以 xorl %%edx, %%edx 清零可自动零扩展高 32 位；"
        "（3）带符号除法 idivl 前必须执行 cltd 进行符号扩展，否则处理负数测试组时 edx 残留垃圾值会导致结果错误或 SIGFPE 异常。"
    )

    # ==================== 实验四：ARM 内联汇编编程 ====================
    # 内容1 数组累加和与平均值
    cur = replace_placeholder(ps[200])
    cur = b.add_code(cur, read_src("exp4_1_sum_avg.c"), "代码 4-1：exp4_1_sum_avg.c（ARM32 内联汇编求数组累加和与平均值）")
    cur = b.add_body(
        cur,
        "源码分析：在 SEED Ubuntu 20.04 搭建 ARM32 交叉编译与仿真调试环境（arm-linux-gnueabihf-gcc 9.3.0 + qemu-arm + gdb-multiarch），"
        "编译时指定 -mcpu=cortex-a7 -static 以启用 ARMv7 硬件带符号除法指令 sdiv。内联汇编使用 ARM 经典的后变址寻址 ldr r3, [r1], #4 "
        "在读取 wx[i] 的同时自动将基址指针 r1 加 4，配合 add r0, r0, r3 累加与 subs r2, r2, #1 / bne 1b 控制 10 次循环，"
        "最后用 sdiv 指令求整数平均值。输出操作数约束使用 earlyclobber 修饰符 \"=&r\"，防止编译器将输出寄存器与输入寄存器复用到同一物理寄存器。"
    )

    cur = replace_placeholder(ps[202])
    cur = b.add_figure(cur, "exp4/01-arm-sum-avg-run.png", "图 4-1 ARM 交叉编译链接（ELF 32-bit ARM）与 qemu-arm 运行输出")
    cur = b.add_figure(cur, "exp4/02-arm-sum-avg-gdb.png", "图 4-2 gdb-multiarch 远程调试 qemu-arm：变量 sum=150、avg=15 与 r0..r3 寄存器验证")
    cur = b.add_body(
        cur,
        "结果分析：file 命令确认产物为 ELF 32-bit LSB ARM EABI5 静态可执行文件。qemu-arm 运行输出数组 "
        "wx[10] = {18, -5, 32, -12, 45, 7, -20, 64, -9, 30} 的累加和 sum = 150、整数平均值 avg = 15（浮点平均值 15.00）。"
        "通过 qemu-arm -g 12345 与 gdb-multiarch 联调，断点处 p sum = 150、p avg = 15，寄存器 r0 = 0x96（150）、r3 = 0xf（15），与理论值完全吻合。"
    )

    # 内容2 姓名拼音字符计数
    cur = replace_placeholder(ps[205])
    cur = b.add_code(cur, read_src("exp4_2_strlen.c"), "代码 4-2：exp4_2_strlen.c（ARM32 内联汇编统计姓名拼音字符个数）")
    cur = b.add_body(
        cur,
        "源码分析：目标字符串为本人姓名拼音 \"liaochuanyuan\"。ARM 内联汇编将计数器 r0 置 0、指针 r1 指向字符串首地址，"
        "循环体内通过 ldrb r2, [r1], #1 按字节无符号加载当前字符并令 r1 自动后移 1 字节，以 cmp r2, #0 检测 C 字符串结束符 '\\0'，"
        "若相等（beq 2f）则跳出循环，否则 r0 递增 1 并跳回局部数字标号 1b，最终将 r0 写入 C 变量 len。"
    )

    cur = replace_placeholder(ps[207])
    cur = b.add_figure(cur, "exp4/03-arm-strlen-run.png", "图 4-3 exp4_2_strlen 交叉编译链接与 qemu-arm 统计姓名拼音字符数输出")
    cur = b.add_figure(cur, "exp4/04-arm-strlen-gdb.png", "图 4-4 gdb-multiarch 远程调试 exp4_2_strlen：ARM 指令反汇编与 r0=0xd (13) 验证")
    cur = b.add_body(
        cur,
        "结果分析：交叉编译链接后由 qemu-arm 运行，正确输出姓名拼音 \"liaochuanyuan\" 的字符个数为 13（l-i-a-o-c-h-u-a-n-y-u-a-n 共 13 字符）。"
        "在 gdb-multiarch 远程调试画面中，清晰可见 ldrb.w r2, [r1], #1、cmp r2, #0、beq.n、add.w r0, r0, #1 指令循环，且断点处 r0 = 0xd（13）、len = 13。"
    )

    # 实验四 小结
    b.add_body(
        ps[209],
        "本次实验在 x86_64 宿主机/虚拟机上通过 arm-linux-gnueabihf-gcc + qemu-user + gdb-multiarch 完整打通了 ARM 程序的交叉编译、用户态仿真执行与远程源码级调试链路。"
        "实践中解决了两个关键问题：（1）默认 ARMv7 编译选项未必开启硬件除法 sdiv，显式添加 -mcpu=cortex-a7 后顺利编译通过；"
        "（2）输出操作数需使用 \"=&r\" 防止与输入指针/计数寄存器重叠。通过对比 x86 与 ARM 内联汇编，深刻体会到 ARM RISC 架构下 Load/Store 分离、"
        "后变址寻址（[r1], #4 / [r1], #1）及显式 s 后缀更新条件标志位（subs）的简洁与高效。"
    )

    os.makedirs(os.path.dirname(OUT_DOCX), exist_ok=True)
    doc.save(OUT_DOCX)
    print(f"Saved report: {OUT_DOCX} ({os.path.getsize(OUT_DOCX)} B)")


if __name__ == "__main__":
    main()
