# -*- coding: utf-8 -*-
"""
run_netsec_exp5.py —— 网络攻击与防御实验五（VPN 隧道）截图
==========================================================

时间   : 2026-11-24
原因   : 老师要求每张截图都能查到日期与含学号后三位 161 的路径。原截图提示符是
         ``seed@VM:~``，看不到 161；本次统一用 ``[日期] seed@VM:~/161/exp5$``。
结果   : screenshots/netsec5/ 下 17 张真实终端截图（其中 14 张进报告）。

分阶段执行（必须按顺序：Task 8 会换拓扑）
------------------------------------------
    python script/run_netsec_exp5.py up1   # 关实验四容器，起实验五拓扑
    python script/run_netsec_exp5.py p1    # Task 1 / 2 / 3-5（截图 01~04）
    python script/run_netsec_exp5.py p6    # Task 6 隧道中断（截图 05~09）
    python script/run_netsec_exp5.py p7    # Task 7 主机 V 路由（截图 10~11）
    python script/run_netsec_exp5.py p9    # Task 9 TAP 与 ARP 伪造（截图 12~13）
    python script/run_netsec_exp5.py up2   # 换成 docker-compose2.yml 双站点拓扑
    python script/run_netsec_exp5.py p8    # Task 8 站点间 VPN（截图 14~17）

拓扑
----
    站点 B：client-10.9.0.5 = 10.9.0.5，server-router = 10.9.0.11 / 192.168.60.11，
            host-192.168.60.5 / .6 为内网主机；
    站点 A（compose2）：client-10.9.0.5 变成网关 10.9.0.12 / 192.168.50.12。
"""
from __future__ import annotations

import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)

import vmshot  # noqa: E402
from seed_sh import SSH  # noqa: E402

EXP = "/home/seed/161/exp5"
C = "client-10.9.0.5"
R = "server-router"
V = "host-192.168.60.5"
V6 = "host-192.168.60.6"
A5 = "host-192.168.50.5"

# 掐隧道时用 vpn_tunnel[.]py 这种写法，避免 pkill -f 把执行它的那行 bash 自己也匹配上
KILL = "pkill -f 'python3 /volumes/vpn_tunnel[.]py'"

SERVER_CMD = ("python3 /volumes/vpn_tunnel.py server --tun-ip 192.168.53.2/24 "
              "--listen 9090 --route 192.168.53.0/24")
CLIENT_CMD = ("python3 /volumes/vpn_tunnel.py client --peer 10.9.0.11:9090 "
              "--tun-ip 192.168.53.1/24 --route 192.168.60.0/24")

# Task 8：站点 A 的网关（10.9.0.12）作 client，站点 B 的网关（10.9.0.11）作 server
SERVER8 = ("python3 /volumes/vpn_tunnel.py server --tun-ip 192.168.53.2/24 "
           "--listen 9090 --route 192.168.50.0/24")
CLIENT8 = ("python3 /volumes/vpn_tunnel.py client --peer 10.9.0.11:9090 --local 10.9.0.12 "
           "--listen 9090 --tun-ip 192.168.53.1/24 --route 192.168.60.0/24")


def _s():
    return SSH()


def _tunnel_up(s, server_cmd=SERVER_CMD, client_cmd=CLIENT_CMD):
    """两边各起一个隧道进程（分开两次调用，避免 pkill 把自己杀掉）。"""
    s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (R, KILL), timeout=60)
    s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (C, KILL), timeout=60)
    time.sleep(0.5)
    s.run("docker exec -d %s %s" % (R, server_cmd), timeout=60)
    s.run("docker exec -d %s %s" % (C, client_cmd), timeout=60)
    time.sleep(2.5)


def _tunnel_state(s):
    return s.run("docker exec %s ip -o addr show | grep tun; "
                 "docker exec %s ip route | head -6" % (C, C), timeout=60)[1]


def up1():
    s = _s()
    try:
        s.run("cd /home/seed/161/exp4 && docker-compose down 2>&1 | tail -2", timeout=180)
        s.run("cd %s && docker-compose up -d 2>&1 | tail -6" % EXP, timeout=600)
        for _ in range(60):
            out = s.run("docker ps --format '{{.Names}}' | wc -l", timeout=60)[1].strip()
            if out.isdigit() and int(out) >= 4:
                break
            time.sleep(2)
        print(s.run("docker ps --format '{{.Names}}\t{{.Status}}'", timeout=60)[1])
        print(s.run("docker exec %s ls /volumes" % C, timeout=60)[1])
    finally:
        s.close()


def phase1():
    s = _s()
    try:
        # 清掉上一轮残留的接口与进程
        s.run("docker exec %s bash -c '%s' 2>/dev/null; "
              "docker exec %s bash -c 'ip link del liao0 2>/dev/null; ip link del tun0 2>/dev/null; true'"
              % (C, KILL, C), timeout=60)
        s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (R, KILL), timeout=60)
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)

        # ---------- Task 1：连通性 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 1: the network topology =='", settle=0.6)
        lab.run("echo '-- client 10.9.0.5 -> VPN server 10.9.0.11: ok --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 10.9.0.11 2>&1 | tail -2" % C, settle=4.0)
        lab.run("echo '-- client -> host V 192.168.60.5: fails (no route) --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 192.168.60.5 2>&1 | tail -2" % C, settle=7.0)
        lab.run("echo '-- VPN server -> host V: ok --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 192.168.60.5 2>&1 | tail -2" % R, settle=4.0)
        lab.shot("netsec5/01-task1-topology")

        # ---------- Task 2.a / 2.b：TUN 名字与配置 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 2.a: default TUN name is tun0 =='", settle=0.6)
        lab.run("docker exec -d %s python3 /volumes/tun.py" % C, settle=2.0)
        lab.run("docker exec %s ip -o link show | grep -E 'tun|liao'" % C, settle=1.5)
        lab.run("docker exec %s bash -c 'pkill -f volumes/tun[.]py; ip link del tun0 2>/dev/null; true'"
                % C, settle=1.2)
        lab.run("echo '== Task 2.b: rename it to liao0, addr 192.168.53.1/24 =='", settle=0.6)
        lab.run("docker exec -d %s python3 /volumes/tun_liao.py" % C, settle=2.0)
        lab.run("docker exec %s ip addr show liao0 | head -4" % C, settle=1.5)
        lab.shot("netsec5/02-task2-tun")

        # ---------- Task 2.c / 2.d：读写 TUN ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 2.c: read IP packets from the TUN =='", settle=0.6)
        lab.run("docker exec %s bash -c 'pkill -f tun_liao[.]py; ip link del liao0 2>/dev/null; true'"
                % C, settle=1.2)
        lab.run("docker exec -d %s bash -c 'python3 /volumes/tun_read.py > /tmp/read.log 2>&1'" % C,
                settle=2.0)
        lab.run("docker exec %s ping -c 1 -W 1 192.168.53.33 2>&1 | tail -2" % C, settle=3.0)
        lab.run("docker exec %s head -7 /tmp/read.log" % C, settle=1.5)
        lab.run("echo '== Task 2.d: write a crafted IP packet into the TUN =='", settle=0.6)
        lab.run("docker exec %s bash -c 'pkill -f tun_read[.]py; true'" % C, settle=1.0)
        lab.run("docker exec %s python3 /volumes/tun_write.py 2>&1 | head -6" % C, settle=3.0)
        lab.shot("netsec5/03-task2-rw")

        # ---------- Task 3/4/5：IP-in-UDP 隧道 ----------
        shot_tunnel()
    finally:
        lab.close()


def shot_tunnel():
    """Task 3/4/5 那一张：先起 tcpdump，再通过隧道 ping，最后看抓包与路由。"""
    s = _s()
    try:
        _tunnel_up(s)
        print(_tunnel_state(s))
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 3/4/5: VPN tunnel over UDP, both directions =='", settle=0.6)
        lab.run("echo '-- server tun 192.168.53.2/24 udp 9090; client 192.168.53.1/24 --'",
                settle=0.6)
        lab.run("docker exec %s ip -o addr show tun0; docker exec %s ip route | head -4" % (C, C),
                settle=1.5)
        lab.run("echo '-- start tcpdump on the public interface first --'", settle=0.6)
        lab.run("docker exec -d %s bash -c 'timeout 10 tcpdump -i eth0 -n -c 2 udp port 9090 "
                "> /tmp/td.txt 2>&1'" % R, settle=1.5)
        lab.run("echo '-- then ping host V through the tunnel --'", settle=0.6)
        lab.run("docker exec %s ping -c 3 192.168.60.5 2>&1 | tail -4" % C, settle=5.0)
        lab.run("docker exec %s cat /tmp/td.txt | head -3" % R, settle=1.5)
        lab.shot("netsec5/04-task3-tunnel")
    finally:
        lab.close()


def phase6():
    """Task 6：在 GUI 终端里 telnet 内网主机，然后掐断/恢复隧道观察回显。"""
    s = _s()
    try:
        # 登录 banner 会占掉大半屏，把外层终端的「日期 + 161 路径」提示符顶出画面；
        # 清掉容器的 MOTD 后，login 只打印提示符，截图里就能一直看到 161 路径。
        s.run("docker exec %s bash -c 'rm -f /etc/update-motd.d/*; : > /etc/motd; true'" % V,
              timeout=60)
        _tunnel_up(s)
        print(_tunnel_state(s))
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 6: telnet host V through the tunnel =='", settle=0.6)
        lab.run("docker exec -it %s telnet 192.168.60.5" % C, settle=12.0)
        # 登录提示出现的时刻不太稳定：登录后从容器侧用 w 校验，失败就再输一次
        for attempt in range(3):
            lab.type_text("seed")
            lab.key("Return")
            time.sleep(3.0)
            lab.type_text("dees")
            lab.key("Return")
            time.sleep(4.0)
            s = _s()
            try:
                out = s.run("docker exec %s w -h | grep -c seed || true" % V, timeout=60)[1]
            finally:
                s.close()
            print("login attempt %d, sessions=%s" % (attempt + 1, out.strip()))
            if out.strip() not in ("", "0"):
                break
        lab.type_text("hostname; echo connected-161")
        lab.key("Return")
        time.sleep(2.5)
        lab.shot("netsec5/05-task6-telnet-connected")

        # 隧道正常：输入有回显
        lab.type_text("echo before-break-161")
        lab.key("Return")
        time.sleep(1.5)
        lab.shot("netsec5/06-task6-before-break")

        # 掐断客户端隧道，再输入：应当没有回显
        s = _s()
        try:
            s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (C, KILL), timeout=60)
            time.sleep(2.0)
            print("tunnel after kill:", s.run("docker exec %s ip -o link show | grep tun || echo none"
                                              % C, timeout=60)[1].strip())
        finally:
            s.close()
        lab.type_text("echo during-break-161")
        lab.key("Return")
        time.sleep(3.0)
        lab.shot("netsec5/07-task6-during-break")

        lab.type_text("echo still-broken-161")
        lab.key("Return")
        time.sleep(3.0)
        lab.shot("netsec5/08-task6-still-broken")

        # 恢复隧道：之前敲进去的字符会被一起送出并回显
        s = _s()
        try:
            s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (C, KILL), timeout=60)
            s.run("docker exec %s bash -c 'ip link del tun0 2>/dev/null; true'" % C, timeout=60)
            time.sleep(1.0)
            s.run("docker exec -d %s %s" % (C, CLIENT_CMD), timeout=60)
            time.sleep(6.0)
            print("tunnel after restore:", _tunnel_state(s))
        finally:
            s.close()
        time.sleep(4.0)
        lab.shot("netsec5/09-task6-after-restore")
    finally:
        lab.close()


def phase7():
    """Task 7：主机 V 删默认路由后回程无路可走，加具体路由后恢复。"""
    s = _s()
    try:
        _tunnel_up(s)
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 7: the return path needs a route on host V =='", settle=0.6)
        lab.run("docker exec %s ip route" % V, settle=1.2)
        lab.run("echo '-- step 1: default route present, ping ok --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 192.168.60.5 2>&1 | tail -2" % C, settle=4.0)
        lab.run("echo '-- step 2: delete the default route on host V --'", settle=0.6)
        lab.run("docker exec %s ip route del default; docker exec %s ip route" % (V, V), settle=1.5)
        lab.run("docker exec %s ping -c 2 -W 1 192.168.60.5 2>&1 | tail -3" % C, settle=6.0)
        lab.shot("netsec5/10-task7-no-route")

        lab.run("clear", settle=0.5)
        lab.run("echo '-- step 3: add 192.168.53.0/24 via 192.168.60.11 on host V --'", settle=0.6)
        lab.run("docker exec %s ip route add 192.168.53.0/24 via 192.168.60.11" % V, settle=1.2)
        lab.run("docker exec %s ip route" % V, settle=1.2)
        lab.run("echo '-- ping again: the return path is back --'", settle=0.6)
        lab.run("docker exec %s ping -c 3 192.168.60.5 2>&1 | tail -4" % C, settle=4.0)
        lab.shot("netsec5/11-task7-specific-route")
    finally:
        lab.close()


def phase9():
    """Task 9：TAP 读到以太网帧，并伪造 ARP 应答骗过 arping。"""
    s = _s()
    try:
        # 先把隧道停掉：tap0 要用 192.168.53.1/24，和 tun0 的地址冲突
        s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (C, KILL), timeout=60)
        s.run("docker exec %s bash -c 'ip link del tun0 2>/dev/null; true'" % C, timeout=60)
        s.run("docker exec %s bash -c 'pkill -f volumes/tap[.]py 2>/dev/null; "
              "ip link del tap0 2>/dev/null; true'" % C, timeout=60)
        s.run("docker exec -d %s bash -c 'python3 /volumes/tap.py --fake > /tmp/tap.log 2>&1'" % C,
              timeout=60)
        time.sleep(2.5)
        print(s.run("docker exec %s head -4 /tmp/tap.log" % C, timeout=60)[1])
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 9: TAP reads whole Ethernet frames =='", settle=0.6)
        lab.run("docker exec %s ip -o addr show tap0" % C, settle=1.5)
        lab.run("echo '-- ping an unused address in 192.168.53.0/24: triggers ARP --'", settle=0.6)
        lab.run("docker exec %s ping -c 1 -W 1 192.168.53.33 2>&1 | tail -2" % C, settle=3.5)
        lab.run("docker exec %s cat /tmp/tap.log | head -6" % C, settle=1.5)
        lab.shot("netsec5/12-task9-tap-ping")

        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 9: fake ARP reply for an address that does not exist =='", settle=0.6)
        lab.run("docker exec %s bash -c 'which arping >/dev/null || "
                "apt-get install -y iputils-arping >/dev/null 2>&1; true'" % C, settle=8.0)
        lab.run("docker exec %s arping -c 2 -I tap0 1.2.3.4 2>&1 | tail -5" % C, settle=5.0)
        lab.run("docker exec %s tail -4 /tmp/tap.log" % C, settle=1.5)
        lab.shot("netsec5/13-task9-tap-arping")
    finally:
        lab.close()


def up2():
    """换成双站点拓扑（compose2），容器名相同但地址不同。"""
    s = _s()
    try:
        s.run("cd %s && docker-compose down 2>&1 | tail -2" % EXP, timeout=300)
        s.run("cd %s && docker-compose -f docker-compose2.yml up -d 2>&1 | tail -6" % EXP,
              timeout=600)
        for _ in range(60):
            out = s.run("docker ps --format '{{.Names}}' | wc -l", timeout=60)[1].strip()
            if out.isdigit() and int(out) >= 5:
                break
            time.sleep(2)
        print(s.run("docker ps --format '{{.Names}}\t{{.Status}}'", timeout=60)[1])
        print(s.run("docker exec %s ip -o addr show | grep inet" % C, timeout=60)[1])
        print(s.run("docker exec %s ip -o addr show | grep inet" % R, timeout=60)[1])
    finally:
        s.close()


def phase8():
    """Task 8：两个站点之间做 VPN。"""
    s = _s()
    try:
        s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (C, KILL), timeout=60)
        s.run("docker exec %s bash -c '%s' 2>/dev/null; true" % (R, KILL), timeout=60)
        time.sleep(0.5)
        print("baseline routes:", s.run("docker exec %s ip route | head -5" % C, timeout=60)[1])
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)

        # ---------- baseline ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 8: two private networks over the public network =='", settle=0.6)
        lab.run("echo '-- site A host 192.168.50.5 -> site B host 192.168.60.5 --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 1 192.168.60.5 2>&1 | tail -2" % A5, settle=6.0)
        lab.run("echo '-- but each host can reach its own gateway --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 1 192.168.50.12 2>&1 | tail -2" % A5, settle=4.0)
        lab.run("echo '-- and the two gateways can reach each other --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 1 10.9.0.11 2>&1 | tail -2" % C, settle=4.0)
        lab.shot("netsec5/14-task8-baseline")

        # ---------- routes ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 8: both gateways route the peer site into tun0 =='", settle=0.6)
        s = _s()
        try:
            _tunnel_up(s, SERVER8, CLIENT8)
            print("site A gateway:", s.run("docker exec %s ip route | head -5" % C, timeout=60)[1])
            print("site B gateway:", s.run("docker exec %s ip route | head -5" % R, timeout=60)[1])
        finally:
            s.close()
        lab.run("echo '-- site B gateway (10.9.0.11) routes 192.168.50.0/24 to tun0 --'", settle=0.6)
        lab.run("docker exec %s bash -c 'ip route | grep 192.168.50'" % R, settle=1.2)
        lab.run("echo '-- site A gateway (10.9.0.12) routes 192.168.60.0/24 to tun0 --'", settle=0.6)
        lab.run("docker exec %s bash -c 'ip route | grep 192.168.60'" % C, settle=1.2)
        lab.shot("netsec5/15-task8-routes")

        # ---------- 双向互通 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 8: after the tunnel is up, both sites can ping --'", settle=0.6)
        lab.run("echo '-- site A -> site B --'", settle=0.6)
        lab.run("docker exec %s ping -c 3 192.168.60.5 2>&1 | tail -3" % A5, settle=5.0)
        lab.run("echo '-- site B -> site A --'", settle=0.6)
        lab.run("docker exec %s ping -c 3 192.168.50.5 2>&1 | tail -3" % V, settle=5.0)
        lab.shot("netsec5/16-task8-ping-both-ways")

        # ---------- 抓包证据 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 8: what the public network actually carries =='", settle=0.6)
        lab.run("echo '-- capture on the site A gateway eth0 (10.9.0.12) first --'", settle=0.6)
        lab.run("docker exec -d %s bash -c 'timeout 10 tcpdump -i eth0 -n -c 3 udp port 9090 "
                "> /tmp/td8.txt 2>&1'" % C, settle=1.5)
        lab.run("echo '-- then ping across the two sites --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 192.168.60.5 2>&1 | tail -2" % A5, settle=5.0)
        lab.run("docker exec %s cat /tmp/td8.txt | head -4" % C, settle=1.5)
        lab.run("echo '-- inner addresses recorded by the tunnel --'", settle=0.6)
        lab.run("docker exec %s tail -2 /tmp/vpn_tunnel.log" % C, settle=1.5)
        lab.shot("netsec5/17-task8-tcpdump")
    finally:
        lab.close()


def shot_tcpdump8():
    """Task 8 的抓包证据单独可重拍（隧道需要已经起来）。"""
    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 8: what the public network actually carries =='", settle=0.6)
        lab.run("echo '-- capture on the site A gateway eth0 (10.9.0.12) first --'", settle=0.6)
        lab.run("docker exec -d %s bash -c 'timeout 10 tcpdump -i eth0 -n -c 3 udp port 9090 "
                "> /tmp/td8.txt 2>&1'" % C, settle=1.5)
        lab.run("echo '-- then ping across the two sites --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 192.168.60.5 2>&1 | tail -2" % A5, settle=5.0)
        lab.run("docker exec %s cat /tmp/td8.txt | head -4" % C, settle=1.5)
        lab.run("echo '-- inner addresses recorded by the tunnel --'", settle=0.6)
        lab.run("docker exec %s tail -2 /tmp/vpn_tunnel.log" % C, settle=1.5)
        lab.shot("netsec5/17-task8-tcpdump")
    finally:
        lab.close()


def main():
    os.makedirs(os.path.join(_ROOT, "screenshots", "netsec5"), exist_ok=True)
    step = (sys.argv[1] if len(sys.argv) > 1 else "all").lower()
    steps = {
        "up1": up1, "p1": phase1, "s04": shot_tunnel, "p6": phase6, "p7": phase7,
        "p9": phase9, "up2": up2, "p8": phase8, "s17": shot_tcpdump8,
    }
    if step == "all":
        for name in ("up1", "p1", "p6", "p7", "p9", "up2", "p8"):
            print("=== %s ===" % name)
            steps[name]()
    elif step in steps:
        steps[step]()
    else:
        raise SystemExit("unknown step: %s" % step)
    print("[done] exp5 %s" % step)


if __name__ == "__main__":
    main()
