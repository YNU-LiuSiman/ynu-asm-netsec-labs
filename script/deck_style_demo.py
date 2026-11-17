# -*- coding: utf-8 -*-
"""deck_style 自检/演示脚本：生成 tmp/_style_demo.pptx 供人工与自动核对。

用法:
    python script/deck_style_demo.py [输出路径]
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import deck_style as st  # noqa: E402


def main(out=None):
    here = os.path.dirname(os.path.abspath(__file__))
    root = os.path.dirname(here)
    out = out or os.path.join(root, "tmp", "_style_demo.pptx")
    d = st.new_deck()
    st.add_title_slide(d, "Shellcode 开发实验", subtitle="SEED 2.0 · 汇编语言期中作业",
                       author="姓名：____　学号：____", date="2026年11月",
                       meta_lines=["课程：汇编语言　指导教师：____"])
    st.add_toc_slide(d, [("01", "背景知识", "Shellcode 概念与两大挑战"),
                         ("02", "实验环境", "SEED VM 与工具链"),
                         ("03", "实验过程", "Task 1 ~ Task 3"),
                         ("04", "实验截图", "真实运行输出"),
                         ("05", "实验分析", "两种方法对比"),
                         ("06", "实验结论", "通用结论"),
                         ("07", "总结", "收获与改进")], columns=2)
    st.add_section_slide(d, "01", "背景知识", "什么是 Shellcode",
                         points=["代码注入与缓冲区溢出", "零字节问题", "两种取址方法"])
    st.add_content_slide(d, "什么是 Shellcode", [
        "Shellcode 是一段位置无关（PIC）的机器码，长度通常较短，被注入到目标进程后执行",
        ("典型场景", ["缓冲区溢出覆盖返回地址", "栈/堆上的代码注入", "CTF pwn 题"]),
        "名称来源：最早的 shellcode 用途是启动一个交互式 shell（execve(\"/bin/sh\")）",
    ], kicker="背景知识 · 1/5", note="核心目标：在被注入的位置独立运行，不依赖任何外部地址。")
    st.add_content_slide(d, "两栏测试", [
        "第一条内容" * 3, "第二条内容" * 3, "第三条内容" * 3,
        "第四条内容" * 3, "第五条内容" * 3, "第六条内容" * 3,
    ], columns=2, kicker="测试 · 2 栏")
    st.add_code_slide(d, "示例：execve 调用", """section .text
global _start
_start:
    xor  rdx, rdx      ; rdx = 0
    push rdx           ; 字符串结尾 0
    mov  rax, '/bin//sh'
    push rax
    mov  rdi, rsp      ; rdi = 字符串地址
    push rdx           ; argv[1] = 0
    push rdi           ; argv[0]
    mov  rsi, rsp      ; rsi = argv 地址
    xor  rax, rax
    mov  al, 59        ; execve
    syscall""", caption="Listing: another_sh64.s", bullets=[
        "push 的顺序是逆序，所以先压 argv[1] 再压 argv[0]",
        "xor/mov al 用于消除零字节",
    ], kicker="实验过程 · 方法二")
    st.add_code_slide(d, "终端输出", """$ nasm -f elf64 mysh_64.s -o mysh_64.o
$ ld mysh_64.o -o mysh_64
$ ./mysh_64
$ id
uid=1000(seed) gid=1000(seed)
$ exit""", terminal=True, kicker="实验截图")
    st.add_table_slide(d, "实验任务清单", ["任务", "内容", "要求"], [
        ["Task 1", "编写并汇编 hello.s，提取机器码", "理解 nasm/ld/objdump 流程"],
        ["Task 2.a", "读懂 mysh64.s，用 gdb 验证取址", "说明 jmp-call-pop 原理"],
        ["Task 2.b", "消除 mysh64.s 中的 0 字节", "逐条说明零字节如何消除"],
        ["Task 2.c", "执行 /bin/bash -c \"echo hello; ls -la\"", "argv 四元素"],
        ["Task 2.d", "传递环境变量 myenv64.s", "构造 envp 数组"],
        ["Task 3.a", "方法二实现复杂命令", "无零字节"],
        ["Task 3.b", "比较两种方法", "给出偏好与理由"],
    ], kicker="实验环境", col_widths=[1.1, 3.4, 2.6], note="所有任务都要求在 amd64/ARM64 上可运行。")
    st.add_image_slide(d, "截图占位测试", "screenshots/not_exist.png",
                       caption="图：某运行结果", bullets=["图注说明", "第二条"],
                       kicker="实验截图")
    st.add_thanks_slide(d, lines=["课程：《汇编语言》", "日期：2026年11月"])
    st.add_footer_on_all(d)
    p = st.save(d, out)
    print("saved:", p)
    st.inspect(d)
    return p


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else None)
