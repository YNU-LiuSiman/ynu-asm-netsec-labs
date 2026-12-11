# 汇编语言 + 网络攻防 + 无线网络安全 + 信息安全学实验报告（工作区说明）

本仓库是一个 Windows 工作区，里面装着**四门课的实验作业**（交付 Word / Markdown + 实测截图 + 可复用脚本）：

| 课程 | 作业 | 内容 | 交付物 |
|------|------|------|--------|
| 汇编语言 | 期中作业 | SEED 2.0 Shellcode 开发实验 Task 1 / 2.a–2.d / 3.a–3.b | [`Shellcode开发实验_实验报告.docx`](task/汇编语言/Shellcode开发实验_实验报告.docx)（29 页）+ [`《汇编语言》期中汇报_Shellcode开发实验_廖川缘.pptx`](task/汇编语言/《汇编语言》期中汇报_Shellcode开发实验_廖川缘.pptx)（13 页） |
| 汇编语言 | 实验一～四 | Windows 内联汇编 / C 语言调试与逆向分析 / Linux AT&T 内联汇编 / ARM 内联汇编 | [`《汇编语言实验》报告_20241120161_廖川缘.docx`](task/汇编语言/《汇编语言实验》报告_20241120161_廖川缘.docx) |
| 网络攻击与防御实验 | 实验一～五 | 环境变量与 Set-UID / XSS / SQL 注入 / 防火墙 / VPN 隧道 | `task/顺便完成网络攻防的作业/《网络攻击与防御实验》报告_02+30+20241120161.docx`（84 页）+ 5 个分册 + [`期末复现速查手册.md`](task/顺便完成网络攻防的作业/期末复现速查手册.md) |
| 无线网络安全 | 实验一～四 | 无线基础设备与 802.11 Beacon / 无线明文嗅探分析 / Snort IDS 防御实践 / WPA2-PSK 四次握手与 WPA3-SAE 协议分析 | `task/顺便完成无线网络空间安全的作业/` 下 4 份 `.docx` 报告 |
| 信息安全学 | 靶机渗透测试 | VirtualBox NatNetwork 组网 / Nmap 扫描 / Gobuster / SMB 匿名共享 / WordPress 后台与提权验证 / 加固方案 | [`《信息安全学》Lazysysadmin靶机渗透测试与安全评估报告_20241120161_廖川缘.docx`](task/顺便完成信息安全学的渗透测试/《信息安全学》Lazysysadmin靶机渗透测试与安全评估报告_20241120161_廖川缘.docx)（13 页）+ [`.md` 版](task/顺便完成信息安全学的渗透测试/《信息安全学》Lazysysadmin靶机渗透测试与安全评估报告_20241120161_廖川缘.md) |

> **接手请先读 [`docs/交接文档.md`](docs/交接文档.md)**：两门课的全貌、环境、重建/重拍流程、
> 踩过的坑、自检基线与待确认事项都在里面。

## 目录说明

| 路径 | 说明 |
|------|------|
| `AGENT.md` | 工作区约定与协作规则（AI 维护） |
| `docs/` | 文档体系：交接文档、各实验过程记录、数据、手册存档 |
| `script/` | 可复用脚本：SSH、真实截图、报告生成、自写源码（含 `asm_lab_sources/` 与 `build_asm_lab_doc.py`） |
| `screenshots/` | 实验截图（`task1~3` 汇编期中 / `ppt_cropped` PPT 裁剪截图 / `ppt_excalidraw` 手绘白板图 / `asm_lab` 汇编实验一～四 / `netsec1~5` 网络攻防 / `wireless` 无线网络安全 / `pentest_v2` 信息安全学渗透测试） |
| `task/` | 四门课终稿交付物与模板：`汇编语言`（两份 Word + 期中汇报 PPT）、`顺便完成网络攻防的作业`、`顺便完成无线网络空间安全的作业`、`顺便完成信息安全学的渗透测试` |
| `tmp/` | 依赖与临时文件（**不入库但重要**，勿清空） |

## 实验环境

- SEED Ubuntu 20.04 虚拟机（`ssh -p 2222 seed@127.0.0.1`，密码见 `docs/local/sensitive.md`）
- Kali Linux 2026.2 + Lazysysadmin 靶机（VirtualBox `NatNetwork` `10.0.2.0/24`，Kali `ssh -p 2223 kali@127.0.0.1`）
- 工具链：nasm 2.14.02、gcc 9.3.0、ld、objdump、gdb 9.2、xxd、python3.8
- 截图：VM 内 `gnome-screenshot`（抓 :0 桌面）+ `xdotool`（真键盘输入），由 `script/vmshot.py` 封装
- 报告生成：`D:\Users\LCY\anaconda3\python.exe`（python-docx）；SSH/截图：`C:\Program Files\Python310\python.exe`

## 来源

- SEED 实验主页：<https://seedsecuritylabs.org/chinese/labs/Software/Shellcode/>
- SEED 全部实验（网络攻防来源）：<https://seedsecuritylabs.org/Labs_20.04/>
