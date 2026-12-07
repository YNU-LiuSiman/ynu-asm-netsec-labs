# -*- coding: utf-8 -*-
"""
run_asm_exp4.py —— 《汇编语言实验》实验四（ARM 内联汇编编程）自动运行与真实截图

时间   : 2026-12-05
原因   : 在 SEED Ubuntu 20.04 虚拟机中利用 arm-linux-gnueabihf-gcc + qemu-arm +
         gdb-multiarch 完成实验四（数组累加和与平均值、姓名拼音字符计数）的交叉编译、
         运行验证与调试反汇编截图。
结果   : 截图输出至 screenshots/asm_lab/exp4/01..04.png。
"""
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

from seed_sh import SSH
import vmshot

SRC_DIR = os.path.join(_HERE, "asm_lab_sources")
REMOTE_DIR = "/home/seed/asm-lab/exp4"


def upload_and_verify():
    s = SSH()
    s.run(f"mkdir -p {REMOTE_DIR}")
    for fn in ("exp4_1_sum_avg.c", "exp4_2_strlen.c"):
        s.put(os.path.join(SRC_DIR, fn), f"{REMOTE_DIR}/{fn}")
    for fn, exe in (("exp4_1_sum_avg.c", "exp4_1_sum_avg"), ("exp4_2_strlen.c", "exp4_2_strlen")):
        rc, out, err = s.run(
            f"cd {REMOTE_DIR} && arm-linux-gnueabihf-gcc -g -O0 -mcpu=cortex-a7 -Wall -static {fn} -o {exe} "
            f"&& file {exe} && qemu-arm ./{exe}"
        )
        print(f"=== {exe} (rc={rc}) ===")
        print(out.strip())
        if err.strip():
            print("STDERR:", err.strip())
        if rc != 0:
            raise RuntimeError(f"ARM 编译或运行 {fn} 失败: {err}")
    s.close()


def capture_shots():
    lab = vmshot.Lab(maximize=True, zoom_out=1, cwd=REMOTE_DIR)
    try:
        # 图 1：exp4_1 交叉编译链接 + qemu-arm 运行
        lab.run("clear", settle=0.4)
        lab.run(
            "rm -f exp4_1_sum_avg && arm-linux-gnueabihf-gcc -g -O0 -mcpu=cortex-a7 -Wall -static exp4_1_sum_avg.c -o exp4_1_sum_avg && file exp4_1_sum_avg",
            settle=1.8,
        )
        lab.run("qemu-arm ./exp4_1_sum_avg", settle=1.0)
        p1 = lab.shot("asm_lab/exp4/01-arm-sum-avg-run")
        print("saved:", p1)

        # 图 2：exp4_1 gdb-multiarch + qemu-arm -g 远程调试（查看 ARM 反汇编与寄存器）
        lab.zoom_to(2)
        lab.run("clear", settle=0.4)
        lab.run(
            "qemu-arm -g 12345 ./exp4_1_sum_avg & sleep 0.5 && "
            "gdb-multiarch -q -nx -ex 'set pagination off' -ex 'target remote :12345' "
            "-ex 'b 30' -ex 'c' -ex 'p sum' -ex 'p avg' -ex 'x/10i main+52' -ex 'info reg r0 r1 r2 r3' -ex 'detach' -ex 'quit' ./exp4_1_sum_avg",
            settle=2.5,
        )
        p2 = lab.shot("asm_lab/exp4/02-arm-sum-avg-gdb")
        print("saved:", p2)

        # 图 3：exp4_2 姓名拼音长度 交叉编译链接 + qemu-arm 运行
        lab.zoom_to(1)
        lab.run("clear", settle=0.4)
        lab.run(
            "rm -f exp4_2_strlen && arm-linux-gnueabihf-gcc -g -O0 -mcpu=cortex-a7 -Wall -static exp4_2_strlen.c -o exp4_2_strlen && file exp4_2_strlen",
            settle=1.8,
        )
        lab.run("qemu-arm ./exp4_2_strlen", settle=1.0)
        p3 = lab.shot("asm_lab/exp4/03-arm-strlen-run")
        print("saved:", p3)

        # 图 4：exp4_2 gdb-multiarch + qemu-arm -g 远程调试
        lab.zoom_to(2)
        lab.run("clear", settle=0.4)
        lab.run(
            "qemu-arm -g 12346 ./exp4_2_strlen & sleep 0.5 && "
            "gdb-multiarch -q -nx -ex 'set pagination off' -ex 'target remote :12346' "
            "-ex 'b 30' -ex 'c' -ex 'p len' -ex 'x/10i main+24' -ex 'info reg r0 r1 r2' -ex 'detach' -ex 'quit' ./exp4_2_strlen",
            settle=2.5,
        )
        p4 = lab.shot("asm_lab/exp4/04-arm-strlen-gdb")
        print("saved:", p4)
    finally:
        lab.close(kill_terminal=True)


if __name__ == "__main__":
    upload_and_verify()
    capture_shots()
