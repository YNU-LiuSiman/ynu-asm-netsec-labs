# -*- coding: utf-8 -*-
"""
Excalidraw 手绘白板风格概念图渲染引擎（2x 超采样抗锯齿 + 双遍手绘抖动线 + 45° hachure 斜线填充 + 手绘弯箭头）。
为《汇编语言》期中汇报（SEED 2.0 Shellcode 开发实验）生成 5 张高清晰中文思维可视化图。
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
OUT_DIR = os.path.join(ROOT, "screenshots", "ppt_excalidraw")
os.makedirs(OUT_DIR, exist_ok=True)

# 字体路径（Windows 自带微软雅黑粗体/常规 + Consolas）
FONT_ZH_REG = r"C:\Windows\Fonts\msyh.ttc"
FONT_ZH_BOLD = r"C:\Windows\Fonts\msyhbd.ttc"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"
FONT_MONO_B = r"C:\Windows\Fonts\consolab.ttf"

# Excalidraw 经典配色 (填充斜线色, 边框深色, 极淡底色)
PALETTE = {
    "blue": ((165, 216, 255), (25, 113, 194), (235, 246, 255)),
    "green": ((178, 242, 187), (43, 138, 62), (238, 251, 240)),
    "yellow": ((255, 236, 153), (217, 119, 6), (255, 250, 230)),
    "red": ((255, 201, 201), (201, 42, 42), (255, 241, 241)),
    "purple": ((229, 204, 255), (107, 33, 168), (248, 240, 255)),
    "gray": ((226, 232, 240), (71, 85, 105), (248, 250, 252)),
}


class ExcalidrawCanvas:
    def __init__(self, w, h, seed=42, scale=2):
        self.w = w
        self.h = h
        self.s = scale
        self.rng = random.Random(seed)
        self.img = Image.new("RGB", (w * scale, h * scale), (253, 253, 251))
        self.draw = ImageDraw.Draw(self.img)
        self._draw_dot_grid()

    def _draw_dot_grid(self):
        step = 28 * self.s
        r = max(1, self.s // 2)
        for x in range(step, self.w * self.s, step):
            for y in range(step, self.h * self.s, step):
                self.draw.ellipse((x - r, y - r, x + r, y + r), fill=(224, 230, 238))

    def font(self, size, bold=False, mono=False):
        path = (FONT_MONO_B if bold else FONT_MONO) if mono else (FONT_ZH_BOLD if bold else FONT_ZH_REG)
        if not os.path.exists(path):
            path = FONT_ZH_REG
        return ImageFont.truetype(path, int(size * self.s))

    def _wobble_pts(self, x1, y1, x2, y2, roughness=1.8, n_seg=None):
        s = self.s
        x1, y1, x2, y2 = x1 * s, y1 * s, x2 * s, y2 * s
        dist = math.hypot(x2 - x1, y2 - y1)
        if n_seg is None:
            n_seg = max(4, int(dist / (22 * s)))
        pts = []
        for i in range(n_seg + 1):
            t = i / n_seg
            px = x1 + (x2 - x1) * t
            py = y1 + (y2 - y1) * t
            if 0 < i < n_seg:
                jit = roughness * s
                px += self.rng.uniform(-jit, jit)
                py += self.rng.uniform(-jit, jit)
            pts.append((px, py))
        return pts

    def hand_line(self, x1, y1, x2, y2, color=(30, 41, 59), width=2.4, roughness=1.5, double=True):
        w_px = max(2, int(width * self.s))
        for p in range(2 if double else 1):
            pts = self._wobble_pts(x1, y1, x2, y2, roughness=roughness * (1.0 if p == 0 else 1.25))
            self.draw.line(pts, fill=color, width=w_px, joint="curve")

    def hand_arrow(self, x1, y1, x2, y2, color=(30, 41, 59), width=2.6, curve=0, head_len=14):
        s = self.s
        w_px = max(2, int(width * s))
        if curve == 0:
            self.hand_line(x1, y1, x2, y2, color=color, width=width, roughness=1.3, double=True)
            ang = math.atan2(y2 - y1, x2 - x1)
        else:
            # 二次贝塞尔曲线模拟手绘弯曲箭头
            mx = (x1 + x2) / 2
            my = (y1 + y2) / 2
            dx, dy = x2 - x1, y2 - y1
            length = max(1e-6, math.hypot(dx, dy))
            cx = mx - (dy / length) * curve
            cy = my + (dx / length) * curve
            for _ in range(2):
                pts = []
                steps = 24
                for i in range(steps + 1):
                    t = i / steps
                    bx = (1 - t) ** 2 * x1 + 2 * (1 - t) * t * cx + t ** 2 * x2
                    by = (1 - t) ** 2 * y1 + 2 * (1 - t) * t * cy + t ** 2 * y2
                    if 0 < i < steps:
                        bx += self.rng.uniform(-1.2, 1.2)
                        by += self.rng.uniform(-1.2, 1.2)
                    pts.append((bx * s, by * s))
                self.draw.line(pts, fill=color, width=w_px, joint="curve")
            ang = math.atan2(y2 - cy, x2 - cx)

        # 手绘箭头尖端两翼
        a1 = ang + math.radians(152)
        a2 = ang - math.radians(152)
        hx1, hy1 = x2 + head_len * math.cos(a1), y2 + head_len * math.sin(a1)
        hx2, hy2 = x2 + head_len * math.cos(a2), y2 + head_len * math.sin(a2)
        self.hand_line(x2, y2, hx1, hy1, color=color, width=width, roughness=0.7, double=True)
        self.hand_line(x2, y2, hx2, hy2, color=color, width=width, roughness=0.7, double=True)

    def hand_box(self, x, y, w, h, theme="blue", fill_style="hachure", border_w=2.4, gap=11):
        """
        手绘矩形：带淡淡底色 + 45°斜线填充（或纯净浅底）+ 双遍手绘边界。
        """
        hatch_c, edge_c, soft_bg = PALETTE[theme]
        s = self.s
        # 1. 极淡底色打底，确保文字阅读舒适
        self.draw.rectangle((x * s, y * s, (x + w) * s, (y + h) * s), fill=soft_bg)

        # 2. 45°斜线填充 (Excalidraw hachure)
        if fill_style == "hachure":
            # 裁剪出矩形内的45度斜线
            step = gap
            hw = max(1, int(1.6 * s))
            for d in range(-h, w + h, step):
                px1 = x + d
                py1 = y
                px2 = x + d - h
                py2 = y + h
                # 与矩形 [x, x+w] x [y, y+h] 求交段 (参数方程 t in [0,1])
                pts = []
                # d - h*t in [0, w] -> t in [(d-w)/h, d/h]
                t0 = max(0.0, (d - w) / max(1, h))
                t1 = min(1.0, d / max(1, h))
                if t1 > t0:
                    sx1 = x + d - h * t0
                    sy1 = y + h * t0
                    sx2 = x + d - h * t1
                    sy2 = y + h * t1
                    jit = 0.8 * s
                    self.draw.line(
                        [
                            (sx1 * s + self.rng.uniform(-jit, jit), sy1 * s + self.rng.uniform(-jit, jit)),
                            (sx2 * s + self.rng.uniform(-jit, jit), sy2 * s + self.rng.uniform(-jit, jit)),
                        ],
                        fill=hatch_c,
                        width=hw,
                    )

        # 3. 四条双遍手绘边框
        self.hand_line(x, y, x + w, y, color=edge_c, width=border_w, roughness=1.4, double=True)
        self.hand_line(x + w, y, x + w, y + h, color=edge_c, width=border_w, roughness=1.4, double=True)
        self.hand_line(x + w, y + h, x, y + h, color=edge_c, width=border_w, roughness=1.4, double=True)
        self.hand_line(x, y + h, x, y, color=edge_c, width=border_w, roughness=1.4, double=True)

    def _split_runs(self, text, size, bold, mono):
        if not mono or all(ord(ch) < 128 for ch in text):
            return [(text, self.font(size, bold=bold, mono=mono))]
        # 中英混排自动分片：ASCII 用 Consolas，中文/全角符号用微软雅黑
        runs = []
        f_en = self.font(size, bold=bold, mono=True)
        f_zh = self.font(size, bold=bold, mono=False)
        cur = []
        cur_ascii = ord(text[0]) < 128 if text else True
        for ch in text:
            is_a = ord(ch) < 128
            if is_a != cur_ascii and cur:
                runs.append(("".join(cur), f_en if cur_ascii else f_zh))
                cur = []
                cur_ascii = is_a
            cur.append(ch)
        if cur:
            runs.append(("".join(cur), f_en if cur_ascii else f_zh))
        return runs

    def _measure_runs(self, runs):
        total_w = 0
        max_h = 0
        for txt, f in runs:
            bb = self.draw.textbbox((0, 0), txt, font=f)
            total_w += bb[2] - bb[0]
            max_h = max(max_h, bb[3] - bb[1])
        return total_w, max_h

    def label_pill(self, cx, cy, text, size=16, bold=True, mono=False, color=(20, 30, 48), bg=(253, 253, 251), pad_x=8, pad_y=4):
        """在斜线填充框内放文字时，用极简柔白背板保证文字 100% 锐利不被斜线干扰，且自动支持中英混排零方框。"""
        runs = self._split_runs(text, size, bold, mono)
        tw, th = self._measure_runs(runs)
        s = self.s
        if bg is not None:
            rx0 = cx * s - tw / 2 - pad_x * s
            ry0 = cy * s - th / 2 - pad_y * s
            rx1 = cx * s + tw / 2 + pad_x * s
            ry1 = cy * s + th / 2 + pad_y * s
            self.draw.rounded_rectangle((rx0, ry0, rx1, ry1), radius=6 * s, fill=bg)
        cur_x = cx * s - tw / 2
        base_y = cy * s - th / 2
        for txt, f in runs:
            bb = self.draw.textbbox((0, 0), txt, font=f)
            # 按同高度居中略微微调中文/等宽垂直位置
            dy = (th - (bb[3] - bb[1])) / 2 - bb[1]
            self.draw.text((cur_x - bb[0], base_y + dy), txt, font=f, fill=color)
            cur_x += bb[2] - bb[0]

    def text_center(self, cx, cy, text, size=16, bold=False, mono=False, color=(20, 30, 48)):
        self.label_pill(cx, cy, text, size=size, bold=bold, mono=mono, color=color, bg=None)

    def text_left(self, x, y, text, size=15, bold=False, mono=False, color=(20, 30, 48)):
        runs = self._split_runs(text, size, bold, mono)
        s = self.s
        cur_x = x * s
        _, th = self._measure_runs(runs)
        for txt, f in runs:
            bb = self.draw.textbbox((0, 0), txt, font=f)
            self.draw.text((cur_x, y * s), txt, font=f, fill=color)
            cur_x += bb[2] - bb[0] + (1 * s if len(runs) > 1 else 0)

    def save(self, name):
        out = self.img.resize((self.w, self.h), Image.Resampling.LANCZOS)
        p = os.path.join(OUT_DIR, name)
        out.save(p)
        print(f"Saved diagram: {p} ({out.size})")


def draw_fig1_constraints():
    """图 1：为什么常规 ELF 不能直接做 Shellcode？（PIC + 无 0 字节 两大铁律）"""
    cv = ExcalidrawCanvas(1200, 620, seed=101)
    cv.text_center(600, 34, "为什么普通 ELF 可执行代码不能直接作 Shellcode？", size=24, bold=True, color=(20, 48, 92))

    # 左半：普通 hello.o / hello 的困境
    cv.hand_box(40, 75, 530, 505, theme="red", fill_style="soft", border_w=2.6)
    cv.text_center(305, 105, "困境：常规汇编 hello.o (Task 1 实测)", size=19, bold=True, color=(185, 28, 28))

    cv.hand_box(70, 140, 470, 118, theme="red", fill_style="hachure", gap=13)
    cv.label_pill(305, 165, "问题 ①：依赖重定位与绝对地址", size=16, bold=True, color=(153, 27, 27), bg=(255, 241, 241))
    cv.label_pill(305, 198, "mov rsi, msg  ->  48 be 00 00 00 00 00 00 00 00", size=14, mono=True, color=(30, 41, 59), bg=(255, 241, 241))
    cv.label_pill(305, 230, "必须靠 ld 按 .rela.text 填 0x402000，ASLR 下会失效", size=14, color=(71, 85, 105), bg=(255, 241, 241))

    cv.hand_box(70, 280, 470, 130, theme="yellow", fill_style="hachure", gap=13)
    cv.label_pill(305, 305, "问题 ②：充斥大量 0x00（39 B 中占 24 B = 61.5%）", size=16, bold=True, color=(180, 83, 9), bg=(255, 250, 230))
    cv.label_pill(305, 338, "mov eax, 1  ->  b8 01 00 00 00  (含 3 个 00)", size=14, mono=True, color=(30, 41, 59), bg=(255, 250, 230))
    cv.label_pill(305, 372, "strcpy / sprintf 遇 0x00 立即截断，后半段丢失！", size=14, bold=True, color=(185, 28, 28), bg=(255, 250, 230))

    cv.hand_box(70, 434, 470, 120, theme="gray", fill_style="soft")
    cv.text_center(305, 464, "注入缓冲区（C 字符串通道）", size=15, bold=True)
    cv.text_center(305, 496, "[ bf 01 00 00 ... ]  -->  在 0x00 处被提前斩断！", size=14, mono=True, color=(185, 28, 28))
    cv.text_center(305, 526, "结果：仅剥离 .text 段无法独立运行", size=14, color=(71, 85, 105))

    # 中间手绘大箭头
    cv.hand_arrow(580, 315, 635, 315, color=(25, 113, 194), width=3.5, head_len=16)

    # 右半：Shellcode 两大铁律及解法
    cv.hand_box(645, 75, 515, 505, theme="green", fill_style="soft", border_w=2.6)
    cv.text_center(902, 105, "解法：合格 Shellcode 的两条铁律", size=19, bold=True, color=(21, 128, 61))

    cv.hand_box(675, 145, 455, 175, theme="blue", fill_style="hachure", gap=13)
    cv.label_pill(902, 173, "铁律 ①：位置无关（Position-Independent）", size=16, bold=True, color=(3, 105, 161), bg=(235, 246, 255))
    cv.label_pill(902, 210, "运行时动态计算地址，不写死任何绝对地址：", size=14, color=(30, 41, 59), bg=(235, 246, 255))
    cv.label_pill(902, 245, "• 方法一（Task 2）：jmp-call-pop 代码段取址", size=14, bold=True, color=(25, 113, 194), bg=(235, 246, 255))
    cv.label_pill(902, 280, "• 方法二（Task 3）：push + mov reg, rsp 栈取址", size=14, bold=True, color=(25, 113, 194), bg=(235, 246, 255))

    cv.hand_box(675, 345, 455, 205, theme="green", fill_style="hachure", gap=13)
    cv.label_pill(902, 373, "铁律 ②：绝对零 0x00 字节（Zero-Free）", size=16, bold=True, color=(21, 128, 61), bg=(238, 251, 240))
    cv.label_pill(902, 410, "用等效无零指令替换所有带 00 立即数的机器码：", size=14, color=(30, 41, 59), bg=(238, 251, 240))
    cv.label_pill(902, 446, "• xor rax, rax (48 31 c0)  替代  mov rax, 0", size=14, mono=True, color=(21, 128, 61), bg=(238, 251, 240))
    cv.label_pill(902, 480, "• mov al, 59   (b0 3b)     替代  mov eax, 59", size=14, mono=True, color=(21, 128, 61), bg=(238, 251, 240))
    cv.label_pill(902, 514, "• 0xFF 占位 + 运行期写回 0x00 / push rdx=0", size=14, mono=True, color=(21, 128, 61), bg=(238, 251, 240))

    cv.save("fig1_constraints.png")


def draw_fig2_jmp_call_pop():
    """图 2：Task 2 方法一思想精髓 —— jmp-call-pop 动态取址与代码段布局"""
    cv = ExcalidrawCanvas(1200, 630, seed=202)
    cv.text_center(600, 34, "方法一核心思想：jmp - call - pop 动态取址与原地构造 argv[]", size=23, bold=True, color=(20, 48, 92))

    # 左侧：代码段顺序结构（高/低内存线性排布）
    cv.text_center(270, 78, "代码段内存布局（单块连续机器码，60 B）", size=17, bold=True, color=(51, 65, 85))

    # 1. jmp short two
    cv.hand_box(60, 102, 420, 56, theme="yellow", fill_style="hachure")
    cv.label_pill(270, 130, "_start:  jmp short two    ; ① 先向下跳过逻辑区", size=14, bold=True, mono=True, bg=(255, 250, 230))

    # 2. one: 逻辑主体
    cv.hand_box(60, 174, 420, 178, theme="blue", fill_style="soft")
    cv.text_left(76, 184, "one: (0x400082)", size=14, bold=True, mono=True, color=(25, 113, 194))
    cv.text_left(76, 210, "pop rbx             ; ③ rbx = 0x4000a8 (栈顶弹出!)", size=13.5, bold=True, mono=True, color=(185, 28, 28))
    cv.text_left(76, 236, "mov [rbx+8], rbx    ; 写 argv[0] = &'/bin/sh'", size=13.5, mono=True)
    cv.text_left(76, 260, "xor rax, rax        ; rax = 0", size=13.5, mono=True)
    cv.text_left(76, 284, "mov [rbx+16], rax   ; 写 argv[1] = NULL (0)", size=13.5, mono=True)
    cv.text_left(76, 308, "mov [rbx+7], al     ; 修补 '/bin/sh' 结尾 0xFF->00", size=13.5, mono=True)
    cv.text_left(76, 330, "mov rdi, rbx / lea rsi, [rbx+8] / syscall", size=13.5, mono=True, color=(21, 128, 61))

    # 3. two: call one
    cv.hand_box(60, 368, 420, 56, theme="purple", fill_style="hachure")
    cv.label_pill(270, 396, "two:  call one            ; ② 压入下一行地址并回跳!", size=14, bold=True, mono=True, bg=(248, 240, 255))

    # 4. 数据区紧贴在 call one 后面！
    cv.hand_box(60, 440, 420, 145, theme="green", fill_style="hachure")
    cv.label_pill(270, 464, "紧跟 call 之后的不是指令，而是数据区！(0x4000a8)", size=14, bold=True, color=(21, 128, 61), bg=(238, 251, 240))
    cv.label_pill(270, 498, "[rbx+0]  '/bin/sh', 0xFF   (8 B 字符串，运行时变 00)", size=13.5, mono=True, bg=(238, 251, 240))
    cv.label_pill(270, 530, "[rbx+8]  'AAAAAAAA' -> 0x4000a8 (argv[0] 指针)", size=13.5, mono=True, bg=(238, 251, 240))
    cv.label_pill(270, 560, "[rbx+16] 'BBBBBBBB' -> 0x000000 (argv[1] = NULL)", size=13.5, mono=True, bg=(238, 251, 240))

    # 弯箭头：① jmp short two 跳过 one
    cv.hand_arrow(58, 130, 58, 396, color=(217, 119, 6), width=2.8, curve=26, head_len=13)
    cv.text_center(20, 260, "①\n跳\n向\ntwo", size=13, bold=True, color=(180, 83, 9))

    # 右侧：Call/Pop 栈压入机制 + mov vs lea 核心辨析
    cv.hand_box(555, 90, 600, 225, theme="purple", fill_style="soft")
    cv.text_center(855, 118, "核心机关：为什么 call one 能算出运行时地址？", size=18, bold=True, color=(107, 33, 168))
    cv.text_left(578, 152, "1. CPU 执行 call one 时，硬件自动把下一条地址", size=15, bold=False)
    cv.text_left(578, 180, "   （即 0x4000a8，紧挨着的 '/bin/sh' 首地址）", size=15, bold=True, color=(21, 128, 61))
    cv.text_left(578, 208, "   当作「返回地址」压入当前栈顶 RSP！", size=15)
    cv.text_left(578, 242, "2. one 第一句执行 pop rbx：根本不返回，", size=15)
    cv.text_left(578, 270, "   直接把栈顶弹出送进 rbx -> 完美拿到动态地址！", size=15, bold=True, color=(185, 28, 28))

    # 箭头：call one -> 右上原理框 -> 指向 pop rbx
    cv.hand_arrow(482, 396, 553, 210, color=(107, 33, 168), width=2.6, curve=-28)
    cv.hand_arrow(553, 272, 482, 214, color=(185, 28, 28), width=2.6, curve=22)

    # 右下：mov vs lea + --omagic 关键辨析
    cv.hand_box(555, 342, 600, 243, theme="gray", fill_style="soft")
    cv.text_center(855, 370, "两大易错关键点解析", size=18, bold=True, color=(30, 41, 59))

    cv.hand_box(578, 396, 554, 86, theme="blue", fill_style="soft")
    cv.text_left(592, 408, "① mov rdi, rbx  vs  lea rsi, [rbx+8]", size=15, bold=True, mono=True, color=(25, 113, 194))
    cv.text_left(592, 434, "• rdi = rbx（直接传字符串首地址 '/bin/sh'）", size=14)
    cv.text_left(592, 458, "• lea 只算地址不读内存：rsi = rbx+8（传指针数组 argv[] 地址）", size=14, color=(21, 128, 61))

    cv.hand_box(578, 496, 554, 72, theme="yellow", fill_style="soft")
    cv.text_left(592, 506, "② 为何独立测试编译必须加 ld --omagic？", size=15, bold=True, color=(180, 83, 9))
    cv.text_left(592, 534, "本法需修改代码段里的 0xFF 和 argv[]，--omagic 让 .text 可写", size=14)

    cv.save("fig2_jmp_call_pop.png")


def draw_fig3_zero_elimination():
    """图 3：Task 2.b 消除 0x00 字节四大汇编改写手法矩阵"""
    cv = ExcalidrawCanvas(1200, 620, seed=303)
    cv.text_center(600, 34, "Task 2.b：消除 0x00 字节的四大汇编技巧（64 B / 12 零 -> 60 B / 0 零）", size=22, bold=True, color=(20, 48, 92))

    cards = [
        ("技巧 ①：异或自清零", "blue",
         "原指令：mov eax, 0x00", "b8 00 00 00 00  (含 4 个 00)",
         "新指令：xor rax, rax", "48 31 c0  (0 个 00，省 2 B!)",
         "原理：同值异或必为 0，指令编码完全不含立即数 0"),
        ("技巧 ②：清零后写低 8 位", "green",
         "原指令：mov eax, 0x3b (59)", "b8 3b 00 00 00  (含 3 个 00)",
         "新指令：mov al, 59 (先清 rax)", "b0 3b  (仅 2 字节，0 个 00!)",
         "原理：先 xor rax,rax 保证高 56 位为 0，再仅写 al"),
        ("技巧 ③：非零占位 + 运行期写回", "yellow",
         "原数据：db '/bin/sh', 0x00", "2f 62 69 6e 2f 73 68 00  (末尾 00)",
         "新指令：db '/bin/sh', 0xFF", "运行后 mov byte [rbx+7], al (al=0)",
         "原理：机器码里用 0xFF 占位，运行时原地修补回 NUL"),
        ("技巧 ④：复杂命令多串复用清零", "purple",
         "需求：3 段串 + 4 指针 argv[]", "Task 2.c 共 125 B / Task 2.d 174 B",
         "做法：一次 xor rax, rax 复用", "mov [rbx+9],[rbx+12],[rbx+31], al",
         "原理：所有字符串末尾和 argv[last]/envp[last] 共用 al=0"),
    ]

    positions = [(45, 78), (615, 78), (45, 348), (615, 348)]
    for (title, theme, old_asm, old_hex, new_asm, new_hex, note), (x, y) in zip(cards, positions):
        cv.hand_box(x, y, 540, 240, theme=theme, fill_style="soft", border_w=2.5)
        _, edge_c, _ = PALETTE[theme]
        cv.text_center(x + 270, y + 26, title, size=18, bold=True, color=edge_c)

        # 红框（旧）-> 绿框（新）
        cv.hand_box(x + 20, y + 50, 232, 118, theme="red", fill_style="hachure", gap=12)
        cv.label_pill(x + 136, y + 72, "改写前（含 00）", size=13, bold=True, color=(185, 28, 28), bg=(255, 241, 241))
        cv.label_pill(x + 136, y + 106, old_asm, size=12.5, bold=True, mono=True, bg=(255, 241, 241))
        cv.label_pill(x + 136, y + 140, old_hex, size=11.5, mono=True, color=(185, 28, 28), bg=(255, 241, 241))

        cv.hand_arrow(x + 256, y + 108, x + 286, y + 108, color=edge_c, width=2.8, head_len=11)

        cv.hand_box(x + 290, y + 50, 232, 118, theme="green", fill_style="hachure", gap=12)
        cv.label_pill(x + 406, y + 72, "改写后（零 00）", size=13, bold=True, color=(21, 128, 61), bg=(238, 251, 240))
        cv.label_pill(x + 406, y + 106, new_asm, size=12.5, bold=True, mono=True, bg=(238, 251, 240))
        cv.label_pill(x + 406, y + 140, new_hex, size=11.5, mono=True, color=(21, 128, 61), bg=(238, 251, 240))

        cv.text_center(x + 270, y + 202, note, size=13.5, color=(51, 65, 85))

    cv.save("fig3_zero_elimination.png")


def draw_fig4_push_rsp_stack():
    """图 4：Task 3 方法二思想精髓 —— 纯栈 push/rsp 构造 bash -c 'echo hello; ls -la' (89 B)"""
    cv = ExcalidrawCanvas(1200, 630, seed=404)
    cv.text_center(600, 34, "方法二核心思想：利用栈帧（push / rsp）动态构造字符串与 argv[]", size=22, bold=True, color=(20, 48, 92))

    # 左侧：3 个关键动作步骤
    cv.text_center(275, 76, "三步压栈构造法则（小端序 + 逆序）", size=17, bold=True, color=(51, 65, 85))

    cv.hand_box(40, 102, 470, 142, theme="yellow", fill_style="hachure")
    cv.label_pill(275, 128, "第一步：逆序将 3 个字符串切成 8B 块压栈", size=15, bold=True, color=(180, 83, 9), bg=(255, 250, 230))
    cv.label_pill(275, 162, "• 尾部先用 push rdx (0) 或 mov al 放 NUL 结束符", size=13.5, bg=(255, 250, 230))
    cv.label_pill(275, 192, "• 不足 8 字节尾部用空格补齐或 al/ax 小寄存器压栈", size=13.5, bg=(255, 250, 230))
    cv.label_pill(275, 222, "• 压完 '/bin/bash' 后，mov rbx, rsp 记下基址", size=13.5, bold=True, mono=True, color=(25, 113, 194), bg=(255, 250, 230))

    cv.hand_box(40, 266, 470, 146, theme="blue", fill_style="hachure")
    cv.label_pill(275, 292, "第二步：逆序压入 argv[3..0] 指针数组", size=15, bold=True, color=(25, 113, 194), bg=(235, 246, 255))
    cv.label_pill(275, 326, "push rdx          ; argv[3] = NULL", size=13.5, mono=True, bg=(235, 246, 255))
    cv.label_pill(275, 354, "push rbx          ; argv[0] = &'/bin/bash'", size=13.5, mono=True, bg=(235, 246, 255))
    cv.label_pill(275, 384, "lea rax,[rbx+16]; push rax (argv[1], argv[2] 同理)", size=13.5, mono=True, bg=(235, 246, 255))

    cv.hand_box(40, 434, 470, 142, theme="green", fill_style="hachure")
    cv.label_pill(275, 460, "第三步：直接由 rsp / rbx 设置系统调用寄存器", size=15, bold=True, color=(21, 128, 61), bg=(238, 251, 240))
    cv.label_pill(275, 494, "mov rsi, rsp   ; rsi 指向栈顶 argv[0..3]", size=13.5, bold=True, mono=True, bg=(238, 251, 240))
    cv.label_pill(275, 524, "mov rdi, rbx   ; rdi = '/bin/bash'", size=13.5, bold=True, mono=True, bg=(238, 251, 240))
    cv.label_pill(275, 554, "xor rdx, rdx; mov al, 59; syscall  (仅 89 B!)", size=13.5, bold=True, mono=True, color=(21, 128, 61), bg=(238, 251, 240))

    # 右侧：直观栈内存图（高地址在上，低地址在下）
    cv.text_center(865, 76, "运行时栈内存布局（高地址 -> 低地址向下生长）", size=17, bold=True, color=(51, 65, 85))

    stack_slots = [
        ("高地址  字符串区（先压入）", "gray", "软分隔"),
        ("[rbx+32]  'echo hel' + 'lo; ls -' + 'la\\0'  (24 B)", "yellow", "hachure"),
        ("[rbx+16]  '-c\\0' (16 B 对齐占位，含结尾 0)", "yellow", "hachure"),
        ("[rbx+0]   '/bin/bash\\0' (16 B，rbx 指向这里)", "yellow", "hachure"),
        ("[rsp+24]  argv[3] = 0x0000000000000000 (NULL)", "blue", "hachure"),
        ("[rsp+16]  argv[2] = rbx + 32 (&'echo hello; ls -la')", "blue", "hachure"),
        ("[rsp+8]   argv[1] = rbx + 16 (&'-c')", "blue", "hachure"),
        ("[rsp+0]   argv[0] = rbx + 0  (&'/bin/bash')  <-- rsi", "green", "hachure"),
    ]
    sy = 102
    for text, theme, fstyle in stack_slots:
        if fstyle == "软分隔":
            cv.text_center(865, sy + 14, text, size=14, bold=True, color=(100, 116, 139))
            sy += 34
        else:
            cv.hand_box(585, sy, 560, 52, theme=theme, fill_style=fstyle, gap=14)
            cv.label_pill(865, sy + 26, text, size=13.5, bold=("rsp+0" in text or "rbx+0" in text), mono=True, bg=PALETTE[theme][2])
            sy += 62

    # 向下生长箭头
    cv.hand_arrow(1165, 140, 1165, 560, color=(201, 42, 42), width=3.0, head_len=14)
    cv.text_center(1165, 118, "栈生长\n方向", size=12, bold=True, color=(201, 42, 42))

    # 左侧步骤与右侧栈区连线
    cv.hand_arrow(512, 175, 582, 235, color=(217, 119, 6), width=2.4)
    cv.hand_arrow(512, 338, 582, 420, color=(25, 113, 194), width=2.4)
    cv.hand_arrow(512, 505, 582, 540, color=(43, 138, 62), width=2.4)

    cv.save("fig4_push_rsp_stack.png")


def draw_fig5_compare_and_security():
    """图 5：两种方法对比总结与底层安全防御启示"""
    cv = ExcalidrawCanvas(1200, 600, seed=505)
    cv.text_center(600, 34, "方法一 (call/pop) vs 方法二 (push/rsp) 本质对比与安全防御启示", size=22, bold=True, color=(20, 48, 92))

    # 上半左右两张方法对比手绘卡片
    cv.hand_box(45, 78, 535, 255, theme="purple", fill_style="soft", border_w=2.6)
    cv.text_center(312, 108, "方法一：jmp - call - pop（代码段存数据）", size=18, bold=True, color=(107, 33, 168))
    cv.text_left(70, 142, "• 体积：/bin/sh = 60 B，复杂 bash -c = 125 B，env = 174 B", size=14.5)
    cv.text_left(70, 174, "• 优点：任意长字符串直接 db 拼写，不需切 8B 逆序压栈", size=14.5, color=(21, 128, 61))
    cv.text_left(70, 206, "• 局限：必须修改数据区 (0xFF->00 及 argv[]) ->", size=14.5, color=(185, 28, 28))
    cv.text_left(70, 236, "        测试需加 ld --omagic 使代码段可写；代码数据混排", size=14.5, color=(185, 28, 28))
    cv.hand_box(70, 268, 485, 48, theme="yellow", fill_style="hachure")
    cv.label_pill(312, 292, "最适合：数据量多/多环境变量（如 Task 2.d 174 B）", size=14, bold=True, color=(180, 83, 9), bg=(255, 250, 230))

    cv.hand_box(620, 78, 535, 255, theme="green", fill_style="soft", border_w=2.6)
    cv.text_center(887, 108, "方法二：push / rsp（栈上动态构数据）", size=18, bold=True, color=(21, 128, 61))
    cv.text_left(645, 142, "• 体积：/bin/sh = 30 B，复杂 bash -c = 89 B（省 29%!）", size=14.5, bold=True, color=(21, 128, 61))
    cv.text_left(645, 174, "• 优点：代码与数据完全分离，无需写代码段（不用 --omagic）", size=14.5, color=(21, 128, 61))
    cv.text_left(645, 206, "• 难点：字符串需手工按 8B 切片、小端反转并控制末尾 0x00", size=14.5, color=(71, 85, 105))
    cv.text_left(645, 236, "        对齐要求较高，复杂长参数组装略繁琐", size=14.5, color=(71, 85, 105))
    cv.hand_box(645, 268, 485, 48, theme="green", fill_style="hachure")
    cv.label_pill(887, 292, "最适合：受限空间极限短码、标准只读代码段场景", size=14, bold=True, color=(21, 128, 61), bg=(238, 251, 240))

    # 下半：三位一体的系统安全防御启示（由实验反推操作系统纵深防护）
    cv.hand_box(45, 362, 1110, 208, theme="blue", fill_style="soft", border_w=2.6)
    cv.text_center(600, 392, "从汇编机制看现代操作系统四大纵深防御（为什么老师让我们写 Shellcode？）", size=18, bold=True, color=(20, 48, 92))

    defs = [
        ("① W^X 与 NX/DEP", "不可执行栈/堆\n代码只读、数据不可执行\n直接阻断注入执行", "red"),
        ("② ASLR 地址随机化", "实验开启 ASLR=2\n迫使写死地址直接失效\n提高利用难度", "yellow"),
        ("③ 禁用危险 C 函数", "弃用 strcpy / gets\n改用 strncpy / snprintf\n消除溢出注入入口", "blue"),
        ("④ 最小权限与沙箱", "seccomp 限制 syscall\n如拦截 execve (59)\n阻断 Shell 启动", "green"),
    ]
    dx = 70
    for title, desc, th in defs:
        cv.hand_box(dx, 420, 248, 130, theme=th, fill_style="hachure", gap=13)
        _, ec, bg = PALETTE[th]
        cv.label_pill(dx + 124, 444, title, size=15, bold=True, color=ec, bg=bg)
        for li, line in enumerate(desc.split("\n")):
            cv.label_pill(dx + 124, 476 + li * 24, line, size=12.5, color=(30, 41, 59), bg=bg, pad_y=2)
        dx += 270

    cv.save("fig5_method_compare.png")


if __name__ == "__main__":
    draw_fig1_constraints()
    draw_fig2_jmp_call_pop()
    draw_fig3_zero_elimination()
    draw_fig4_push_rsp_stack()
    draw_fig5_compare_and_security()
    print("ALL 5 EXCALIDRAW DIAGRAMS GENERATED!")
