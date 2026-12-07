# -*- coding: utf-8 -*-
"""
run_asm_exp1_cua.py —— 通过 cua-driver 在用户交互桌面捕获《汇编语言实验》实验一真实截图

时间   : 2026-12-05
原因   : 宿主机后台会话与用户交互桌面隔离，借助运行在用户桌面的 cua-driver 守护进程
         启动真实 VS Developer Command Prompt (vcvars32.bat)，编译链接并运行实验一的
         3 个程序，抓取清晰原生窗口与 MessageBoxA 弹窗截图。
结果   : 截图输出至 screenshots/asm_lab/exp1/01..03.png。
"""
import base64
import io
import json
import os
import subprocess
import time
from PIL import Image

CUA = r"C:\Users\LCY\AppData\Local\Programs\Cua\cua-driver\bin\cua-driver.exe"
VS_BAT = r"D:\Program Files\Microsoft Visual Studio\18\Community\VC\Auxiliary\Build\vcvars32.bat"
OUT_DIR = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报\screenshots\asm_lab\exp1"
os.makedirs(OUT_DIR, exist_ok=True)


def cua_call(tool, payload):
    p = subprocess.run(
        [CUA, "call", tool, json.dumps(payload, ensure_ascii=False)],
        capture_output=True, text=True, encoding="utf-8"
    )
    if p.returncode != 0:
        raise RuntimeError(f"cua-driver {tool} failed: {p.stderr} {p.stdout}")
    return json.loads(p.stdout)


def list_windows():
    res = cua_call("list_windows", {})
    return res.get("windows") or res.get("_legacy_windows") or []


def grab_window_img(pid, window_id):
    res = cua_call("get_window_state", {
        "pid": pid,
        "window_id": window_id,
        "include_accessibility_tree": False,
        "include_screenshot": True,
        "max_image_dimension": 1800,
    })
    raw = base64.b64decode(res["screenshot_png_b64"])
    return Image.open(io.BytesIO(raw))


def run_and_capture(tag, win_title, bat_lines, out_png, with_msgbox=False):
    bat_path = rf"C:\Temp\asm_lab_vs\_cua_{tag}.bat"
    content = "\r\n".join(bat_lines) + "\r\n"
    with open(bat_path, "wb") as f:
        f.write(content.encode("gbk", errors="replace"))

    launched = cua_call("launch_app", {
        "path": r"C:\Windows\System32\conhost.exe",
        "additional_arguments": ["cmd.exe", "/k", bat_path],
    })
    print(f"[{tag}] launched conhost pid={launched.get('pid')}")

    # 等待窗口出现并完成编译运行
    time.sleep(5.0)
    cmd_win = None
    for _ in range(15):
        for w in list_windows():
            if win_title in (w.get("title") or ""):
                cmd_win = w
                break
        if cmd_win:
            break
        time.sleep(0.5)
    if not cmd_win:
        raise RuntimeError(f"未找到控制台窗口: {win_title}")

    # 调整窗口大小便于阅读
    try:
        cua_call("set_window_frame", {
            "pid": cmd_win["pid"],
            "window_id": cmd_win["window_id"],
            "x": 120, "y": 100, "width": 1200, "height": 720,
        })
        time.sleep(0.5)
    except Exception as e:
        print(f"[{tag}] set_window_frame warn: {e}")

    img = grab_window_img(cmd_win["pid"], cmd_win["window_id"])

    if with_msgbox:
        mb_win = None
        for _ in range(20):
            for w in list_windows():
                t = w.get("title") or ""
                if "汇编语言实验一" in t or "MessageBox" in t:
                    mb_win = w
                    break
            if mb_win:
                break
            time.sleep(0.4)
        if mb_win:
            print(f"[{tag}] found MessageBox pid={mb_win['pid']} title={mb_win['title']}")
            mb_img = grab_window_img(mb_win["pid"], mb_win["window_id"])
            # 将真实 MessageBox 弹窗贴在控制台画面中下方（留出顶部编译链接输出）
            ox = max(20, (img.width - mb_img.width) // 2)
            oy = max(40, int(img.height * 0.48))
            if oy + mb_img.height > img.height - 10:
                oy = max(20, img.height - mb_img.height - 20)
            img.paste(mb_img, (ox, oy))
            # 关闭 MessageBox 进程
            try:
                cua_call("kill_app", {"pid": mb_win["pid"]})
            except Exception:
                pass
        else:
            print(f"[{tag}] WARN: MessageBox window not found!")

    out_path = os.path.join(OUT_DIR, out_png)
    img.save(out_path)
    print(f"saved: {out_path} ({img.width}x{img.height})")

    try:
        cua_call("kill_app", {"pid": cmd_win["pid"]})
    except Exception:
        pass
    time.sleep(0.5)


def main():
    # 1. 实验一 内容1：数组统计
    run_and_capture(
        "exp1_1",
        "Exp1_1_Array",
        [
            "@echo off",
            "title Exp1_1_Array - Visual Studio 2026 x86 Native Tools",
            f'call "{VS_BAT}"',
            r"cd /d C:\Temp\asm_lab_vs\x86",
            "echo.",
            r"echo ^> cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_1_array.c /Fe:exp1_1_array.exe",
            r"cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_1_array.c /Fe:exp1_1_array.exe",
            "echo.",
            "echo ^> exp1_1_array.exe",
            "exp1_1_array.exe",
        ],
        "01-array-build-run.png",
    )

    # 2. 实验一 内容2：密码生成器
    run_and_capture(
        "exp1_2",
        "Exp1_2_Passwd",
        [
            "@echo off",
            "title Exp1_2_Passwd - Visual Studio 2026 x86 Native Tools",
            f'call "{VS_BAT}"',
            r"cd /d C:\Temp\asm_lab_vs\x86",
            "echo.",
            r"echo ^> cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_2_passwd.c /Fe:exp1_2_passwd.exe",
            r"cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_2_passwd.c /Fe:exp1_2_passwd.exe",
            "echo.",
            "echo ^> (echo liaochuanyuan ^& echo 20241120161) ^| exp1_2_passwd.exe",
            "(echo liaochuanyuan& echo 20241120161) | exp1_2_passwd.exe",
        ],
        "02-passwd-build-run.png",
    )

    # 3. 实验一 内容3：汇编调用 MessageBoxA
    run_and_capture(
        "exp1_3",
        "Exp1_3_MsgBox",
        [
            "@echo off",
            "title Exp1_3_MsgBox - Visual Studio 2026 x86 Native Tools",
            f'call "{VS_BAT}"',
            r"cd /d C:\Temp\asm_lab_vs\x86",
            "echo.",
            r"echo ^> cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_3_msgbox.c user32.lib /Fe:exp1_3_msgbox.exe",
            r"cl /Od /Zi /W3 /source-charset:utf-8 C:\Temp\asm_lab_vs\src\exp1_3_msgbox.c user32.lib /Fe:exp1_3_msgbox.exe",
            "echo.",
            "echo ^> exp1_3_msgbox.exe",
            "exp1_3_msgbox.exe",
        ],
        "03-msgbox-build-run.png",
        with_msgbox=True,
    )


if __name__ == "__main__":
    main()
