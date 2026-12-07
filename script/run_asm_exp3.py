# -*- coding: utf-8 -*-
"""
run_asm_exp3.py —— 《汇编语言实验》实验三（Linux gcc AT&T 内联汇编）自动运行与真实截图

时间   : 2026-12-05
原因   : 按 docs/汇编语言实验.docx 要求，在 SEED Ubuntu 20.04 虚拟机中编译、运行并
         使用 gdb 调试实验三的两个 gcc AT&T 内联汇编程序（冒泡排序、四则运算），
         保留真实编译链接步骤与调试器截图。
结果   : 截图输出至 screenshots/asm_lab/exp3/01..04.png。
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

from seed_sh import SSH
import vmshot

SRC_DIR = os.path.join(_HERE, "asm_lab_sources")
REMOTE_DIR = "/home/seed/asm-lab/exp3"


def upload_sources():
    s = SSH()
    s.run(f"mkdir -p {REMOTE_DIR}")
    for fn in ("exp3_1_bubble.c", "exp3_2_arith.c"):
        s.put(os.path.join(SRC_DIR, fn), f"{REMOTE_DIR}/{fn}")
    # 先在后台验证能无警告编译运行，打印原始输出留档
    for fn, exe in (("exp3_1_bubble.c", "exp3_1_bubble"), ("exp3_2_arith.c", "exp3_2_arith")):
        rc, out, err = s.run(f"cd {REMOTE_DIR} && gcc -g -O0 -Wall {fn} -o {exe} && ./{exe}")
        print(f"=== {exe} (rc={rc}) ===")
        print(out.strip())
        if err.strip():
            print("STDERR:", err.strip())
        if rc != 0:
            raise RuntimeError(f"编译或运行 {fn} 失败: {err}")
    s.close()


def capture_shots():
    lab = vmshot.Lab(maximize=True, zoom_out=1, cwd=REMOTE_DIR)
    try:
        # 图 1：冒泡排序 编译链接 + 运行
        lab.run("clear", settle=0.4)
        lab.run("rm -f exp3_1_bubble && gcc -g -O0 -Wall exp3_1_bubble.c -o exp3_1_bubble && ls -lh exp3_1_bubble", settle=1.2)
        lab.run("./exp3_1_bubble", settle=1.0)
        p1 = lab.shot("asm_lab/exp3/01-bubble-build-run")
        print("saved:", p1)

        # 图 2：冒泡排序 gdb 调试（反汇编内联汇编段 + 断点检查数组与寄存器）
        lab.zoom_to(2)
        lab.run("clear", settle=0.4)
        lab.run("gdb -q -nx -ex 'set pagination off' -ex 'set confirm off' -ex 'b 47' -ex 'run' -ex 'p wx' -ex 'x/12i outer_loop' -ex 'quit' ./exp3_1_bubble", settle=2.0)
        p2 = lab.shot("asm_lab/exp3/02-bubble-gdb")
        print("saved:", p2)

        # 图 3：四则运算 编译链接 + 运行
        lab.zoom_to(1)
        lab.run("clear", settle=0.4)
        lab.run("rm -f exp3_2_arith && gcc -g -O0 -Wall exp3_2_arith.c -o exp3_2_arith && ls -lh exp3_2_arith", settle=1.2)
        lab.run("./exp3_2_arith", settle=1.0)
        p3 = lab.shot("asm_lab/exp3/03-arith-build-run")
        print("saved:", p3)

        # 图 4：四则运算 gdb 调试（反汇编 calc_asm + 单步/返回后检查 eax）
        lab.zoom_to(2)
        lab.run("clear", settle=0.4)
        lab.run("gdb -q -nx -ex 'set pagination off' -ex 'set confirm off' -ex 'b calc_asm' -ex 'run' -ex 'disassemble calc_asm' -ex 'finish' -ex 'info reg eax' -ex 'quit' ./exp3_2_arith", settle=2.0)
        p4 = lab.shot("asm_lab/exp3/04-arith-gdb")
        print("saved:", p4)
    finally:
        lab.close(kill_terminal=True)


if __name__ == "__main__":
    upload_sources()
    capture_shots()
