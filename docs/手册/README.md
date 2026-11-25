# SEED 实验手册（官方 PDF：中文版 + 英文版）

来源：SEED 官方站 <https://seedsecuritylabs.org/Labs_20.04/>（英文）与
SEED 中文站 <http://seed.gitlink.net/Labs_20.04/>（中文），下载时间 2026-11-25。
PDF 与 `Labsetup.zip` 都是官网原始文件，未做任何改动。

## 文件对照

| 实验 | 中文手册 | 英文手册 | 实验环境包 |
|------|----------|----------|-----------|
| 实验一 环境变量与 Set-UID | `pdf_cn/实验1_Environment_Variable_and_SetUID_中文.pdf` | `pdf/实验1_Environment_Variable_and_SetUID.pdf` | `labsetup/实验1_Labsetup.zip` |
| 实验二 跨站脚本 XSS | `pdf_cn/实验2_Web_XSS_Elgg_中文.pdf` | `pdf/实验2_Web_XSS_Elgg.pdf` | `labsetup/实验2_Labsetup.zip` |
| 实验三 SQL 注入 | `pdf_cn/实验3_Web_SQL_Injection_中文.pdf` | `pdf/实验3_Web_SQL_Injection.pdf` | `labsetup/实验3_Labsetup.zip` |
| 实验四 防火墙 | `pdf_cn/实验4_Firewall_中文.pdf` | `pdf/实验4_Firewall.pdf` | `labsetup/实验4_Labsetup.zip` |
| 实验五 VPN 隧道 | `pdf_cn/实验5_VPN_Tunnel_中文.pdf` | `pdf/实验5_VPN_Tunnel.pdf` | `labsetup/实验5_Labsetup.zip` |

官方页面（中文站把 PDF 放在 `/Labs_20.04/PDF/<实验>_cn.pdf`）：

* 环境变量与 Set-UID：<http://seed.gitlink.net/Labs_20.04/Software/Environment_Variable_and_SetUID/>
* 跨站脚本 XSS：<http://seed.gitlink.net/Labs_20.04/Web/Web_XSS_Elgg/>
* SQL 注入：<http://seed.gitlink.net/Labs_20.04/Web/Web_SQL_Injection/>
* 防火墙：<http://seed.gitlink.net/Labs_20.04/Networking/Firewall/>
* VPN 隧道：<http://seed.gitlink.net/Labs_20.04/Networking/VPN_Tunnel/>

## 与早期 txt 提取件的一致性

报告写作时用的是早期从**中文手册**提取的纯文本（`tmp/nsec/*.txt`）。
用 PyMuPDF 重新抽取刚下载的中文 PDF 逐字比对，结果如下（去掉所有空白后比较）：

| 实验 | 中文 PDF 字符数 | txt 字符数 | 相似度 | 任务号 |
|------|----------------|-----------|--------|--------|
| 实验二 XSS | 13830 | 13830 | **0.9978** | 1–7 一致 |
| 实验三 SQL 注入 | 8844 | 8844 | **0.9887** | 1–4 一致 |
| 实验四 防火墙 | 14468 | 14468 | **0.9921** | 1–5 一致 |
| 实验五 VPN 隧道 | 12199 | 12199 | **0.9834** | 1–9 一致 |
| 实验一 | 7661（中文） | 15924（英文原文） | 不适用 | 1–9 一致 |

结论：四个网络实验的 txt 就是官方中文手册的提取件（字符数完全相同、差异仅来自断行与连字），
实验一的 txt 用的是英文原文，与中文版内容对应。中文版与英文版的任务编号、子任务编号、
IP、域名、关键文件名、关键参数完全一致，**不存在内容冲突**。

## 附注

* 中文版的示例代码行号用圈码 ➀➁➂➃ 标注；早期 txt 抽取时被转成了 `À`/`Á`，
  报告里两处曾因此写成「第 À 行」，已修正为 ①②。
* 汇编课（Shellcode 开发）的手册不在本目录：`tmp/Shellcode_en.pdf`、`tmp/Shellcode_cn.pdf`。
* 比对脚本与原始结果在 `tmp/`（不进版本库）：`compare_manuals*.py`、`cn_vs_txt2.py`、
  `cn_vs_txt2.md`、`compare_report*.md`。
