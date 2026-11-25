# -*- coding: utf-8 -*-
"""
run_netsec_exp2.py —— 网络攻击与防御实验二（XSS + CSP）截图
============================================================

时间   : 2026-11-24
原因   : 老师要求每张截图都能查到日期与含学号后三位 161 的路径。浏览器截图本身看不到
         路径，因此按老师建议的做法：把 Firefox 放在上面、把终端窗口压在下面，
         底部的终端条里始终显示 ``[日期] seed@VM:~/161/exp2$`` 以及本步的 curl 证据。
结果   : screenshots/netsec2/ 下 11 张截图（6 张 XSS + 5 张 CSP）。

分阶段执行
----------
    python script/run_netsec_exp2.py up    # 起 elgg(10.9.0.5) + mysql(10.9.0.6)
    python script/run_netsec_exp2.py csp   # 任务 7 的 5 张（csp-0x-*.png）
    python script/run_netsec_exp2.py xss   # 任务 1~3 的 3 张
    python script/run_netsec_exp2.py worm  # 任务 4~6 的 3 张

布局
----
    屏幕 1088x624：Firefox 占 y=0..420，终端窗口占 y≈447..624（底部 9 行左右）。
"""
from __future__ import annotations

import os
import shlex
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

import vmshot  # noqa: E402
from seed_sh import SSH  # noqa: E402

EXP = "/home/seed/161/exp2"
SRC = os.path.join(_HERE, "netsec_sources")
ELGG = "elgg-10.9.0.5"
MYSQL = "mysql-10.9.0.6"

FF_H = 420          # Firefox 窗口高度（可由 arrange() 动态缩小）
SCREEN_H = 624      # 虚拟机桌面高度



def _s():
    return SSH()


def _vm(cmd, timeout=120):
    s = _s()
    try:
        return s.run(cmd, timeout=timeout)[1]
    finally:
        s.close()


# ---------------- 浏览器 + 终端条布局 ----------------
def _wid(lab, cls):
    return lab.env("xdotool search --onlyvisible --class %s | tail -1" % cls)[1].strip()


def _ff(lab):
    wid = _wid(lab, "firefox")
    if not wid:
        lab.env("firefox >/dev/null 2>&1 &", timeout=30)
        time.sleep(9)
        wid = _wid(lab, "firefox")
    return wid


def _geom(lab, wid):
    """返回 (x, y, w, h)。"""
    out = lab.env("xdotool getwindowgeometry --shell %s" % wid)[1]
    d = {}
    for line in out.splitlines():
        if "=" in line:
            k, v = line.split("=", 1)
            d[k.strip()] = int(v.strip())
    return d.get("X", 0), d.get("Y", 0), d.get("WIDTH", 0), d.get("HEIGHT", 0)


def arrange(lab):
    """Firefox 放上面，终端压到它下沿，保证截图里既有网页又有 161 路径。"""
    fw = _ff(lab)
    if fw:
        lab.env("xdotool windowactivate --sync %s" % fw)
        time.sleep(0.5)
        lab.env("xdotool key --clearmodifiers super+Down")
        time.sleep(0.8)
        lab.env("xdotool windowsize %s 1088 %d" % (fw, FF_H))
        time.sleep(0.5)
        lab.env("xdotool windowmove %s 0 0" % fw)
        time.sleep(0.8)
        fx, fy, fw_, fh = _geom(lab, fw)
        # Firefox 有时不接受移动（停在 y=109 之类），那就把终端放到它下沿
        bottom = fy + fh
        if SCREEN_H - bottom < 140:
            fh = max(280, SCREEN_H - fy - 150)
            lab.env("xdotool windowsize %s 1088 %d" % (fw, fh))
            time.sleep(0.8)
            fx, fy, fw_, fh = _geom(lab, fw)
            bottom = fy + fh
        print("firefox geom: x=%d y=%d w=%d h=%d bottom=%d" % (fx, fy, fw_, fh, bottom))

    tw = _wid(lab, "gnome-terminal")
    if tw:
        strip_h = max(110, SCREEN_H - bottom)
        lab.env("xdotool windowactivate --sync %s" % tw)
        time.sleep(0.5)
        lab.env("xdotool key --clearmodifiers super+Down")
        time.sleep(0.8)
        lab.env("xdotool windowsize %s 1088 %d" % (tw, strip_h))
        time.sleep(0.5)
        lab.env("xdotool windowmove %s 0 %d" % (tw, bottom))
        time.sleep(0.8)
        print("terminal geom:", _geom(lab, tw))
    return fw


def nav(lab, fw, url, wait=6.0):
    lab.env("xdotool windowactivate --sync %s" % fw)
    time.sleep(0.6)
    lab.env("xdotool key --clearmodifiers ctrl+l")
    time.sleep(0.4)
    lab.env("xdotool type --clearmodifiers --delay 25 %s" % shlex.quote(url))
    time.sleep(0.4)
    lab.env("xdotool key Return")
    time.sleep(wait)


def strip(lab, cmd, settle=0.6):
    """在底部终端条里执行一条命令（ctr+shift 无关，直接激活终端窗口再敲）。"""
    tw = _wid(lab, "gnome-terminal")
    if tw:
        lab.env("xdotool windowactivate --sync %s" % tw)
        time.sleep(0.5)
    lab.run(cmd, settle=settle)


def shot(lab, name, wait=0.8):
    time.sleep(wait)
    return lab.shot(name)


def up():
    s = _s()
    try:
        s.run("cd /home/seed/161/exp5 && docker-compose -f docker-compose2.yml down 2>&1 | tail -2",
              timeout=300)
        s.run("cd %s/Labsetup && docker-compose up -d 2>&1 | tail -4" % EXP, timeout=900)
        for _ in range(60):
            out = s.run("docker ps --format '{{.Names}}' | wc -l", timeout=60)[1].strip()
            if out.isdigit() and int(out) >= 2:
                break
            time.sleep(2)
        time.sleep(8)
        print(s.run("docker ps --format '{{.Names}}\\t{{.Status}}'", timeout=60)[1])
        print("www.seed-server.com ->",
              s.run("curl -sS -o /dev/null -w '%{http_code}' http://www.seed-server.com/",
                    timeout=60)[1].strip())
    finally:
        s.close()


# ---------------- 任务 7：CSP ----------------
def csp():
    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        strip(lab, "clear; pwd", settle=0.8)
        fw = arrange(lab)

        # ---- 32a：完全不设 CSP，六个区域全部 OK ----
        strip(lab, "curl -sS -D- -o /dev/null http://www.example32a.com | grep -i -c "
                   "content-security-policy || echo 'no CSP header at all'", settle=1.5)
        nav(lab, fw, "http://www.example32a.com/")
        shot(lab, "netsec2/csp-01-32a-nocsp")

        # ---- 32b：Apache 设 CSP（self + example70）----
        strip(lab, "curl -sS -D- -o /dev/null http://www.example32b.com | grep -i "
                   "content-security-policy", settle=1.5)
        nav(lab, fw, "http://www.example32b.com/")
        shot(lab, "netsec2/csp-02-32b-before")

        # ---- 32c：PHP 设 CSP（nonce-111 + example70）----
        strip(lab, "curl -sS -D- -o /dev/null http://www.example32c.com | grep -i "
                   "content-security-policy", settle=1.5)
        nav(lab, fw, "http://www.example32c.com/")
        shot(lab, "netsec2/csp-03-32c-before")

        # 访问日志：32b 只请求了 area4 / area6，没有 area5
        log = _vm("docker exec %s bash -c \"grep -o 'script_area[0-9].js' /var/log/apache2/access.log "
                  "| sort | uniq -c\"" % ELGG)
        print("access log (before change):\n%s" % log)

        # ---- 问题 3：32b 改为放行 example60 与 example70 ----
        s = _s()
        try:
            s.put(os.path.join(SRC, "apache_csp_new.conf"), "/tmp/apache_csp.conf")
            s.run("docker cp /tmp/apache_csp.conf %s:/etc/apache2/sites-available/apache_csp.conf"
                  % ELGG, timeout=60)
            s.run("docker exec %s apache2ctl graceful" % ELGG, timeout=60)
            time.sleep(2)
        finally:
            s.close()
        strip(lab, "curl -sS -D- -o /dev/null http://www.example32b.com | grep -i "
                   "content-security-policy", settle=1.5)
        # 加 ?after=1 绕开浏览器缓存，否则拿到的还是改之前的那份 HTML
        nav(lab, fw, "http://www.example32b.com/?after=1")
        shot(lab, "netsec2/csp-04-32b-after")

        log2 = _vm("docker exec %s bash -c \"grep -o 'script_area[0-9].js' /var/log/apache2/access.log "
                   "| sort | uniq -c\"" % ELGG)
        print("access log (after 32b change):\n%s" % log2)

        # ---- 问题 4：32c 的 PHP 再加 nonce-222 与 example60 ----
        s = _s()
        try:
            s.put(os.path.join(SRC, "phpindex_new.php"), "/tmp/phpindex.php")
            s.run("docker cp /tmp/phpindex.php %s:/var/www/csp/phpindex.php" % ELGG, timeout=60)
        finally:
            s.close()
        strip(lab, "curl -sS -D- -o /dev/null http://www.example32c.com | grep -i "
                   "content-security-policy", settle=1.5)
        nav(lab, fw, "http://www.example32c.com/")
        shot(lab, "netsec2/csp-05-32c-after")
    finally:
        lab.close(kill_terminal=False)


def csp4():
    """只重拍 32b 修改后的那张（Apache 已改好，只需绕缓存重新加载）。"""
    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear; pwd", settle=0.8)
        fw = arrange(lab)
        strip(lab, "curl -sS -D- -o /dev/null http://www.example32b.com | grep -i "
                   "content-security-policy", settle=1.5)
        nav(lab, fw, "http://www.example32b.com/?after=1")
        shot(lab, "netsec2/csp-04-32b-after")
    finally:
        lab.close(kill_terminal=False)


def main():
    os.makedirs(os.path.join(_ROOT, "screenshots", "netsec2"), exist_ok=True)
    step = (sys.argv[1] if len(sys.argv) > 1 else "all").lower()
    steps = {"up": up, "csp": csp, "csp4": csp4}
    if step in steps:
        steps[step]()
    else:
        raise SystemExit("unknown step: %s" % step)
    print("[done] exp2 %s" % step)


if __name__ == "__main__":
    main()
