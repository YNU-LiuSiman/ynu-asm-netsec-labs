# 网络攻击与防御 · 实验一：环境变量与 Set-UID 程序

> 课程：《网络攻击与防御实验》（任课教师：王逍）
> 手册：SEED Environment Variable and Set-UID Program Lab（am64 / Ubuntu 20.04 版）
> 提交物：`task/顺便完成网络攻防的作业/实验1/02+30+20241120161.docx`
> （与实验二~五一样收进 `实验N/` 子目录；早前误放在 task 根目录，2026-11-24 已统一）

## 1. 课程要求（从模板中提取）

| 要求 | 内容 |
|------|------|
| 身份目录 | 在 seed 虚拟机中建立以**学号后三位**命名的目录（本学号 20241120161 → `161`），内含 `exp1`～`exp5` 五个子目录 |
| 截图 | 必须包含**日期**与**含学号路径**，覆盖全部操作过程；全部截图都看不出学号路径则报告最高 60 分 |
| 数据 | 攻击中使用的关键数据改为自己的学号 |
| 命名 | Word 文件名 `02+序号+学号`（3 段用 `+` 连接；序号 = 30，学号 20241120161） |
| 模板章节 | 实验预习（理论知识）→ 实验任务（环境介绍 + Task 1..n）→ 实验总结（收获 / 存在的问题） |

五个实验：① 环境变量与 Set-UID ② 跨站脚本攻击 ③ SQL 注入攻击 ④ 防火墙实验 ⑤ VPN 隧道实验。
本次完成的是**实验一**。

## 2. 身份与目录约定

- 身份目录：`/home/seed/161/exp1`（另有 exp2～exp5 空目录备用）
- 攻击关键数据统一带 161 后缀：
  - 环境变量 `SEED161`
  - 目标文件 `/etc/seed161_important`（root:root 0644）
  - 后门 `/tmp/sh161`
  - 测试用户 `student161`（Task 7 需要「另一个非 root 用户」）
  - 证据文件 `pwned_161.txt`

## 3. 执行脚本

| 脚本 | 作用 |
|------|------|
| `script/run_netsec_exp1.py a` | Task 1～4（环境变量基础、fork、execve、system） |
| `script/run_netsec_exp1.py b` | Task 5～6（Set-UID 继承、PATH 劫持） |
| `script/run_netsec_exp1.py c` | Task 7～9（LD_PRELOAD、system vs execve、能力泄漏） |
| `script/netsec_sources/` | 自写/改写的 10 个源文件（含恶意 `ls` 脚本） |
| `script/build_netsec_doc.py` | 按模板生成 Word 报告 |

截图：`screenshots/netsec1/01～18`（共 18 张，均含日期与 `~/161/exp1` 路径）。

## 4. 关键实验结果

| Task | 结论 |
|------|------|
| 1 | `printenv`/`env` 共 28 条环境变量；`export`/`unset` 为 bash 内建命令 |
| 2 | fork 子进程完整继承父进程环境；两文件 diff 仅 `_` 一行不同（bash 记录上一条命令），过滤后完全一致 |
| 3 | `execve(..., NULL)` → 0 行输出；`execve(..., environ)` → 28 行，说明**不会自动继承**，需显式传 |
| 4 | `system()` → 28 行，因为它经 `/bin/sh -c`，环境变量随 shell 传递 |
| 5 | Set-UID 程序继承 `PATH`、`SEED161`；`LD_LIBRARY_PATH` 被清除（计数 0） |
| 6 | PATH 劫持成功：恶意 `ls` 以 `euid=0(root)` 运行，写出 root 属主文件并生成后门 shell |
| 7 | 安全模式判定：场景 2/4 未命中；场景 1/3/5 命中（场景 5 属主本人运行不触发安全模式） |
| 8 | `system()` 版本被 `; rm` 注入删除 root 文件；`execve()` 版本同样输入只是把整串当文件名，失败 |
| 9 | 降权后 fd 3 仍可用：`echo "hacked by 161" >&3` 成功写入 `/etc/zzz` |

## 5. 踩过的坑

1. **xdotool 敲中文会掉字符**：终端里回显的中文 echo 有时缺字，故终端命令一律用 ASCII，中文只写在报告正文里。
2. **模板正文 run 的字体是 `-apple-system`**：这台机器没这个字体，LibreOffice/Word 替换后拉丁字母会变成希腊字母（`execve` → `εξεχωε`）。插入内容时必须显式指定 宋体 + Times New Roman。
3. **`/bin/sh` 指向 dash 会主动降权**，Task 6/8 的攻击需先 `sudo ln -sf /bin/zsh /bin/sh`，做完再恢复 dash。
4. **SEED 默认 PATH 末尾含 `.`**：`PATH=~/161/exp1:$PATH` 后 `ls` 会被当前目录的恶意 `ls` 劫持，连截图里的目录列举都受影响，故统一改用 `/bin/ls`。
5. **Task 9 写 fd**：zsh 下 `> /proc/self/fd/3` 会被拒绝，必须恢复 dash 后用 `>&3` 直接写描述符。
6. **模板空章节**：模板含五个实验的完整章节，只提交实验一时需要删掉实验二～五的空块，否则多出 5 页空白。
