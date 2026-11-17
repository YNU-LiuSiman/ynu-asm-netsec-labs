# -*- coding: utf-8 -*-
"""
vmshot.py —— SEED 虚拟机「真实终端截图」工具（供实验脚本复用）
================================================================

时间   : 2026-11-17
原因   : 宿主机侧 VBoxManage 截图被 E_ACCESSDENIED 挡住，无法直接抓虚拟机画面；
         而虚拟机内部本身有完整的 GNOME 桌面（:0），于是改为「在 VM 内部开真实终端、
         用 xdotool 真键盘输入命令、用 gnome-screenshot 抓真实画面」，再把 PNG 取回。
结果   : 已实测可用。截图里是货真价实的终端窗口（真实提示符、真实命令行回显、
         真实命令输出），不是渲染出来的假截图。

前置条件（已在 VM 内一次性装好）
--------------------------------
    sudo apt-get install -y xdotool        # 提供 XTest 键盘注入
    # 已有：gnome-terminal、gnome-screenshot、Xorg :0（seed 已登录图形会话）

用法
----
    import vmshot
    lab = vmshot.Lab()                 # 连接 VM，清桌面、开一个最大化终端
    lab.run("cd ~/shellcode-lab/task1")
    lab.run("nasm -f elf64 hello.s -o hello.o")
    lab.shot("01-nasm-hello")          # 存到 screenshots/01-nasm-hello.png
    lab.close()

注意
----
* 本模块只负责「怎么截图」，不含任何实验命令；
* 每张截图前建议先 ``clear``，保证画面只含本步骤内容；
* ``run()`` 的 ``settle`` 是执行后等待渲染的秒数，长命令自行加大。
"""
from __future__ import annotations

import os
import shlex
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
from seed_sh import SSH  # noqa: E402

# 图形会话的显示与授权文件（ssh 会话里 DISPLAY 为空，必须显式指定）
DISPLAY = os.environ.get("SEED_DISPLAY", ":0")
XAUTH = os.environ.get("SEED_XAUTHORITY", "/run/user/1000/gdm/Xauthority")
ENV = "DISPLAY=%s XAUTHORITY=%s" % (DISPLAY, XAUTH)


class Lab:
    # 终端可视行数（实测，1462x809 最大化窗口）：默认 21 行 x 77 列，
    # 每缩小一档字号 +4~5 行。截图前务必确认「命令行 + 输出行数 + 提示符」
    # 不超过当前可视行数，否则命令行会被顶出画面。
    ROWS = {0: 21, 1: 25, 2: 30, 3: 35}

    def __init__(self, fresh=True, maximize=True, zoom_out=0):
        self.s = SSH()
        self.png_dir = os.path.join(_ROOT, "screenshots")
        os.makedirs(self.png_dir, exist_ok=True)
        self._zoom = 0
        if fresh:
            self.open_terminal(maximize=maximize, zoom_out=zoom_out)
            self._zoom = zoom_out

    # ---------------- 基础执行 ----------------
    def vmsh(self, cmd, timeout=120):
        rc, out, err = self.s.run(cmd, timeout=timeout)
        return rc, (out or "").strip(), (err or "").strip()

    def env(self, cmd, timeout=120):
        return self.vmsh("%s %s" % (ENV, cmd), timeout=timeout)

    # ---------------- 终端窗口 ----------------
    def _window_id(self):
        rc, out, err = self.env("xdotool search --class --onlyvisible gnome-terminal | tail -1")
        return out.strip() if rc == 0 else ""

    def open_terminal(self, maximize=True, zoom_out=0):
        """清掉旧终端窗口，再开一个新的（避免旧窗口和右键菜单污染画面）。"""
        self.vmsh("killall gnome-terminal-server 2>/dev/null; sleep 1")
        self.vmsh("%s gnome-terminal >/dev/null 2>&1" % ENV)
        time.sleep(3.0)
        wid = self._window_id()
        if wid:
            self.env("xdotool windowactivate --sync %s" % shlex.quote(wid))
            time.sleep(0.4)
            if maximize:
                self.env("xdotool key --clearmodifiers super+Up")
                time.sleep(0.8)
            for _ in range(zoom_out):
                self.env("xdotool key --clearmodifiers ctrl+minus")
                time.sleep(0.15)
        return wid

    def type_text(self, text, delay=20):
        self.env("xdotool type --clearmodifiers --delay %d %s" % (delay, shlex.quote(text)))

    def key(self, keys):
        self.env("xdotool key --clearmodifiers %s" % keys)

    def zoom(self, steps):
        """steps>0 缩小字号（每步多显示若干行），steps<0 放大字号。"""
        combo = "ctrl+minus" if steps > 0 else "ctrl+plus"
        for _ in range(abs(steps)):
            self.key(combo)
            time.sleep(0.15)
        self._zoom += steps

    def zoom_to(self, level):
        """设置绝对字号档位：0=默认(21 行)、1=25 行、2=30 行、3=35 行。"""
        level = max(0, min(3, level))
        if level != self._zoom:
            self.zoom(level - self._zoom)
            time.sleep(0.4)
        return self.ROWS[level]

    def rows(self):
        return self.ROWS[self._zoom]

    def run(self, cmd, settle=0.9, delay=20):
        """像人一样把命令敲进终端并回车，等画面渲染完成。"""
        self.type_text(cmd, delay=delay)
        self.key("Return")
        time.sleep(settle)
        return cmd

    # ---------------- 截图 ----------------
    def shot(self, name, settle=0.5):
        """抓真实桌面画面并取回本地 screenshots/<name>.png。"""
        time.sleep(settle)
        remote = "/tmp/_labshot.png"
        rc, out, err = self.env("gnome-screenshot -f %s; echo RC=$?" % remote)
        if "RC=0" not in out:
            raise RuntimeError("gnome-screenshot 失败: %s %s" % (out, err))
        if not name.endswith(".png"):
            name += ".png"
        local = os.path.join(self.png_dir, name)
        os.makedirs(os.path.dirname(local), exist_ok=True)
        self.s.get(remote, local)
        self.vmsh("rm -f %s" % remote)
        return local

    # ---------------- 收尾 ----------------
    def close(self, kill_terminal=True):
        if kill_terminal:
            self.vmsh("killall gnome-terminal-server 2>/dev/null")
        self.s.close()


if __name__ == "__main__":
    # 自检：开终端 -> 敲两条无害命令 -> 截图 -> 关闭
    out = os.path.join(_ROOT, "tmp")
    os.makedirs(out, exist_ok=True)
    lab = Lab(maximize=True)
    lab.run("clear")
    lab.run('echo "vmshot self-test"; uname -a; nasm -v')
    p = lab.shot(os.path.join(out, "_vmshot_selftest"))
    print("saved:", p)
    lab.close()
