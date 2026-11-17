# SEED Shellcode 开发实验 —— 期中作业

本仓库是《汇编语言》期中作业的工作区，内容为 **SEED 2.0 Shellcode 开发实验**
的完成过程、原始数据留存与最终实验报告。

## 交付物

- `Shellcode开发实验_实验报告.docx` —— **Word 文档**，包含背景知识、实验过程、
  实验截图（内嵌正文）、实验分析、实验结论

## 目录说明

| 路径 | 说明 |
|------|------|
| `AGENT.md` | 工作区约定与协作规则（AI 维护） |
| `docs/` | 过程文档：任务理解、环境、实验记录、结果数据、笔记、截图与文档方案 |
| `script/` | 可复用的脚本（`seed_sh.py` 连接虚拟机、`vmshot.py` 真实截图） |
| `screenshots/` | 实验截图（最终嵌入 Word 报告） |
| `assets/` | 其他素材 |
| `tmp/` | 临时文件（不入库） |

## 实验环境

- SEED Ubuntu 20.04 虚拟机（`ssh -p 2222 seed@127.0.0.1`）
- 工具链：nasm 2.14.02、gcc 9.3.0、ld、objdump、gdb 9.2、xxd、python3.8
- 截图：VM 内 `gnome-screenshot`（抓 :0 桌面）+ `xdotool`（真键盘输入），
  由 `script/vmshot.py` 封装

## 来源

- 实验主页：https://seedsecuritylabs.org/chinese/labs/Software/Shellcode/
- 实验手册：SEED Labs – Shellcode Development Lab（杜文亮）
