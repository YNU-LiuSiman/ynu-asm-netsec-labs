# 文档索引（docs/INDEX.md）

> **每次对话开始前先读这里，再按需读具体文档。**

| 文档 | 内容 | 何时读 |
|------|------|--------|
| [00-任务与进度.md](00-任务与进度.md) | 作业要求、实验任务拆解、进度勾选 | 每次开工前 |
| [01-环境与工具.md](01-环境与工具.md) | SEED VM 信息、连接方式、编译调试工具链 | 需要跑实验前 |
| [02-实验过程记录.md](02-实验过程记录.md) | 每个 Task 的操作步骤、原始命令输出、截图索引 | 记录/核对实验时 |
| [03-实验结果与数据.md](03-实验结果与数据.md) | 机器码、生成的 shellcode 十六进制、实测输出 | 写报告/幻灯片时 |
| [04-笔记与坑.md](04-笔记与坑.md) | 踩过的坑、A/B 测试结论、经验 | 遇到问题时 |
| [05-截图与文档方案.md](05-截图与文档方案.md) | 截图怎么做（VM 内真截 + xdotool）、Word 报告怎么生成 | 要截图 / 要出文档时 |

## 快速事实

- 工作区根目录：`汇编期中作业和汇报/`（Windows）
- 实验官网：https://seedsecuritylabs.org/chinese/labs/Software/Shellcode/
- 实验手册（中文）：https://seedsecuritylabs.org/Labs_20.04/Files_cn/Shellcode_cn.pdf
- 实验手册（英文，可完整抽取文字）：https://seedsecuritylabs.org/Labs_20.04/Files/Shellcode/Shellcode.pdf
- 实验环境：SEED Ubuntu 20.04 VM，`ssh -p 2222 seed@127.0.0.1`
- 最终交付：`Shellcode开发实验_实验报告.docx`（**Word 文档**，截图内嵌）

## 当前状态

> 2026-11-17：交付物确定为 Word 文档（不再做 PPT）。截图方案已实测跑通
> （VM 内 `gnome-screenshot` 抓 :0，`xdotool` 真键盘输入，`script/vmshot.py` 封装）。
> **Task 1（编写汇编代码）已完成**：7 张真实截图在 `screenshots/task1/`，
> 报告骨架与 Task 1 章节已生成到 `输出/Shellcode开发实验_实验报告.docx`。
> 下一步：Task 2（方法一）～ Task 3（方法二），等用户指令。

## 变更记录

| 日期 | 变更 |
|------|------|
| 2026-09-19 | 建立文档体系：INDEX、任务与进度、环境与工具、实验过程记录、实验结果与数据、笔记与坑 |
| 2026-11-17 | 新增 05-截图与文档方案.md；交付物由 PPT 改为 Word 文档 |
| 2026-11-17 | Task 1 完成：7 张真实截图 + 原始输出 + Word 报告（Task 1 章节） |
