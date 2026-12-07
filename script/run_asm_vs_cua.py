# -*- coding: utf-8 -*-
"""
run_asm_vs_cua.py —— 通过 cua-driver 直接操控 Visual Studio 2026 IDE 完成实验一、二真实截图

时间   : 2026-12-05
原因   : 按 docs/汇编语言实验.docx 硬性要求，全部截图需在 Visual Studio 编译器/调试器中进行，
         执行结果截图需包含编译链接成功的操作步骤。通过 cua-driver 启动各单项目解决方案
         （锁定 x86 / x64 平台、/Od 禁止优化），在 VS 2026 内执行生成、运行与反汇编调试并截屏。
结果   : 输出实验一 3 张截图至 screenshots/asm_lab/exp1/，实验二 4 张反汇编截图至
         screenshots/asm_lab/exp2/。
"""
import base64
import json
import os
import subprocess
import sys
import time

CUA = r"C:\Users\LCY\AppData\Local\Programs\Cua\cua-driver\bin\cua-driver.exe"
DEVENV = r"D:\Program Files\Microsoft Visual Studio\18\Community\Common7\IDE\devenv.exe"
ROOT_VS = r"C:\Temp\asm_lab_vs"
SHOT_ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报\screenshots\asm_lab"


def cua(tool, payload):
    p = subprocess.run(
        [CUA, "call", tool, json.dumps(payload, ensure_ascii=False)],
        capture_output=True, text=True, encoding="utf-8",
    )
    if p.returncode != 0:
        raise RuntimeError(f"cua {tool} failed: {p.stderr} {p.stdout}")
    return json.loads(p.stdout)


def list_wins():
    r = cua("list_windows", {})
    return r.get("windows") or r.get("_legacy_windows") or []


def save_desktop(out_path):
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    ds = cua("get_desktop_state", {"max_image_dimension": 1920})
    b64 = ds.get("screenshot_png_b64") or ds.get("image_png_b64")
    if not b64:
        raise RuntimeError(f"desktop_state missing screenshot: {list(ds.keys())}")
    with open(out_path, "wb") as f:
        f.write(base64.b64decode(b64))
    print(f"saved: {out_path} ({os.path.getsize(out_path)} B)")


def launch_vs_solution(sln_file, src_file, title_keyword):
    sln_path = os.path.join(ROOT_VS, sln_file)
    src_path = os.path.join(ROOT_VS, "src", src_file)
    before = {w["window_id"] for w in list_wins() if (w.get("app_name") or "").lower() == "devenv.exe"}
    cua("launch_app", {"path": DEVENV, "additional_arguments": [sln_path, src_path]})
    vs_win = None
    for _ in range(35):
        time.sleep(1.0)
        for w in list_wins():
            if (w.get("app_name") or "").lower() == "devenv.exe" and w["window_id"] not in before:
                t = w.get("title") or ""
                if title_keyword in t or src_file in t:
                    vs_win = w
                    break
        if vs_win:
            break
    if not vs_win:
        raise RuntimeError(f"VS window for {sln_file} did not appear")
    pid, wid = vs_win["pid"], vs_win["window_id"]
    cua("bring_to_front", {"pid": pid, "window_id": wid})
    time.sleep(4.5)
    cua("bring_to_front", {"pid": pid, "window_id": wid})
    time.sleep(0.5)
    return pid, wid


def rebuild_in_vs(pid, wid):
    """通过 VS 顶部菜单 生成(B) -> 重新生成解决方案(R) 触发编译链接并显示底部输出窗格。"""
    cua("bring_to_front", {"pid": pid, "window_id": wid})
    time.sleep(0.4)
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["alt", "b"], "delivery_mode": "foreground"})
    time.sleep(0.6)
    cua("press_key", {"pid": pid, "window_id": wid, "key": "r", "delivery_mode": "foreground"})
    time.sleep(4.5)


def close_vs(pid, wid):
    try:
        cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["alt", "f4"], "delivery_mode": "foreground"})
        time.sleep(1.5)
    except Exception:
        pass


def close_consoles(keyword):
    for w in list_wins():
        t = w.get("title") or ""
        if (keyword in t or "调试控制台" in t or "Debug Console" in t) and (w.get("app_name") or "").lower() != "devenv.exe":
            try:
                cua("hotkey", {"pid": w["pid"], "window_id": w["window_id"], "keys": ["alt", "f4"], "delivery_mode": "foreground"})
                time.sleep(0.5)
            except Exception:
                pass


def run_exp1_fix():
    out_dir = os.path.join(SHOT_ROOT, "exp1")

    # 1. Exp1_1_Array（确保 VS 在前台，底部显示编译链接成功 + 前台调试控制台显示结果）
    pid, wid = launch_vs_solution("Sln_Exp1_1_x86.sln", "exp1_1_array.c", "Sln_Exp1_1_x86")
    rebuild_in_vs(pid, wid)
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["ctrl", "f5"], "delivery_mode": "foreground"})
    time.sleep(3.0)
    save_desktop(os.path.join(out_dir, "01-array-build-run.png"))
    close_consoles("Exp1_1_Array")
    close_vs(pid, wid)

    # 3. Exp1_3_MsgBox（确保 MessageBoxA 弹窗置顶，同屏显示 VS 编译成功 + 控制台 + 弹窗）
    pid, wid = launch_vs_solution("Sln_Exp1_3_x86.sln", "exp1_3_msgbox.c", "Sln_Exp1_3_x86")
    rebuild_in_vs(pid, wid)
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["ctrl", "f5"], "delivery_mode": "foreground"})
    time.sleep(3.0)
    mb_win = None
    for _ in range(15):
        for w in list_wins():
            if "汇编语言实验一" in (w.get("title") or ""):
                mb_win = w
                break
        if mb_win:
            break
        time.sleep(0.4)
    if mb_win:
        cua("bring_to_front", {"pid": mb_win["pid"], "window_id": mb_win["window_id"]})
        time.sleep(0.8)
    save_desktop(os.path.join(out_dir, "03-msgbox-build-run.png"))
    if mb_win:
        try:
            cua("press_key", {"pid": mb_win["pid"], "window_id": mb_win["window_id"], "key": "return", "delivery_mode": "foreground"})
            time.sleep(0.6)
        except Exception:
            pass
    close_consoles("Exp1_3_MsgBox")
    close_vs(pid, wid)


def run_exp2():
    out_dir = os.path.join(SHOT_ROOT, "exp2")

    # 1. Exp2_1_Ctrl (if / switch / for 反汇编窗口)
    pid, wid = launch_vs_solution("Sln_Exp2_1_x86.sln", "exp2_1_ctrl.c", "Sln_Exp2_1_x86")
    rebuild_in_vs(pid, wid)
    cua("press_key", {"pid": pid, "window_id": wid, "key": "f10", "delivery_mode": "foreground"})
    time.sleep(4.5)
    cua("bring_to_front", {"pid": pid, "window_id": wid})
    time.sleep(0.4)
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["ctrl", "alt", "d"], "delivery_mode": "foreground"})
    time.sleep(2.5)
    save_desktop(os.path.join(out_dir, "01-ctrl-if-disasm.png"))
    # 向下翻页两次以显示 switch 跳表与 for 循环反汇编
    cua("press_key", {"pid": pid, "window_id": wid, "key": "pagedown", "delivery_mode": "foreground"})
    time.sleep(0.8)
    save_desktop(os.path.join(out_dir, "02-ctrl-switch-for-disasm.png"))
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["shift", "f5"], "delivery_mode": "foreground"})
    time.sleep(1.5)
    close_vs(pid, wid)

    # 2. Exp2_2_Call (Win32 / x86 反汇编窗口)
    pid, wid = launch_vs_solution("Sln_Exp2_2_x86.sln", "exp2_2_call.c", "Sln_Exp2_2_x86")
    rebuild_in_vs(pid, wid)
    cua("press_key", {"pid": pid, "window_id": wid, "key": "f10", "delivery_mode": "foreground"})
    time.sleep(4.5)
    cua("bring_to_front", {"pid": pid, "window_id": wid})
    time.sleep(0.4)
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["ctrl", "alt", "d"], "delivery_mode": "foreground"})
    time.sleep(2.5)
    save_desktop(os.path.join(out_dir, "03-call-x86-disasm.png"))
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["shift", "f5"], "delivery_mode": "foreground"})
    time.sleep(1.5)
    close_vs(pid, wid)

    # 3. Exp2_2_Call (x64 反汇编窗口)
    pid, wid = launch_vs_solution("Sln_Exp2_2_x64.sln", "exp2_2_call.c", "Sln_Exp2_2_x64")
    rebuild_in_vs(pid, wid)
    cua("press_key", {"pid": pid, "window_id": wid, "key": "f10", "delivery_mode": "foreground"})
    time.sleep(4.5)
    cua("bring_to_front", {"pid": pid, "window_id": wid})
    time.sleep(0.4)
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["ctrl", "alt", "d"], "delivery_mode": "foreground"})
    time.sleep(2.5)
    save_desktop(os.path.join(out_dir, "04-call-x64-disasm.png"))
    cua("hotkey", {"pid": pid, "window_id": wid, "keys": ["shift", "f5"], "delivery_mode": "foreground"})
    time.sleep(1.5)
    close_vs(pid, wid)


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "all"
    if mode in ("exp1_fix", "all"):
        run_exp1_fix()
    if mode in ("exp2", "all"):
        run_exp2()
