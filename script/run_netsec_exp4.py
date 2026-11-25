# -*- coding: utf-8 -*-
"""
run_netsec_exp4.py —— 网络攻击与防御实验四（防火墙）截图
========================================================

时间   : 2026-11-24
原因   : 老师要求每张截图都能查到日期与含学号后三位 161 的路径。原截图提示符是
         ``seed@VM:~``，看不到 161；本次统一用 ``[日期] seed@VM:~/161/exp4$``，
         实验四的命令都从 ``/home/seed/161/exp4`` 出发。
结果   : screenshots/netsec4/ 下 13 张真实终端截图。

分阶段执行
----------
    python script/run_netsec_exp4.py up       # 关掉实验三容器，起实验四拓扑
    python script/run_netsec_exp4.py p1       # Task 1.A / 1.B / 2.A / 2.B / 2.C（截图 01~06）
    python script/run_netsec_exp4.py p2       # Task 3.A / 3.B / 4 / 5 nth（截图 07~10）
    python script/run_netsec_exp4.py p3       # Task 5 random 与 conntrack 粒度（截图 11~12）
    python script/run_netsec_exp4.py p4       # 三组钩子对照（截图 13）

拓扑
----
    hostA 10.9.0.5 --- seed-router（10.9.0.11 / 192.168.60.11）--- host1/2/3 192.168.60.5/6/7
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

EXP = "/home/seed/161/exp4"
SRC = os.path.join(_HERE, "netsec_sources")
R = "seed-router"
A = "hostA-10.9.0.5"
H1 = "host1-192.168.60.5"
H2 = "host2-192.168.60.6"
H3 = "host3-192.168.60.7"
HOSTS = (R, A, H1, H2, H3)


def _s():
    return SSH()


def up():
    """实验三与实验四共用 10.9.0.0/24，必须先关掉实验三。"""
    s = _s()
    try:
        s.run("cd /home/seed/161/exp3 && docker-compose down 2>&1 | tail -2", timeout=180)
        s.run("cd %s && docker-compose up -d 2>&1 | tail -8" % EXP, timeout=600)
        for i in range(60):
            rc, out, err = s.run("docker ps --format '{{.Names}}' | wc -l", timeout=60)
            if out.strip().isdigit() and int(out.strip()) >= 5:
                break
            time.sleep(2)
        print(s.run("docker ps --format '{{.Names}}\t{{.Status}}'", timeout=60)[1])
        time.sleep(3)
        print(s.run("docker exec %s ip -4 addr show | grep inet" % R, timeout=60)[1])
    finally:
        s.close()


def reset_all():
    """清空 VM 与所有容器的 filter/nat 表，卸载内核模块。"""
    s = _s()
    try:
        s.run("sudo iptables -F; sudo iptables -P INPUT ACCEPT; sudo iptables -P OUTPUT ACCEPT; "
              "sudo iptables -P FORWARD ACCEPT; sudo rmmod seedFilter_done 2>/dev/null; true",
              timeout=120)
        for c in HOSTS:
            s.run("docker exec %s bash -c 'iptables -F; iptables -t nat -F PREROUTING 2>/dev/null; "
                  "iptables -P INPUT ACCEPT; iptables -P OUTPUT ACCEPT; "
                  "iptables -P FORWARD ACCEPT' 2>/dev/null" % c, timeout=60)
        for c in (H1, H2, H3):
            s.run("docker exec %s bash -c 'pkill nc; rm -f /tmp/nc*.log' 2>/dev/null" % c,
                  timeout=60)
    finally:
        s.close()


def phase1():
    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)

        # ---------- Task 1.A：hello 内核模块 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 1.A: build and load a simple kernel module =='", settle=0.6)
        lab.run("cd ~/161/exp4/Files/kernel_module", settle=0.6)
        lab.run("make 2>&1 | tail -2", settle=2.0)
        lab.run("sudo dmesg -C; sudo insmod hello.ko", settle=1.2)
        lab.run("lsmod | grep hello", settle=0.9)
        lab.run("sudo dmesg | tail -2", settle=0.9)
        lab.run("sudo rmmod hello", settle=0.9)
        lab.shot("netsec4/01-task1a-hello-module")

        # ---------- Task 1.B：加载包过滤模块 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 1.B: netfilter packet filter module =='", settle=0.6)
        lab.run("cd ~/161/exp4/Files/packet_filter", settle=0.6)
        lab.run("sudo dmesg -C; sudo insmod seedFilter_done.ko", settle=1.2)
        lab.run("lsmod | grep seedFilter", settle=0.9)
        lab.run("sudo dmesg | tail -2", settle=0.9)
        lab.shot("netsec4/02-task1b-load")

        # ---------- Task 1.B：三条拦截验证 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '(1) dig 8.8.8.8 -> UDP 53 blocked'", settle=0.6)
        lab.run("dig +time=2 +tries=1 @8.8.8.8 www.example.com 2>&1 | tail -2", settle=4.5)
        lab.run("echo '(2) hostA ping the VM 10.9.0.1 -> ICMP blocked'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 10.9.0.1 2>&1 | tail -2" % A, settle=7.0)
        lab.run("echo '(3) hostA telnet the VM -> TCP 23 blocked'", settle=0.6)
        lab.run("docker exec %s bash -c 'echo | timeout 3 telnet 10.9.0.1 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % A,
                settle=5.5)
        lab.run("sudo dmesg | grep Dropping | tail -3", settle=1.0)
        lab.shot("netsec4/03-task1b-verify")
        lab.run("sudo rmmod seedFilter_done", settle=0.8)

        # ---------- Task 2.A：保护路由器 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 2.A: protect the router (ping ok, telnet blocked) =='", settle=0.6)
        for rule in [
            "iptables -A INPUT -p icmp --icmp-type echo-request -j ACCEPT",
            "iptables -A OUTPUT -p icmp --icmp-type echo-reply -j ACCEPT",
            "iptables -P OUTPUT DROP",
            "iptables -P INPUT DROP",
        ]:
            lab.run("docker exec %s %s" % (R, rule), settle=0.9)
        lab.run("docker exec %s iptables -L -n | head -7" % R, settle=1.2)
        lab.run("echo '-- 10.9.0.5 -> router: ping --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 10.9.0.11 2>&1 | tail -2" % A, settle=2.5)
        lab.run("echo '-- 10.9.0.5 -> router: telnet (blocked) --'", settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 3 telnet 10.9.0.11 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % A, settle=5.5)
        lab.shot("netsec4/04-task2a-router")

        # ---------- Task 2.B：保护内网 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 2.B: protect 192.168.60.0/24 =='", settle=0.6)
        lab.run("docker exec %s bash -c 'iptables -F; iptables -P INPUT ACCEPT; "
                "iptables -P OUTPUT ACCEPT; iptables -P FORWARD DROP'" % R, settle=1.0)
        for rule in [
            "iptables -A FORWARD -i eth1 -p icmp --icmp-type echo-request -j ACCEPT",
            "iptables -A FORWARD -i eth0 -p icmp --icmp-type echo-reply -j ACCEPT",
            "iptables -A FORWARD -i eth0 -p icmp -j DROP",
        ]:
            lab.run("docker exec %s %s" % (R, rule), settle=0.9)
        lab.run("docker exec %s iptables -L FORWARD -n --line-numbers | head -6" % R, settle=1.2)
        lab.run("echo '-- external 10.9.0.5 -> internal 192.168.60.5: blocked --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 192.168.60.5 2>&1 | tail -2" % A, settle=7.0)
        lab.run("echo '-- external -> router 10.9.0.11: allowed --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 10.9.0.11 2>&1 | tail -2" % A, settle=2.5)
        lab.run("echo '-- internal 192.168.60.5 -> external 10.9.0.5: allowed --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 10.9.0.5 2>&1 | tail -2" % H1, settle=2.5)
        lab.shot("netsec4/05-task2b-internal")

        # ---------- Task 2.C：保护内网 telnet 服务器 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 2.C: protect the internal telnet server, stateless =='", settle=0.6)
        lab.run("docker exec %s bash -c 'iptables -F; iptables -P INPUT ACCEPT; "
                "iptables -P OUTPUT ACCEPT; iptables -P FORWARD DROP'" % R, settle=1.0)
        for rule in [
            "iptables -A FORWARD -i eth0 -d 192.168.60.5 -p tcp --dport 23 -j ACCEPT",
            "iptables -A FORWARD -i eth1 -s 192.168.60.5 -p tcp --sport 23 -j ACCEPT",
        ]:
            lab.run("docker exec %s %s" % (R, rule), settle=0.9)
        lab.run("docker exec %s iptables -L FORWARD -n --line-numbers | head -6" % R, settle=1.2)
        lab.run("echo '-- external telnet to 192.168.60.5: allowed --'", settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 3 telnet 192.168.60.5 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % A,
                settle=5.5)
        lab.run("echo '-- external telnet to 192.168.60.6: blocked --'", settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 3 telnet 192.168.60.6 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % A,
                settle=5.5)
        lab.run("echo '-- internal telnet to external 10.9.0.5: blocked --'", settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 3 telnet 10.9.0.5 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % H1,
                settle=5.5)
        lab.shot("netsec4/06-task2c-server")
    finally:
        lab.close()


def _push_burst():
    """把两个打流脚本送到 VM 并拷进 hostA 容器。"""
    s = _s()
    try:
        for name in ("udpburst.py", "samesocket.py"):
            s.put(os.path.join(SRC, name), "/tmp/%s" % name)
            s.run("docker cp /tmp/%s %s:/tmp/%s" % (name, A, name), timeout=60)
    finally:
        s.close()


def phase2():
    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)

        # ---------- Task 3.A：conntrack 观察 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 3.A: conntrack on the router =='", settle=0.6)
        lab.run("echo '-- ICMP: hostA pings 192.168.60.5 --'", settle=0.6)
        lab.run("docker exec %s ping -c 2 -W 2 192.168.60.5 >/dev/null 2>&1" % A, settle=4.0)
        lab.run("docker exec %s conntrack -L 2>/dev/null | grep icmp | head -2" % R, settle=1.5)
        lab.run("echo -n 'icmp timeout(s): '; docker exec %s cat "
                "/proc/sys/net/netfilter/nf_conntrack_icmp_timeout" % R, settle=1.0)
        lab.run("echo '-- UDP: host1 nc -lu 9090, hostA sends one datagram --'", settle=0.6)
        lab.run("docker exec -d %s bash -c 'nc -lu 9090 > /tmp/ncudp.log'" % H1, settle=1.2)
        lab.run("docker exec %s bash -c 'echo hello-udp | nc -u -w1 192.168.60.5 9090'" % A,
                settle=2.5)
        lab.run("docker exec %s conntrack -L 2>/dev/null | grep udp | head -2" % R, settle=1.5)
        lab.run("echo -n 'udp timeout(s): '; docker exec %s cat "
                "/proc/sys/net/netfilter/nf_conntrack_udp_timeout" % R, settle=1.0)
        lab.shot("netsec4/07-task3a-conntrack")

        # ---------- Task 3.B：有状态防火墙 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 3.B: stateful firewall with conntrack =='", settle=0.6)
        # 五条规则合成一条命令，省下的行数留给三组 telnet 对照
        lab.run("docker exec %s bash -c 'iptables -F; iptables -P FORWARD DROP; "
                "iptables -A FORWARD -p tcp -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT; "
                "iptables -A FORWARD -p tcp -i eth0 -d 192.168.60.5 --dport 23 --syn "
                "-m conntrack --ctstate NEW -j ACCEPT; "
                "iptables -A FORWARD -s 192.168.60.0/24 -j ACCEPT'" % R, settle=1.6)
        lab.run("docker exec %s iptables -L FORWARD -n --line-numbers | head -6" % R, settle=1.2)
        lab.run("echo '-- external telnet 192.168.60.5: allowed --'", settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 4 telnet 192.168.60.5 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % A,
                settle=5.0)
        lab.run("echo '-- internal telnet external 10.9.0.5: allowed by stateful rule --'",
                settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 4 telnet 10.9.0.5 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % H1,
                settle=5.0)
        lab.run("echo '-- external telnet 192.168.60.6: still blocked --'", settle=0.6)
        lab.run("docker exec %s bash -c 'timeout 4 telnet 192.168.60.6 2>&1 | head -2; echo \"-- end of telnet test --\"\'" % A,
                settle=5.0)
        lab.shot("netsec4/08-task3b-stateful")

        # ---------- Task 4：limit 限速 ----------
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 4: rate limit traffic from 10.9.0.5 =='", settle=0.6)
        lab.run("docker exec %s bash -c 'iptables -F; iptables -P FORWARD ACCEPT'" % R, settle=1.0)
        lab.run("docker exec %s iptables -A FORWARD -s 10.9.0.5 -m limit "
                "--limit 10/minute --limit-burst 5 -j ACCEPT" % R, settle=0.9)
        lab.run("docker exec %s iptables -A FORWARD -s 10.9.0.5 -j DROP" % R, settle=0.9)
        lab.run("docker exec %s iptables -L FORWARD -n --line-numbers | head -5" % R, settle=1.2)
        lab.run("echo '-- hostA pings internal host 12 times, only the first 5 pass --'", settle=0.6)
        lab.run("docker exec %s ping -c 12 -i 0.5 -W 2 192.168.60.5 2>&1 | tail -4" % A, settle=10.0)
        lab.shot("netsec4/09-task4-limit")

        # ---------- Task 5：nth 轮询负载均衡 ----------
        shot_nth()
    finally:
        lab.close()


def shot_nth():
    """Task 5 的 nth 轮询：60 个包（每包独立源端口）分到三台后端，单独成一张图。"""
    s = _s()
    try:
        for c in (H1, H2, H3):
            s.run("docker exec %s bash -c 'pkill nc; rm -f /tmp/nc*.log'" % c, timeout=60)
        s.run("docker exec %s bash -c 'iptables -F; iptables -P FORWARD ACCEPT; "
              "iptables -t nat -F PREROUTING'; docker exec %s conntrack -F 2>/dev/null; true"
              % (R, R), timeout=60)
        for host, tag in ((H1, "5"), (H2, "6"), (H3, "7")):
            s.run("docker exec -d %s bash -c 'nc -luk 8080 > /tmp/nc%s.log'" % (host, tag), timeout=60)
        for tag in ("5", "6", "7"):
            s.run("docker exec %s iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic "
                  "--mode nth --every 3 --packet %d -j DNAT --to-destination 192.168.60.%s:8080"
                  % (R, int(tag) - 5, tag), timeout=60)
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 5: UDP load balancing with statistic nth =='", settle=0.6)
        lab.run("docker exec %s bash -c 'iptables -F; iptables -P FORWARD ACCEPT; "
                "iptables -t nat -F PREROUTING'" % R, settle=1.0)
        for tag in ("5", "6", "7"):
            lab.run("docker exec %s iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic "
                    "--mode nth --every 3 --packet %d -j DNAT --to-destination 192.168.60.%s:8080"
                    % (R, int(tag) - 5, tag), settle=0.9)
        lab.run("echo '-- three internal UDP receivers are already listening on 8080 --'",
                settle=0.6)
        lab.run("docker exec %s iptables -t nat -L PREROUTING -n --line-numbers | head -6" % R,
                settle=1.2)
        lab.run("docker exec %s python3 /tmp/udpburst.py 60 0.02" % A, settle=16.0)
        lab.run("echo '-- packets received by each internal server --'", settle=0.6)
        lab.run("for h in %s %s %s; do echo -n \"$h: \"; docker exec $h bash -c "
                "'wc -l < /tmp/nc*.log' 2>/dev/null; done" % (H1, H2, H3), settle=3.0)
        lab.shot("netsec4/10-task5-lb")
    finally:
        lab.close()


def phase3():
    """random 模式下 60 个包按概率分摊；同一源端口的 20 个包被 conntrack 归入同一流。"""
    s = _s()
    try:
        for name in ("udpburst.py", "samesocket.py"):
            s.put(os.path.join(SRC, name), "/tmp/%s" % name)
        for c in (H1, H2, H3):
            s.run("docker exec -d %s bash -c 'pkill nc; rm -f /tmp/nc*.log; "
                  "nc -luk 8080 > /tmp/nc%s.log'" % (c, c.split(".")[-1]), timeout=60)
        s.run("docker exec %s bash -c 'iptables -F; iptables -P FORWARD ACCEPT; "
              "iptables -t nat -F PREROUTING'" % R, timeout=60)
        for tag, prob in (("5", "0.33"), ("6", "0.50"), ("7", "1.00")):
            s.run("docker exec %s iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic "
                  "--mode random --probability %s -j DNAT --to-destination 192.168.60.%s:8080"
                  % (R, prob, tag), timeout=60)
        s.run("docker cp /tmp/udpburst.py %s:/tmp/udpburst.py" % A, timeout=60)
        s.run("docker cp /tmp/samesocket.py %s:/tmp/samesocket.py" % A, timeout=60)
        # 先清 conntrack：否则上一轮遗留的同五元组流会直接沿用旧 DNAT 结果，绕过 statistic
        s.run("docker exec %s conntrack -F 2>/dev/null; true" % R, timeout=60)
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 5: random mode, 60 packets from 10.9.0.5 =='", settle=0.6)
        lab.run("docker exec %s iptables -t nat -L PREROUTING -n --line-numbers | head -6" % R,
                settle=1.2)
        lab.run("docker exec %s python3 /tmp/udpburst.py 60 0.02" % A, settle=12.0)
        lab.run("echo '-- packets received by each internal server --'", settle=0.6)
        lab.run("for h in %s %s %s; do echo -n \"$h: \"; docker exec $h bash -c "
                "'wc -l < /tmp/nc*.log' 2>/dev/null; done" % (H1, H2, H3), settle=2.0)
        lab.shot("netsec4/11-task5-random-lb")

    finally:
        lab.close()


def shot_conntrack():
    """同一源端口的 20 个包会被 conntrack 归到同一条流，全部落到同一台后端。"""
    _push_burst()
    s = _s()
    try:
        for c in (H1, H2, H3):
            s.run("docker exec %s bash -c 'pkill nc; rm -f /tmp/nc*.log'" % c, timeout=60)
            # 必须 -d：nc -luk 会一直占着前台，不加 -d 会把 ssh 通道挂死
            s.run("docker exec -d %s bash -c 'nc -luk 8080 > /tmp/nc%s.log'"
                  % (c, c.split(".")[-1]), timeout=60)
        s.run("docker exec %s conntrack -F 2>/dev/null; true" % R, timeout=60)
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP)
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("echo '== Task 5: 20 packets from ONE socket (single source port) =='", settle=0.6)
        lab.run("docker exec %s python3 /tmp/samesocket.py 20" % A, settle=6.0)
        lab.run("echo '-- packets received by each internal server --'", settle=0.6)
        lab.run("for h in %s %s %s; do echo -n \"$h: \"; docker exec $h bash -c "
                "'wc -l < /tmp/nc*.log' 2>/dev/null; done" % (H1, H2, H3), settle=3.0)
        lab.run("echo '-- the router keeps ONE conntrack entry for that flow --'", settle=0.6)
        lab.run("docker exec %s conntrack -L 2>/dev/null | grep 8080 | head -2" % R, settle=1.5)
        lab.shot("netsec4/12-task5-conntrack")
    finally:
        lab.close()


def phase4():
    """三组对照：不同路径上触发的钩子组合不同（模块 printInfo 打出的 *** 行）。"""
    s = _s()
    try:
        s.run("docker exec %s bash -c 'iptables -F; iptables -t nat -F PREROUTING; "
              "iptables -P FORWARD ACCEPT'" % R, timeout=60)
        s.run("sudo rmmod seedFilter_done 2>/dev/null; true", timeout=60)
    finally:
        s.close()

    lab = vmshot.Lab(maximize=True, cwd=EXP + "/Files/packet_filter")
    try:
        lab.zoom_to(2)
        lab.run("clear", settle=0.5)
        lab.run("sudo dmesg -C; sudo insmod seedFilter_done.ko", settle=1.5)

        lab.run("echo '-- A: hostA -> router (delivery to the box) --'", settle=0.6)
        lab.run("docker exec %s ping -c 1 -W 2 10.9.0.11 >/dev/null 2>&1" % A, settle=2.5)
        lab.run("sudo dmesg -c | grep -E '10\\.9\\.|192\\.168\\.' | head -3", settle=1.2)

        lab.run("echo '-- B: hostA -> 192.168.60.5 (forwarded) --'", settle=0.6)
        lab.run("docker exec %s ping -c 1 -W 2 192.168.60.5 >/dev/null 2>&1" % A, settle=2.5)
        lab.run("sudo dmesg -c | grep -E '10\\.9\\.|192\\.168\\.' | head -4", settle=1.2)

        lab.run("echo '-- C: ping from the VM itself --'", settle=0.6)
        lab.run("ping -c 1 -W 2 192.168.60.5 >/dev/null 2>&1", settle=2.5)
        lab.run("sudo dmesg -c | grep -E '10\\.9\\.|192\\.168\\.' | head -4", settle=1.2)

        lab.shot("netsec4/13-task1b-hooks")
        lab.run("sudo rmmod seedFilter_done", settle=0.8)
    finally:
        lab.close()


def main():
    os.makedirs(os.path.join(_ROOT, "screenshots", "netsec4"), exist_ok=True)
    step = (sys.argv[1] if len(sys.argv) > 1 else "all").lower()
    if step in ("up", "all"):
        up()
    if step in ("reset",):
        reset_all()
        return
    if step in ("p1", "all"):
        reset_all()
        phase1()
    if step in ("p2", "all"):
        _push_burst()
        reset_all()
        phase2()
    if step in ("p3", "all"):
        reset_all()
        phase3()
    if step in ("p6",):
        shot_conntrack()
    if step in ("p5",):
        _push_burst()
        reset_all()
        shot_nth()
    if step in ("p4", "all"):
        phase4()
    print("[done] exp4 %s" % step)


if __name__ == "__main__":
    main()
