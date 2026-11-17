# -*- coding: utf-8 -*-
"""
run_task2.py —— SEED Shellcode 实验 Task 2（方法一）全部截图
===========================================================

时间   : 2026-11-17
原因   : Task 2.a~2.d 都要留下真实终端截图（运行、gdb 调试、去零验证），供 Word 报告使用。
结果   : 截图位于 screenshots/task2/；机器码数据见 tmp/logs/task23/data.json。

截图行数预算（实测：默认字号 21 行 x 77 列，每缩小一档 +4~5 行）
--------------------------------------------------------------------
每张截图都先 clear，保证「命令行 + 输出 + 提示符」总行数不超过可视行数：
  2a-01 运行拿 shell      约 8 行   -> 默认字号
  2a-02 objdump           24 行    -> 缩小两档（30 行）
  2a-03 gdb 取址          约 15 行  -> 默认字号（用 -nx 关掉 peda，画面才装得下）
  2a-04 gdb argv          约 10 行  -> 默认字号
  2a-05 原始 0 字节统计    约 5 行   -> 默认字号
  2b-01 运行拿 shell      约 8 行
  2b-02 去零前后对比      约 14 行
  2c-01 运行复杂命令      约 19 行
  2c-02 0 字节验证        约 10 行
  2d-01 运行 env          约 8 行
  2d-02 0 字节验证        约 11 行

用法：python script/run_task2.py      （Python 3.10，见 docs/01）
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

# 打印「长度 0 字节数」，命令行长度控制在 77 列以内
COUNT = "python3 -c \"d=open('sc.bin','rb').read();print(len(d),d.count(0))\""


def upload(s):
    s.run("mkdir -p %s/task2a %s/task2 %s/task3" % (LAB, LAB, LAB))
    s.run("cd %s/task2a && cp ../Labsetup/mysh64.s ." % LAB)
    for name in ("mysh64_z.s", "mysh_bash64.s", "myenv64.s"):
        s.put(os.path.join(SRC, name), "%s/task2/%s" % (LAB, name))
    s.put(os.path.join(SRC, "bash_sh64.s"), "%s/task3/bash_sh64.s" % LAB)


def task_2a():
    # ---- 2.a 编译运行，看能否拿到 shell ----
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task2a")
        lab.run("nasm -g -f elf64 -o mysh64.o mysh64.s", settle=1.2)
        lab.run("ld --omagic -o mysh64 mysh64.o", settle=1.2)
        lab.run("./mysh64", settle=1.6)          # 进入 /bin/sh 子进程
        lab.run("id", settle=1.3)
        lab.shot("task2/2a-01-run-shell")
        lab.run("exit", settle=1.0)

        # objdump 输出 23 行，缩小两档（30 行）才完整
        lab.zoom_to(2)
        lab.run("clear")
        lab.run("objdump -Mintel -d mysh64.o", settle=1.5)
        lab.shot("task2/2a-02-objdump")
        lab.zoom_to(0)
    finally:
        lab.close()

    # ---- 2.a gdb：验证取址方式 ----
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task2a")
        lab.run("gdb -q -nx ./mysh64", settle=3.0)   # -nx：不加载 peda，画面才清爽
        lab.run("set confirm off", settle=0.9)
        lab.run("break one", settle=1.0)
        lab.run("run", settle=1.8)
        lab.run("stepi", settle=1.2)
        lab.run("print/x $rbx", settle=1.0)
        lab.run("x/s $rbx", settle=1.0)
        lab.shot("task2/2a-03-gdb-address")

        lab.key("ctrl+l")                            # 清屏但保留 gdb 会话
        lab.run("break *one+14", settle=1.0)
        lab.run("continue", settle=1.8)
        lab.run("x/3gx $rbx+8", settle=1.2)
        lab.shot("task2/2a-04-gdb-argv")
        lab.run("quit", settle=1.2)
    finally:
        lab.close()

    # ---- 2.a 原始代码的 0 字节统计 ----
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task2a")
        lab.run("objcopy -O binary --only-section=.text mysh64.o sc.bin")
        lab.run("echo 'sh 长度 0字节数：'", settle=0.8)
        lab.run(COUNT, settle=1.2)
        lab.shot("task2/2a-05-zeros-original")
    finally:
        lab.close()


def task_2b():
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task2")
        lab.run("nasm -g -f elf64 -o mysh64_z.o mysh64_z.s", settle=1.2)
        lab.run("ld --omagic -o mysh64_z mysh64_z.o", settle=1.2)
        lab.run("./mysh64_z", settle=1.6)
        lab.run("id", settle=1.3)
        lab.shot("task2/2b-01-run-shell")
        lab.run("exit", settle=1.0)

        lab.run("clear")
        lab.run("echo '原始 mysh64.o：'", settle=0.8)
        lab.run("objcopy -O binary --only-section=.text ../task2a/mysh64.o sc.bin")
        lab.run(COUNT, settle=1.2)
        lab.run("echo '去零后 mysh64_z.o：'", settle=0.8)
        lab.run("objcopy -O binary --only-section=.text mysh64_z.o sc.bin")
        lab.run(COUNT, settle=1.2)
        lab.run("xxd -p -c 30 sc.bin", settle=1.2)
        lab.shot("task2/2b-02-zerocheck")
    finally:
        lab.close()


def task_2c():
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task2")
        lab.run("nasm -f elf64 -o mysh_bash64.o mysh_bash64.s", settle=1.2)
        lab.run("ld --omagic -o mysh_bash64 mysh_bash64.o", settle=1.2)
        lab.run("./mysh_bash64", settle=3.0)     # 子 bash 执行完命令后自行退出
        lab.shot("task2/2c-01-run")

        lab.run("clear")
        lab.run("objcopy -O binary --only-section=.text mysh_bash64.o sc.bin")
        lab.run(COUNT, settle=1.2)
        lab.run("xxd -p -c 25 sc.bin", settle=1.2)   # 125 字节 -> 5 行
        lab.shot("task2/2c-02-zerocheck")
    finally:
        lab.close()


def task_2d():
    lab = vmshot.Lab(maximize=True)
    try:
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task2")
        lab.run("nasm -f elf64 -o myenv64.o myenv64.s", settle=1.2)
        lab.run("ld --omagic -o myenv64 myenv64.o", settle=1.2)
        lab.run("./myenv64", settle=2.0)
        lab.shot("task2/2d-01-run")

        lab.run("clear")
        lab.run("objcopy -O binary --only-section=.text myenv64.o sc.bin")
        lab.run(COUNT, settle=1.2)
        lab.run("xxd -p -c 25 sc.bin", settle=1.2)   # 174 字节 -> 7 行
        lab.shot("task2/2d-02-zerocheck")
    finally:
        lab.close()


def main():
    s = SSH()
    upload(s)
    s.close()
    os.makedirs(os.path.join(_ROOT, "screenshots", "task2"), exist_ok=True)
    task_2a()
    task_2b()
    task_2c()
    task_2d()
    print("[done] screenshots/task2/")


if __name__ == "__main__":
    main()
