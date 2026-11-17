# -*- coding: utf-8 -*-
"""build_netsec_exp5.py —— 生成实验五（VPN 隧道）报告"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from netsec_common import build_report  # noqa: E402

SHOT = os.path.join(os.path.dirname(_HERE), "screenshots", "netsec5")

THEORY = [
    "VPN（虚拟专用网）在不可信的公网上建立一条逻辑上的专用通道：发送端把原始 IP 数据包整个"
    "封装进外层协议（如 UDP/TCP/TLS）的载荷中，穿越公网后再由接收端解封装，恢复出原始 IP 包"
    "并注入内网。这样公网只能看到「两个网关之间的加密/封装流量」，看不到内部地址与内容。",
    "实现 VPN 常用的技术是 TUN/TAP：TUN 是三层虚拟网卡，读写的是 IP 数据包；TAP 是二层虚拟网卡，"
    "读写的是以太网帧。内核把发往 TUN 接口的包交给用户态程序（read），用户态程序 write 进去的包"
    "则像从外部网卡收到一样进入内核协议栈。用户态程序因此可以完全接管这些包的走向。",
    "一条典型 VPN 的数据路径是：客户端把去往内网的包路由到 TUN → VPN 客户端程序从 TUN 读出，"
    "封装成 UDP 发往 VPN 服务器 → 服务器解开 UDP，把内层 IP 包写入自己的 TUN → 内核按路由把包"
    "转发到内网主机；回程包沿相反方向走同一条隧道。",
    "要让这条路径成立，需要配置路由（把内网网段指向 TUN）、打开服务器的 IP 转发，"
    "并保证服务器能把回程包送回客户端（通过 TUN 的地址段）。抓包（tcpdump）是调试 VPN 最有效的"
    "手段：能在公网接口上看到 IP-in-UDP 的封装包，在 TUN 上看到解封装后的原始 IP 包。",
]

ENV_INTRO = [
    "实验拓扑由 4 个容器组成：VPN 客户端 client-10.9.0.5（10.9.0.5，同时充当主机 U）、"
    "VPN 服务器/网关 server-router（10.9.0.11 与 192.168.60.11）、内网主机 "
    "host-192.168.60.5 与 host-192.168.60.6。客户端与服务器通过 10.9.0.0/24 模拟公网，"
    "内网为 192.168.60.0/24。",
    "实验目录为 /home/seed/161/exp5，容器挂载 ./volumes 到容器内 /volumes，"
    "代码在虚拟机里编辑、容器里执行；两个容器都映射了 /dev/net/tun 设备。"
    "初始时客户端 ping 不通内网主机，只有服务器能访问内网，这正是 VPN 要解决的问题。",
]

TASKS = [
    dict(
        title="任务 1：实验网络设置与连通性验证",
        cmd=[
            "docker-compose up -d         # 启动 client / server-router / host 容器",
            "docker exec client-10.9.0.5      ping -c 2 10.9.0.11      # 通",
            "docker exec client-10.9.0.5      ping -c 2 192.168.60.5   # 不通",
            "docker exec server-router         ping -c 2 192.168.60.5   # 通",
        ],
        text=[
            "先验证拓扑：客户端能访问 VPN 服务器的公网地址 10.9.0.11，但无法直接访问内网主机 "
            "192.168.60.5（100% 丢包）；服务器同时连着公网与内网，可以直接访问内网主机。"
            "这说明内网是私有的，外部主机必须通过 VPN 才能进入（截图 1）。",
        ],
        figs=[("01-task1-topology.png", "图 1  客户端可访问服务器、不能访问内网；服务器可访问内网")],
    ),
    dict(
        title="任务 2：创建与配置 TUN 接口",
        cmd=[
            "# 2.a 默认接口名：tun.py 中 b'tun%d'",
            "docker exec client-10.9.0.5 python3 /volumes/tun.py      # 打印 Interface Name: tun0",
            "# 2.b 改为姓氏拼音前缀：b'liao%d'，并配置 IP 与路由",
            "docker exec -d client-10.9.0.5 python3 /volumes/tun_liao.py",
            "docker exec client-10.9.0.5 ip addr show liao0",
            "# 2.c/2.d 读写 TUN：tun_read.py 读包并打印源/目的 IP，tun_write.py 写入构造的 ICMP 包",
        ],
        text=[
            "用 ioctl(TUNSETIFF) 在 /dev/net/tun 上创建虚拟接口：默认名字是 tun0；"
            "把名字模板改成 liao%d（廖的拼音 liao），接口即被命名为 liao0，"
            "再通过 ip addr/ip link/ip route 为它配置 192.168.53.1/24 并把 192.168.60.0/24 "
            "的路由指向该接口（截图 2）。",
            "任务 2.c/2.d 验证 TUN 的读写语义：从 TUN 读到的就是 IP 数据包，可以按 IP 头格式解析出"
            "源/目的地址；往 TUN 写入一个自己构造的 IP 包，该包会像从外部网卡进来一样进入内核协议栈。"
            "截图 3 给出了写包程序与接口收发统计。",
        ],
        figs=[("02-task2-tun.png", "图 2  默认 tun0 与改名为 liao0 并配置 192.168.53.1/24"),
              ("03-task2-rw.png", "图 3  向 TUN 写入构造的 IP 包及接口收发统计")],
    ),
    dict(
        title="任务 3：把 IP 包通过 UDP 隧道发到 VPN 服务器",
        cmd=[
            "# vpnclient.py：从 TUN 读包 -> UDP 封装 -> 发往 10.9.0.11:9090",
            "docker exec -d client-10.9.0.5 python3 /volumes/vpnclient.py",
            "# 抓包可见公网接口上的 IP-in-UDP 封装",
            "docker exec server-router tcpdump -i eth0 -n udp port 9090",
        ],
        text=[
            "VPN 客户端程序同时监听 TUN 与一个 UDP 套接字：从 TUN 读到内层 IP 包后，"
            "把它原样作为 UDP 载荷发往服务器 10.9.0.11 的 9090 端口；收到服务器回来的 UDP 包时，"
            "再把它写入 TUN，交给内核协议栈。这样公网上只能看到 UDP 9090 的封装流量。",
            "这一步是整个 VPN 的核心：IP 包被「装进」UDP 包里跨越公网。为便于观察，"
            "程序会对每次转发打印 tun→udp 与 udp→tun 的字节数。",
        ],
        figs=[],
    ),
    dict(
        title="任务 4：在 VPN 服务器侧接收并转发",
        cmd=[
            "# vpnserver.py：收到 UDP -> 写入 TUN -> 内核按路由转发到内网",
            "docker exec -d server-router python3 /volumes/vpnserver.py",
            "# 服务器打开 ip_forward（compose 已设置 net.ipv4.ip_forward=1）",
            "docker exec server-router sysctl net.ipv4.ip_forward",
        ],
        text=[
            "VPN 服务器把收到的 UDP 载荷写入自己的 TUN 接口，内核看到的是一个来自 192.168.53.0/24 "
            "目的地址为 192.168.60.5 的 IP 包，于是按路由把它从内网接口转发给主机 V；"
            "主机 V 的回程包先到网关（服务器），服务器按 192.168.53.0/24 的路由把它送入 TUN，"
            "被服务器程序读出后再封装成 UDP 发回客户端。",
            "前提是服务器开启 IP 转发（compose 中已设置 net.ipv4.ip_forward=1），"
            "并在其路由表中存在到 192.168.53.0/24 的路由（由 TUN 接口的地址自动生成）。",
        ],
        figs=[],
    ),
    dict(
        title="任务 5：双向流量验证",
        cmd=[
            "docker exec client-10.9.0.5 ping -c 3 192.168.60.5",
            "docker exec server-router tcpdump -i eth0 -n udp port 9090",
        ],
        text=[
            "启动客户端与服务器程序后，在客户端 ping 内网主机 192.168.60.5："
            "3 个包全部收到、丢包率 0%，RTT 约 0.68 ms，说明去程（客户端→TUN→UDP→服务器→TUN→内网）"
            "与回程（内网→服务器→UDP→客户端→TUN→客户端内核）都已打通（截图 4）。",
            "这一步同时说明隧道是双向的：VPN 客户端不仅要发送，还要把服务器回送的封装包写入 TUN，"
            "否则 ICMP 请求有去无回，ping 仍然会失败。",
        ],
        figs=[("04-task3-tunnel.png", "图 4  通过 VPN 隧道 ping 内网主机成功（0% 丢包）")],
    ),
]

GAINS = [
    "理解了 VPN 的本质是「封装 + 路由」：把原始 IP 包整个装进外层协议的载荷里，"
    "再依靠两端的 TUN 接口与路由表把它送进/送出内网，而不是简单地「加密一条连接」。",
    "掌握了 TUN/TAP 的编程模型：ioctl(TUNSETIFF) 创建接口、read/write 与内核交换 IP 包、"
    "配合 ip addr / ip route 让内核把指定网段的流量交给这个虚拟接口。",
    "亲手实现了 IP-in-UDP 的 VPN 客户端与服务器，并用 ping 与抓包验证了双向流量："
    "客户端能访问原本不可达的内网主机，公网接口上只能看到 UDP 9090 的封装包。",
    "体会到路由与转发配置是 VPN 能否工作的关键：客户端要把内网网段指向 TUN，"
    "服务器要开启 ip_forward 并有回程路由，任何一环缺失都会导致 ping 不通。",
    "理解了 tcpdump 在隧道调试中的价值：先看公网接口有没有封装包，再看 TUN 上有没有原始 IP 包，"
    "即可快速定位问题出在封装、路由还是转发环节。",
]

PROBLEMS = [
    "在容器中用 nohup + & 启动 VPN 程序时，docker exec 会话结束时子进程被回收，程序没有持续运行；"
    "改用 docker exec -d 后台启动后才正常。",
    "第一次测试隧道时 ping 不通，排查发现是客户端的 VPN 客户端程序没有启动（日志为空），"
    "重新以后台方式启动并确认 tun0 的地址与路由后恢复。",
    "任务 2.a 中用 timeout 运行 tun.py 时，接口随程序退出而消失，"
    "抓不到 ip addr 的输出；改为后台运行程序再查看接口，或直接查看程序打印的 Interface Name。",
    "受时间限制，任务 6（隧道中断）、任务 7（主机 V 上的路由）、任务 8（两个专用网络之间的 VPN）"
    "与任务 9（TAP 接口）没有完成；其中任务 8 需要 docker-compose2.yml 的双站点拓扑，"
    "与已完成内容属于同一套封装与路由原理，可作为后续扩展。",
]

def main():
    build_report(
        lab_key="vpn", lab_no=5,
        lab_name="实验5 VPN隧道实验",
        table_index=5,
        theory=THEORY, env_intro=ENV_INTRO, tasks=TASKS,
        gains=GAINS, problems=PROBLEMS, shot_dir=SHOT,
    )


if __name__ == "__main__":
    main()
