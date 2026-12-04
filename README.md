# 汇编课 Shellcode 报告 + 网络攻防实验报告（工作区说明）

本仓库是一个 Windows 工作区，里面装着**两门课**的作业（都已完成，交付 Word）：

| 课程 | 内容 | 交付物 |
|------|------|--------|
| 汇编语言（期中） | SEED 2.0 Shellcode 开发实验 Task 1 / 2.a–2.d / 3.a–3.b | `输出/Shellcode开发实验_实验报告.docx`（29 页） |
| 网络攻击与防御实验 | 环境变量与 Set-UID / XSS / SQL 注入 / 防火墙 / VPN 隧道 | `task/顺便完成网络攻防的作业/《网络攻击与防御实验》报告_02+30+20241120161.docx`（84 页）+ 5 个分册 |

> **接手请先读 [`docs/交接文档.md`](docs/交接文档.md)**：两门课的全貌、环境、重建/重拍流程、
> 踩过的坑、自检基线与待确认事项都在里面。

## 目录说明

| 路径 | 说明 |
|------|------|
| `AGENT.md` | 工作区约定与协作规则（AI 维护） |
| `docs/` | 文档体系：交接文档、各实验过程记录、数据、手册存档 |
| `script/` | 可复用脚本：SSH、真实截图、报告生成、自写源码 |
| `screenshots/` | 实验截图（`task1~3` 汇编课 / `netsec1~5` 网络攻防） |
| `task/` | 老师模板 + 网络攻防六份报告 |
| `输出/` | 汇编课报告 |
| `tmp/` | 依赖与临时文件（**不入库但重要**，勿清空） |

## 实验环境

- SEED Ubuntu 20.04 虚拟机（`ssh -p 2222 seed@127.0.0.1`，密码见 `docs/local/sensitive.md`）
- 工具链：nasm 2.14.02、gcc 9.3.0、ld、objdump、gdb 9.2、xxd、python3.8
- 截图：VM 内 `gnome-screenshot`（抓 :0 桌面）+ `xdotool`（真键盘输入），由 `script/vmshot.py` 封装
- 报告生成：`D:\Users\LCY\anaconda3\python.exe`（python-docx）；SSH/截图：`C:\Program Files\Python310\python.exe`

## 来源

- SEED 实验主页：<https://seedsecuritylabs.org/chinese/labs/Software/Shellcode/>
- SEED 全部实验（网络攻防来源）：<https://seedsecuritylabs.org/Labs_20.04/>
