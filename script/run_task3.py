# -*- coding: utf-8 -*-
"""
run_task3.py —— SEED Shellcode 实验 Task 3（方法二：push/rsp）截图
================================================================

时间   : 2026-11-17
原因   : Task 3.a 要求用方法二实现 /bin/bash -c "echo hello; ls -la" 并证明无 0 字节；
         需要真实终端截图。Task 3.b 为文字对比，无需截图。
结果   : 截图位于 screenshots/task3/。

截图行数预算（默认字号 21 行 x 77 列）
--------------------------------------
  3a-01 运行复杂命令   约 14 行
  3a-02 0 字节验证     约 9 行

用法：python script/run_task3.py      （Python 3.10）
"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

import vmshot  # noqa: E402
from seed_sh import SSH  # noqa: E402

SRC = os.path.join(_HERE, "sources")
LAB = "/home/seed/shellcode-lab"
COUNT = 'python3 -c "d=open(\'sc.bin\',\'rb\').read();print(len(d),d.count(0))"'


def main():
    s = SSH()
    s.run("mkdir -p %s/task3" % LAB)
    s.put(os.path.join(SRC, "bash_sh64.s"), "%s/task3/bash_sh64.s" % LAB)
    s.close()

    os.makedirs(os.path.join(_ROOT, "screenshots", "task3"), exist_ok=True)
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task3")
        lab.run("nasm -f elf64 -o bash_sh64.o bash_sh64.s", settle=1.2)
        lab.run("ld -o bash_sh64 bash_sh64.o", settle=1.2)
        lab.run("./bash_sh64", settle=3.0)
        lab.shot("task3/3a-01-run")

        lab.run("clear")
        lab.run("objcopy -O binary --only-section=.text bash_sh64.o sc.bin")
        lab.run(COUNT, settle=1.2)
        lab.run("xxd -p -c 25 sc.bin", settle=1.2)
        lab.shot("task3/3a-02-zerocheck")
    finally:
        lab.close()
    print("[done] screenshots/task3/")


if __name__ == "__main__":
    main()
