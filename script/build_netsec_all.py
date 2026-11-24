# -*- coding: utf-8 -*-
"""build_netsec_all.py —— 把实验一~五合并成一份完整报告

以课程模板为底稿（模板本身含五个实验章节），依次填入五个实验的
预习 / 实验任务 / 总结，输出单一 docx。

输出：task/顺便完成网络攻防的作业/《网络攻击与防御实验》报告_02+30+20241120161.docx
"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)

import netsec_common as nc  # noqa: E402
import build_netsec_doc as m1  # noqa: E402
import build_netsec_exp2 as m2  # noqa: E402
import build_netsec_exp3 as m3  # noqa: E402
import build_netsec_exp4 as m4  # noqa: E402
import build_netsec_exp5 as m5  # noqa: E402

SHOTS = os.path.join(nc._ROOT, "screenshots")

LABS = [
    dict(no=1, table=1, shot_dir=os.path.join(SHOTS, "netsec1"),
         name="实验1  Environment Variable and Set-UID Program Lab",
         theory=m1.THEORY, env=m1.ENV_INTRO, tasks=m1.TASKS,
         gains=m1.GAINS, probs=m1.PROBLEMS),
    dict(no=2, table=2, shot_dir=os.path.join(SHOTS, "netsec2"),
         name="实验2 跨站脚本攻击",
         theory=m2.THEORY, env=m2.ENV_INTRO, tasks=m2.TASKS,
         gains=m2.GAINS, probs=m2.PROBLEMS),
    dict(no=3, table=3, shot_dir=os.path.join(SHOTS, "netsec3"),
         name="实验3 SQL注入攻击",
         theory=m3.THEORY, env=m3.ENV_INTRO, tasks=m3.TASKS,
         gains=m3.GAINS, probs=m3.PROBLEMS),
    dict(no=4, table=4, shot_dir=os.path.join(SHOTS, "netsec4"),
         name="实验4防火墙实验",
         theory=m4.THEORY, env=m4.ENV_INTRO, tasks=m4.TASKS,
         gains=m4.GAINS, probs=m4.PROBLEMS),
    dict(no=5, table=5, shot_dir=os.path.join(SHOTS, "netsec5"),
         name="实验5 VPN隧道实验",
         theory=m5.THEORY, env=m5.ENV_INTRO, tasks=m5.TASKS,
         gains=m5.GAINS, probs=m5.PROBLEMS),
]

OUT_NAME = "《网络攻击与防御实验》报告_02+30+20241120161.docx"


def main():
    out = os.path.join(nc.TASK_DIR, OUT_NAME)
    nc.build_all_report(LABS, out)
    return out


if __name__ == "__main__":
    main()
