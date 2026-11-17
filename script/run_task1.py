# -*- coding: utf-8 -*-
"""
run_task1.py —— SEED Shellcode 实验 Task 1：编写汇编代码（编译/链接/运行/取机器码）
================================================================================

时间   : 2026-11-17
原因   : 期中实验 Task 1 要求走通 nasm -> ld -> 运行 -> 提取机器码 的完整流程，
         并留下真实终端截图与原始输出，供 Word 报告使用。
结果   : 已完成（2026-11-17）。7 张截图存于 screenshots/task1/，原始输出存于
         tmp/logs/task1/，数据见 docs/03-实验结果与数据.md，Word 章节由
         script/build_doc.py 生成。

流程
----
1. 把官方 Labsetup.zip 上传到 VM（SFTP），在终端里解压；
2. 终端里依次执行 nasm 编译、ld 链接、./hello 运行，并截图；
3. objdump -Mintel -d hello.o / xxd -p -c 20 hello.o 取机器码，并截图；
4. 用 ssh 重新执行同样的命令，把「纯文本原始输出」落盘到 tmp/logs/task1/。

用法：python script/run_task1.py          （必须用 Python 3.10，见 docs/01）
"""
from __future__ import annotations

import json
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

import vmshot  # noqa: E402
from seed_sh import SSH  # noqa: E402

LAB_ZIP = os.path.join(_ROOT, "tmp", "Labsetup.zip")
LOG_DIR = os.path.join(_ROOT, "tmp", "logs", "task1")
SHOT_DIR = os.path.join(_ROOT, "screenshots")

CMDS = {
    "nasm": "nasm -f elf64 hello.s -o hello.o && ls -l hello.o",
    "ld": "ld hello.o -o hello && ls -l hello",
    "run": "./hello",
    "file": "file hello",
    "objdump": "objdump -Mintel -d hello.o",
    "xxd": "xxd -p -c 20 hello.o",
    "objcopy": "objcopy -O binary --only-section=.text hello.o hello.bin && wc -c < hello.bin",
    "xxd_bin": "xxd -p hello.bin",
    "readelf_r": "readelf -r hello.o",
    "objdump_exe": "objdump -Mintel -d hello",
}


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    os.makedirs(SHOT_DIR, exist_ok=True)

    # ---------- 1. 上传官方实验包 ----------
    s = SSH()
    s.put(LAB_ZIP, "/home/seed/Labsetup.zip")
    print("[upload] Labsetup.zip -> /home/seed/Labsetup.zip")

    # ---------- 2. 图形终端里真敲命令并截图 ----------
    lab = vmshot.Lab(maximize=True)
    try:
        # 截图 01：解压实验包，建立工作目录
        lab.run("clear")
        lab.run("mkdir -p ~/shellcode-lab && cd ~/shellcode-lab")
        lab.run("unzip -o ~/Labsetup.zip", settle=2.0)
        lab.run("mkdir -p task1 && ls -l", settle=1.0)
        p1 = lab.shot("task1/01-labsetup")

        # 截图 02：hello.s 源码
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task1 && cp ../Labsetup/hello.s .")
        lab.run("cat -n hello.s", settle=1.0)
        p2 = lab.shot("task1/02-hello-source")

        # 截图 03：编译 + 链接 + 运行
        lab.run("clear")
        lab.run("cd ~/shellcode-lab/task1")
        lab.run("nasm -f elf64 hello.s -o hello.o", settle=1.2)
        lab.run("ld hello.o -o hello", settle=1.2)
        lab.run("./hello", settle=1.2)
        p3 = lab.shot("task1/03-compile-link-run")

        # 截图 04：反汇编取机器码
        lab.run("clear")
        lab.run("objdump -Mintel -d hello.o", settle=1.5)
        p4 = lab.shot("task1/04-objdump")

        # 截图 05：xxd 查看对象文件十六进制内容
        #   xxd 全文 44 行，一屏放不下；先缩小两档字号再截前 30 行，截完恢复字号。
        lab.run("clear")
        lab.zoom(2)
        lab.run("xxd -p -c 20 hello.o | head -30", settle=1.5)
        p5 = lab.shot("task1/05-xxd")
        lab.zoom(-2)

        # 截图 06：用 objcopy 只取 .text 段，得到纯机器码
        lab.run("clear")
        lab.run("objcopy -O binary --only-section=.text hello.o hello.bin", settle=1.0)
        lab.run("wc -c < hello.bin", settle=0.8)
        lab.run("xxd -p hello.bin", settle=1.0)
        p6 = lab.shot("task1/06-shellcode-extract")

        # 截图 07：重定位信息 + 链接后真实地址（分析用）
        lab.run("clear")
        lab.run("readelf -r hello.o", settle=1.2)
        lab.run("objdump -Mintel -d hello | head -20", settle=1.5)
        p7 = lab.shot("task1/07-relocation")
    finally:
        lab.close()

    print("[shots]", p1, p2, p3, p4, p5, p6, p7, sep="\n  ")

    # ---------- 3. 纯文本原始输出留档 ----------
    raw = {}
    for key, cmd in CMDS.items():
        rc, out, err = s.run("cd ~/shellcode-lab/task1 && " + cmd)
        raw[key] = {"cmd": cmd, "rc": rc, "stdout": out, "stderr": err}
        print("=" * 60)
        print("$ %s    (rc=%s)" % (cmd, rc))
        print(out.rstrip())
        if err.strip():
            print("[stderr]", err.rstrip())
    with open(os.path.join(LOG_DIR, "raw.json"), "w", encoding="utf-8") as fh:
        json.dump(raw, fh, ensure_ascii=False, indent=2)
    with open(os.path.join(LOG_DIR, "raw.txt"), "w", encoding="utf-8") as fh:
        for key, item in raw.items():
            fh.write("$ %s\n[rc=%s]\n%s" % (item["cmd"], item["rc"], item["stdout"]))
            if item["stderr"].strip():
                fh.write("\n[stderr]\n" + item["stderr"])
            fh.write("\n" + "-" * 60 + "\n")
    print("[logs]", LOG_DIR)
    s.close()


if __name__ == "__main__":
    main()
