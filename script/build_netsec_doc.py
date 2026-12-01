# -*- coding: utf-8 -*-
"""
build_netsec_doc.py —— 按课程模板生成《网络攻击与防御实验》实验一报告
====================================================================

时间   : 2026-11-17
原因   : 课程要求用给定模板撰写实验报告，命名 02+序号+学号，截图需体现学号后三位路径。
结果   : 输出 task/顺便完成网络攻防的作业/02+1+20241120161.docx

做法
----
以模板为底稿，克隆模板中已有的 12 pt 宋体段落作为正文样式、克隆加粗的 "Task n:" 段落作为小标题样式，
再按锚点逐段插入正文、截图与图注，保持模板原有字体/缩进/页边距。

用法（DSH 自带 Python 3.12）：
    python script/build_netsec_doc.py
"""
from __future__ import annotations

import copy
import os

from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Cm, Pt
from docx.text.paragraph import Paragraph

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
TPL = os.path.join(_ROOT, "task", "顺便完成网络攻防的作业", "实验报告模板.docx")
OUT = os.path.join(_ROOT, "task", "顺便完成网络攻防的作业", "实验1", "02+30+20241120161.docx")
SHOT = os.path.join(_ROOT, "screenshots", "netsec1")

CN_FONT = "宋体"
EN_FONT = "Times New Roman"


# --------------------------------------------------------------------------- #
# 基于模板段落的克隆插入工具
# --------------------------------------------------------------------------- #
def _clone_after(anchor: Paragraph, text: str = "", bold=None, size=None,
                 align=None) -> Paragraph:
    """深拷贝 anchor 段落插到它后面，并用 text 替换其全部文字，保留字体/缩进。"""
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


def force_font(run, size=12, bold=None):
    """模板里正文 run 的字体名是 -apple-system（本机没有这个字体，替换后拉丁字母会变成希腊字母），
    因此插入内容时必须显式指定 宋体 / Times New Roman。"""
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


class Inserter:
    """在某个锚点后连续插入内容，自动维护插入位置。"""

    def __init__(self, anchor: Paragraph, body_tpl: Paragraph, head_tpl: Paragraph):
        self.cursor = anchor
        self.body_tpl = body_tpl
        self.head_tpl = head_tpl

    def para(self, text, bold=False, size=12, indent=True,
             align=WD_ALIGN_PARAGRAPH.LEFT):
        p = _clone_after(self.cursor, text, bold=bold, size=size, align=align)
        # 用源段落的第一个 run 重新设置格式（克隆时已带格式，这里只调首行缩进）
        p.paragraph_format.first_line_indent = Pt(size * 2) if indent else Pt(0)
        p.paragraph_format.space_before = Pt(2)
        p.paragraph_format.space_after = Pt(2)
        self.cursor = p
        return p

    def cmd(self, text):
        """命令行/代码行：宋体 10.5pt，无首行缩进。"""
        p = self.para(text, bold=False, size=10.5, indent=False)
        p.paragraph_format.left_indent = Cm(0.6)
        return p

    def code(self, lines):
        """等宽字体的代码清单（保持缩进）。"""
        for line in lines:
            p = self.para(line if line.strip() else " ", bold=False, size=9, indent=False)
            p.paragraph_format.left_indent = Cm(0.6)
            p.paragraph_format.space_before = Pt(0)
            p.paragraph_format.space_after = Pt(0)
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

    def sub(self, text):
        return self.para(text, bold=False, size=12, indent=True)

    def image(self, filename, caption, width_cm=14.0):
        p = _clone_after(self.cursor, "", align=WD_ALIGN_PARAGRAPH.CENTER)
        p.paragraph_format.first_line_indent = Pt(0)
        p.paragraph_format.space_before = Pt(4)
        p.paragraph_format.space_after = Pt(2)
        run = p.runs[0] if p.runs else p.add_run()
        run.text = ""
        run.add_picture(os.path.join(SHOT, filename), width=Cm(width_cm))
        self.cursor = p
        c = _clone_after(self.cursor, caption, align=WD_ALIGN_PARAGRAPH.CENTER, size=10.5)
        c.paragraph_format.first_line_indent = Pt(0)
        c.paragraph_format.space_after = Pt(6)
        self.cursor = c


# --------------------------------------------------------------------------- #
# 封面 / 登记表
# --------------------------------------------------------------------------- #
def fill_cover(doc):
    """封面第三行：班级 / 学号 / 姓名。模板该段由 6 个 run 组成，逐一填值。"""
    p8 = doc.paragraphs[8]
    r = p8.runs
    if len(r) >= 6:
        r[0].text = "班级： "
        r[1].text = "02        "
        r[2].text = ""
        r[3].text = "学号： "
        r[4].text = " 20241120161       "
        r[5].text = "姓名：廖川缘"


def fix_experiment_name(doc):
    tb = doc.tables[1]
    for row in tb.rows:
        for cell in row.cells:
            if cell.text.strip() in ("实验 / 名称", "实验名称"):
                nxt = row.cells[-1] if row.cells[-1] is not cell else None
        # 直接按内容匹配名称单元格
    for row in tb.rows:
        cells = row.cells
        for i, cell in enumerate(cells):
            if "Environment" in cell.text or "环境变量" in cell.text:
                p = cell.paragraphs[0]
                for r in p.runs[1:]:
                    r._element.getparent().remove(r._element)
                run = p.runs[0] if p.runs else p.add_run()
                run.text = "实验1  Environment Variable and Set-UID Program Lab"
                force_font(run, size=12, bold=False)
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER


def fill_number_box(doc):
    """封面右上角的「序号：」是文本框，填上 1。"""
    for txbx in doc.element.body.iter(qn("w:txbxContent")):
        texts = txbx.findall(".//" + qn("w:t"))
        if not texts:
            continue
        joined = "".join(t.text or "" for t in texts)
        if "序号" in joined:
            texts[0].text = "序号：30"
            for t in texts[1:]:
                t.text = ""
            return


def fill_register_table(doc):
    tb = doc.tables[1]
    pairs = {"姓名": "廖川缘", "学号": "20241120161", "专业": None, "序号": "30"}
    for row in tb.rows:
        cells = row.cells
        for i, cell in enumerate(cells):
            key = cell.text.strip()
            if key in pairs and pairs[key] and i + 1 < len(cells):
                nxt = cells[i + 1]
                p = nxt.paragraphs[0]
                if p.runs:
                    p.runs[0].text = pairs[key]
                    for r in p.runs[1:]:
                        r.text = ""
                else:
                    p.add_run(pairs[key]).font.size = Pt(12)


# --------------------------------------------------------------------------- #
# 正文内容
# --------------------------------------------------------------------------- #
THEORY = [
    "环境变量是操作系统为进程维护的一组「名字=值」形式的字符串，随进程创建而复制、"
    "随 execve 显式传递。它影响程序与系统的行为（如 PATH 决定命令查找顺序、"
    "LD_PRELOAD 决定动态链接器预加载哪些共享库），但它由用户进程控制，"
    "因此当特权程序（Set-UID 程序）使用环境变量时，就可能被普通用户间接操纵。",
    "fork() 通过复制父进程的地址空间创建子进程，环境变量作为进程映像的一部分被完整继承；"
    "execve() 则不创建新进程，而是用新程序覆盖当前进程的代码与数据，其第三个参数才决定"
    "新程序的环境变量数组——也就是说 execve 不会自动继承调用者的环境，必须显式传入 environ。",
    "system() 的实现是 fork + execl(\"/bin/sh\", \"sh\", \"-c\", cmd)，因此它会经过 shell，"
    "调用者的环境变量会随 /bin/sh 传递下去；这正是 PATH 劫持、命令注入等问题的根源。"
    "相比之下 execve() 直接加载目标程序，不经过 shell，因此不受 PATH 与命令分隔符影响。",
    "Set-UID 是 Unix 的权限提升机制：若可执行文件带有 S 位（chmod 4755）且属主为 root，"
    "任何用户执行它时，进程的有效用户 ID（euid）都会变成文件属主（root）。"
    "为降低风险，动态链接器在加载「安全模式」程序（真实 uid 与有效 uid 不一致的程序）时，"
    "会清除 LD_PRELOAD、LD_LIBRARY_PATH 等危险变量。",
    "能力泄漏（capability leaking）是指：特权程序在降权（如 setuid(getuid())）之后，"
    "原先以 root 身份打开的文件描述符仍然留在进程中；虽然进程本身已无特权，"
    "但它仍可通过这个已打开的描述符读写本无权访问的文件。",
]

ENV_INTRO = [
    "实验在 SEED Ubuntu 20.04 虚拟机中完成，通过 SSH 远程操作，"
    "所有操作均在以学号后三位命名的目录 /home/seed/161/exp1 中进行，"
    "截图中的路径与日期（终端提示符包含 161 与当前日期）即为身份标识。",
    "系统：SEED Ubuntu 20.04，Linux 5.4.0-54-generic x86_64；"
    "工具：gcc 9.3.0、sudo（NOPASSWD）、/bin/zsh、/bin/dash、bash 5.0。"
    "攻击中使用的关键数据统一带学号后缀：环境变量 SEED161、目标文件 /etc/seed161_important、"
    "后门 /tmp/sh161、测试用户 student161。",
]

TASKS = [
    dict(
        title="Task 1：操作环境变量",
        cmd=[
            "cd ~/161/exp1",
            "printenv | grep -v '^LS_COLORS=' | head -8",
            "printenv | wc -l",
            "export SEED161=\"hello-from-161\"",
            "printenv SEED161",
            "env | grep SEED161",
            "unset SEED161",
            "printenv SEED161 || echo \"SEED161 has been unset\"",
        ],
        text=[
            "printenv 与 env 都可以列出当前进程的环境变量，本实验中环境变量共 28 条；"
            "printenv PWD / printenv HOME 可以只查看指定的变量（截图 2）。",
            "export 是 bash 的内建命令，用于把变量导出为环境变量；设置后 printenv 与 env 都能看到，"
            "unset 之后变量即刻消失，printenv 返回非 0（截图 3）。这两个命令都不是独立程序，"
            "在 bash 之外无法使用。",
        ],
        figs=[("02-task1-printenv.png", "图 1  printenv / env 查看环境变量（路径含 161、日期可见）"),
              ("03-task1-export-unset.png", "图 2  export 设置与 unset 删除环境变量 SEED161")],
    ),
    dict(
        title="Task 2：环境变量在父子进程间的传递（fork）",
        cmd=[
            "grep -n 'printenv();' myprintenv.c myprintenv_p.c",
            "gcc myprintenv.c -o myprintenv",
            "gcc myprintenv_p.c -o myprintenv_p",
            "./myprintenv > child_env.txt",
            "./myprintenv_p > parent_env.txt",
            "diff child_env.txt parent_env.txt",
            "diff <(grep -v '^_=' child_env.txt) <(grep -v '^_=' parent_env.txt)",
        ],
        text=[
            "把官方的 myprintenv.c 改为「父进程打印」版本（myprintenv_p.c），改动只有两行："
            "子进程分支的 printenv() 注释掉，父进程分支的 printenv() 放开（截图 1）。",
            "两个程序分别把环境变量输出重定向到文件，各 28 行。直接 diff 时仅有一行不同："
            "`_=./myprintenv` 与 `_=./myprintenv_p`——这是 bash 在启动命令时写入的变量，"
            "记录「上一条被执行的命令」，属于 shell 行为而非继承差异。过滤掉该行后两个文件完全相同。",
            "结论：fork 出来的子进程会完整继承父进程的环境变量，两者是复制关系而不是共享关系"
            "（子进程修改环境变量不会影响父进程）。",
        ],
        figs=[("04-task2-diff.png", "图 3  两个版本的差异仅两条 printenv() 的注释切换"),
              ("05-task2-fork.png", "图 4  子进程与父进程的输出仅 `_` 不同，过滤后完全一致")],
    ),
    dict(
        title="Task 3：环境变量与 execve()",
        cmd=[
            "gcc myenv.c -o myenv_null",
            "gcc myenv_e.c -o myenv_env",
            "./myenv_null | wc -l",
            "./myenv_env | head -6",
        ],
        text=[
            "myenv.c 用 execve(\"/usr/bin/env\", argv, NULL) 启动程序，第三个参数为 NULL。"
            "运行后 /usr/bin/env 的输出行数为 0——新程序拿不到任何环境变量（截图 1）。",
            "把第三个参数改为 environ（当前进程的环境变量数组）后，/usr/bin/env 输出了 28 条环境变量，"
            "包含 SHELL、PWD、LOGNAME、XAUTHORITY 等。",
            "结论：execve() 不自动继承调用者的环境变量，环境变量必须由调用者通过第三个参数显式传递；"
            "传 NULL 就是「干净环境」。这一点与 fork 的自动复制形成对比。",
        ],
        figs=[("06-task3-execve.png", "图 5  execve 传 NULL 时无环境变量，传 environ 时完整继承")],
    ),
    dict(
        title="Task 4：环境变量与 system()",
        cmd=[
            "gcc system_env.c -o system_env",
            "./system_env | wc -l",
            "./system_env | head -6",
        ],
        text=[
            "system(\"/usr/bin/env\") 输出 28 行环境变量。原因在于 system() 内部执行的是 "
            "\"/bin/sh -c cmd\"，而 execl() 会把调用者的环境变量数组传给 /bin/sh，"
            "再由 shell 传给被执行的命令。",
            "结论：system() 会「自动」把环境变量带到新程序，因为它绕道 shell；"
            "这也是 system() 比 execve() 更危险的一层原因——shell 的行为（PATH、IFS、别名等）"
            "可以被环境变量影响。",
        ],
        figs=[("07-task4-system.png", "图 6  system() 通过 shell 继承了全部 28 条环境变量")],
    ),
    dict(
        title="Task 5：环境变量与 Set-UID 程序",
        cmd=[
            "gcc foo.c -o foo",
            "sudo chown root foo",
            "sudo chmod 4755 foo",
            "/bin/ls -l foo",
            "export PATH=/home/seed/161/exp1:$PATH",
            "export LD_LIBRARY_PATH=/home/seed/161/exp1",
            "export SEED161=custom-value-161",
            "./foo | grep -E '^(PATH|SEED161)='",
            "./foo | grep -c LD_LIBRARY_PATH",
        ],
        text=[
            "foo.c 打印当前进程的全部环境变量，把它做成 root 属主的 Set-UID 程序后，"
            "权限位为 -rwsr-xr-x（截图 1）。",
            "以普通用户 seed 身份在 shell 中导出三个变量后运行 ./foo：PATH 与自定义变量 SEED161 "
            "都被继承，而 LD_LIBRARY_PATH 的出现次数为 0，说明它被清除了（截图 2）。",
            "结论：Set-UID 程序会继承用户环境变量（因此用户能通过环境变量影响特权程序的行为），"
            "但动态链接器相关的危险变量（LD_PRELOAD、LD_LIBRARY_PATH 等）在安全模式下会被剥离，"
            "这是系统对 Set-UID 程序的第一层保护。",
        ],
        figs=[("08-task5-foo-suid.png", "图 7  foo 被设置为 root 属主的 Set-UID 程序"),
              ("09-task5-inherit.png", "图 8  PATH 与 SEED161 被继承，LD_LIBRARY_PATH 未被继承")],
    ),
    dict(
        title="Task 6：PATH 环境变量与 Set-UID 程序（PATH 劫持）",
        cmd=[
            "cat ls",
            "sudo ln -sf /bin/zsh /bin/sh",
            "gcc lsprog.c -o lsprog",
            "sudo chown root lsprog",
            "sudo chmod 4755 lsprog",
            "export PATH=/home/seed/161/exp1:$PATH",
            "./lsprog",
            "cat pwned_161.txt",
            "/bin/ls -l pwned_161.txt",
        ],
        text=[
            "受害程序 lsprog.c 用 system(\"ls\") 执行了一个相对路径的命令，被做成 root 属主的 "
            "Set-UID 程序；攻击者在自己的目录里放置了一个同名的恶意 ls 脚本（截图 1）。",
            "Ubuntu 20.04 的 /bin/sh 指向 dash，而 dash 检测到自己被 Set-UID 进程执行时会主动降权，"
            "从而破坏攻击效果。因此按手册要求把 /bin/sh 链接到不具备该防护的 zsh。",
            "把攻击者目录放到 PATH 最前面再运行 ./lsprog：system() 启动的 shell 按 PATH 查找 ls，"
            "命中了恶意脚本。实测恶意脚本的 id 输出为 uid=1000(seed) euid=0(root)，"
            "并以 root 身份写出了 pwned_161.txt（属主 root），还生成了 /tmp/sh161 后门"
            "（截图 3）。",
            "结论：Set-UID 程序里用 system() 执行相对路径命令是严重漏洞——PATH 由用户控制，"
            "攻击者可以把自己的程序排在前面，从而以 root 权限执行任意代码。"
            "修复方式：使用绝对路径（如 /bin/ls），并避免在特权程序中调用 system()。",
        ],
        figs=[("10-task6-script.png", "图 9  恶意 ls 脚本内容与 /bin/sh 指向 zsh"),
              ("11-task6-setup.png", "图 10  编译并把 lsprog 设为 root 属主的 Set-UID 程序"),
              ("12-task6-attack.png", "图 11  PATH 劫持成功：恶意 ls 以 euid=0 运行并写出 root 属主文件")],
    ),
    dict(
        title="Task 7：LD_PRELOAD 环境变量与 Set-UID 程序",
        cmd=[
            "gcc -fPIC -g -c mylib.c",
            "gcc -shared -o libmylib.so.1.0.1 mylib.o -lc",
            "gcc myprog.c -o myprog",
            "export LD_PRELOAD=$PWD/libmylib.so.1.0.1",
            "./myprog                       # 场景1：普通程序 + 普通用户",
            "sudo chown root myprog && sudo chmod 4755 myprog",
            "time -p ./myprog               # 场景2：Set-UID root + seed",
            "sudo -s                        # 场景3：在 root 账号里 export LD_PRELOAD",
            "sudo chown student161 myprog && sudo chmod 4755 myprog",
            "./myprog                       # 场景4：Set-UID(student161) + seed",
            "sudo -u student161 ... ./myprog   # 场景5：以属主 student161 运行",
        ],
        text=[
            "mylib.c 覆盖了 libc 的 sleep()：一旦被预加载，sleep(1) 会变成打印 "
            "\"I am not sleeping!\"。据此可以判断 LD_PRELOAD 是否生效。",
            "场景 1（普通程序、普通用户）：打印 I am not sleeping!，覆盖成功（截图 1）。",
            "场景 2（Set-UID root、普通用户 seed）：没有任何输出，time -p 显示 real 1.00 秒，"
            "说明 sleep(1) 真正执行了——LD_PRELOAD 被动态链接器清除。",
            "场景 3（在 root 账号中设置 LD_PRELOAD 后运行同一个 Set-UID root 程序）："
            "打印 I am not sleeping!，覆盖成功。因为此时进程的真实 uid 与有效 uid 都是 0，"
            "不进入安全模式，链接器不会清除 LD_PRELOAD。",
            "场景 4（Set-UID 属主 student161、以 seed 运行）：无输出，仍被清除；"
            "场景 5（以属主 student161 身份运行）：打印 I am not sleeping!，覆盖成功，"
            "因为此时真实 uid 与有效 uid 相同，不触发安全模式（截图 3）。",
            "结论：动态链接器是否清除 LD_PRELOAD 取决于「是否进入安全模式」，"
            "即程序是否带 setuid 位且实际 uid 与有效 uid 是否不同，而不取决于属主是不是 root。"
            "这也是为什么 root 自己运行 Set-UID 程序仍会被 LD_PRELOAD 劫持。",
        ],
        figs=[("13-task7-normal.png", "图 12  场景 1：普通程序被 LD_PRELOAD 劫持"),
              ("14-task7-suid-root.png", "图 13  场景 2 未被劫持（耗时 1 秒）；场景 3 以 root 运行被劫持"),
              ("15-task7-suid-user.png", "图 14  场景 4 未被劫持；场景 5 以属主身份运行被劫持")],
    ),
    dict(
        title="Task 8：system() 与 execve() 调用外部程序的对比",
        cmd=[
            "gcc catall.c -o catall",
            "sudo chown root catall && sudo chmod 4755 catall",
            "./catall \"/etc/seed161_important; rm /etc/seed161_important\"",
            "gcc catall_exec.c -o catall_exec",
            "sudo chown root catall_exec && sudo chmod 4755 catall_exec",
            "./catall_exec \"/etc/seed161_important; rm /etc/seed161_important\"",
        ],
        text=[
            "catall 模拟审计员 Bob 使用的特权程序：它把用户输入的文件名拼进命令串，"
            "再用 system() 调用 /bin/cat，程序本身没有任何写文件的操作，"
            "设计者认为它不会破坏系统完整性。",
            "攻击者在文件名里加入 `; rm /etc/seed161_important`：system() 会把整个字符串交给 "
            "/bin/sh -c 解析，分号被 shell 当作命令分隔符，于是第二段命令以 root 权限执行，"
            "root 属主、权限 0644 的 /etc/seed161_important 被成功删除（截图 1）。",
            "把 system() 换成 execve(v[0], v, NULL) 后做同样的输入：execve 直接把整个字符串作为"
            "cat 的第一个参数，不经过 shell，cat 报错 \"No such file or directory\"，"
            "文件仍然存在（截图 2）。",
            "结论：system() 引入 shell 是命令注入的根因；特权程序中调用外部命令应使用 execve 等"
            "不经过 shell 的方式，并且避免用字符串拼接构造命令。",
        ],
        figs=[("16-task8-system.png", "图 15  system() 版本：分号注入成功，root 属主文件被删除"),
              ("17-task8-execve.png", "图 16  execve() 版本：同样的输入未生效，文件仍在")],
    ),
    dict(
        title="Task 9：能力泄漏（Capability Leaking）",
        cmd=[
            "sudo touch /etc/zzz && sudo chmod 644 /etc/zzz",
            "gcc cap_leak.c -o cap_leak",
            "sudo chown root cap_leak && sudo chmod 4755 cap_leak",
            "./cap_leak",
            "echo \"hacked by 161\" >&3",
            "cat /etc/zzz",
        ],
        text=[
            "cap_leak.c 以 root 身份打开 /etc/zzz（root 属主、0644）并获得文件描述符 3，"
            "随后调用 setuid(getuid()) 永久降权，再 execve(\"/bin/sh\") 把控制权交给普通用户。",
            "按常理降权后进程已无权写 /etc/zzz，但描述符 3 仍指向该文件且以读写方式打开；"
            "在得到的 shell 中执行 echo \"hacked by 161\" >&3，内容被追加进 /etc/zzz。"
            "退出后 cat /etc/zzz 可以看到写入的内容（截图 1）。",
            "结论：降权时必须同时关闭不再需要的高权限文件描述符（或设置 close-on-exec），"
            "否则特权的「能力」会通过文件描述符泄漏给非特权用户。这是特权程序中最常见的漏洞之一。",
        ],
        figs=[("18-task9-capleak.png", "图 17  普通用户通过泄漏的 fd 3 写入 root 属主文件 /etc/zzz")],
    ),
]

# 按 SEED 手册要求，把「关键代码段」挂到对应任务上（见 netsec_code.py）
from netsec_code import attach as _attach_code  # noqa: E402
_attach_code("exp1", TASKS)


GAINS = [
    "通过本实验，完整走通了环境变量从「用户 shell → fork 子进程 → execve 新程序 → system 启动的 shell」"
    "的传递路径，并用对比实验确认了三者的差别：fork 自动复制、execve 必须显式传 environ、"
    "system 因经过 shell 而自动继承。",
    "理解了 Set-UID 机制的权限模型与动态链接器的「安全模式」：程序是否被 LD_PRELOAD 劫持，"
    "取决于真实 uid 与有效 uid 是否一致，而不是属主是否为 root；同时验证了 LD_LIBRARY_PATH "
    "在 Set-UID 程序中会被清除。",
    "掌握了两类真实攻击手法并亲手复现：一是 PATH 劫持（system + 相对路径 + 用户可控 PATH → root 代码执行），"
    "二是命令注入（system 拼接字符串 + 分号 → 以 root 删除任意文件）；也理解了改为 execve 后攻击失效的原因。",
    "理解了能力泄漏这种容易被忽视的漏洞：降权并不等于收回全部权限，已打开的文件描述符仍带着特权。",
    "实验过程中还注意到一个环境细节：SEED 虚拟机默认的 PATH 末尾包含 \".\"，"
    "这意味着当前目录下的同名程序可能被优先执行，本身就是不安全配置；实验中通过显式使用 "
    "/bin/ls 避免干扰，也印证了 Task 6 的攻击原理。",
]

PROBLEMS = [
    "直接用 diff 比较父子进程的环境变量输出时，会看到一行差异（`_` 变量记录上一条命令），"
    "一开始容易误判为「继承了不同内容」；过滤该行后两文件才完全一致。说明分析环境变量差异时"
    "要排除 shell 自身维护的变量。",
    "Task 6 中若使用 Ubuntu 默认的 /bin/sh（dash），dash 会主动降权，攻击不会成功；"
    "需要按手册把 /bin/sh 改为 zsh 才能观察到效果，实验结束后再恢复为 dash。",
    "Task 7 的场景 5 与预期不同：以属主身份运行 Set-UID 程序时，LD_PRELOAD 仍然生效。"
    "原因是此时真实 uid 与有效 uid 相同，不进入安全模式——这与「Set-UID 程序一定忽略 LD_PRELOAD」"
    "的直觉相反，需要结合安全模式的判定条件理解。",
    "Task 9 中若在 zsh 里用 `> /proc/self/fd/3` 的方式写入会被拒绝（zsh 会检查目标文件权限），"
    "改为直接用 `>&3` 向已打开的描述符写入才成功；这也说明「通过 /proc 重新打开」与"
    "「直接使用描述符」在权限检查上并不等价。",
]


def build_body(doc):
    paras = doc.paragraphs
    a_theory = paras[36]      # 实验相关理论知识介绍
    a_env = paras[38]         # 实验环境介绍：
    a_task1 = paras[40]       # Task 1: （复用为第一个小标题）
    a_gain = paras[49]        # 实验收获：
    a_prob = paras[51]        # 存在的问题：

    body_tpl = paras[36]
    head_tpl = paras[40]

    # 删掉模板里 Task 2 ~ Task 6 与「……」这几个空占位段
    for idx in range(46, 40, -1):
        el = paras[idx]._p
        el.getparent().remove(el)

    # 1 实验预习：理论知识
    ins = Inserter(a_theory, body_tpl, head_tpl)
    for t in THEORY:
        ins.para(t)

    # 2 实验任务：环境介绍
    ins = Inserter(a_env, body_tpl, head_tpl)
    for t in ENV_INTRO:
        ins.para(t)
    ins.para("实验身份目录结构：/home/seed/161/{exp1,exp2,exp3,exp4,exp5}，"
             "本次实验的全部文件位于 exp1 中。")

    # Task 1 ~ Task 9
    first = True
    for task in TASKS:
        if first:
            a_task1.runs[0].text = task["title"]
            force_font(a_task1.runs[0], size=12, bold=True)
            for r in a_task1.runs[1:]:
                r.text = ""
            a_task1.alignment = WD_ALIGN_PARAGRAPH.LEFT
            ins = Inserter(a_task1, body_tpl, head_tpl)
            first = False
        else:
            ins = Inserter(prev, body_tpl, head_tpl)
            ins.head(task["title"])
        ins.para("实验操作：", bold=True)
        for c in task["cmd"]:
            ins.cmd(c)
        for t in task["text"]:
            ins.para(t)
        if task.get("code"):
            ins.para("关键代码：", bold=True)
            ins.code(task["code"])
            if task.get("code_note"):
                ins.para(task["code_note"])
        for fn, cap in task["figs"]:
            ins.image(fn, cap)
        prev = ins.cursor

    # 3 实验总结
    ins = Inserter(a_gain, body_tpl, head_tpl)
    for t in GAINS:
        ins.para(t)
    ins = Inserter(a_prob, body_tpl, head_tpl)
    for t in PROBLEMS:
        ins.para(t)


def trim_other_experiments(doc):
    """本文件只提交实验一：删掉模板中实验二~实验五的整块空内容。"""
    start = None
    for p in doc.paragraphs:
        if p.text.strip().startswith("实验二"):
            start = p._p
            break
    if start is None:
        return
    body = start.getparent()
    el = start
    while el is not None and not el.tag.endswith("sectPr"):
        nxt = el.getnext()
        body.remove(el)
        el = nxt


def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    doc = Document(TPL)
    fill_cover(doc)
    fill_register_table(doc)
    fix_experiment_name(doc)
    fill_number_box(doc)
    build_body(doc)
    trim_other_experiments(doc)
    doc.save(OUT)
    print("saved:", OUT, os.path.getsize(OUT), "bytes")


if __name__ == "__main__":
    main()
