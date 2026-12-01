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
    dict(
        title="任务 6：隧道中断实验",
        cmd=[
            "# 终端里通过隧道 telnet 到 host V，保持连接",
            "docker exec -it client-10.9.0.5 telnet 192.168.60.5",
            "# 掐断客户端一侧的隧道",
            "docker exec client-10.9.0.5 pkill -f 'python3 /volumes/vpn_tunnel.py'",
            "# 恢复隧道（重新运行 vpn_tunnel.py 并配置 TUN 与路由）",
        ],
        text=[
            "先在真实终端里通过隧道 telnet 到内网主机并登录成功（截图 5），输入 echo before-break-161 "
            "可以看到正常回显（截图 6）。然后从另一侧掐断客户端隧道进程，再输入字符："
            "**屏幕上没有任何回显**，截图 7 与截图 6 的字节数完全相同（106279），"
            "说明画面一个像素都没变（截图 7、图 8）。继续输入也不会出现内容（截图 8 同样 106279 字节）。",
            "为排除「输入根本没进终端」这种假象，另做了一次可记录的 TCP 会话验证："
            "客户端与内网主机建立长连接，每 4 秒发一条 PKT-n，中途掐断隧道再恢复。"
            "服务端日志显示 PKT-1～PKT-5 每 4 秒准时到达，隧道中断期间客户端仍「发送成功」"
            "PKT-6/7/8（写入本地 socket 缓冲），隧道恢复后服务端**一次收到 "
            "PKT-6\nPKT-7\nPKT-8**（时间戳 08:54:12，距发送已过 13 秒），最后由客户端正常 close，"
            "服务端记录 client closed。",
            "结论：隧道中断时，TCP 连接本身**不会断开**——三次握手建立的连接由两端内核维护，"
            "与数据能否通过无关；应用层 write 也照样返回成功（数据进入发送缓冲）。"
            "真正发生的是数据包被丢弃，导致没有回显、对端收不到数据。"
            "隧道恢复后，TCP 的重传机制把积压数据按原顺序补发，因此连接看上去「自己恢复了」，"
            "迟到的命令会一次性全部执行并回显。若中断时间超过内核重传超时"
            "（或 telnetd 的 60 秒登录超时），连接才会真正被重置。",
        ],
        figs=[("05-task6-telnet-connected.png", "图 5  通过隧道 telnet 登录内网主机成功"),
              ("06-task6-before-break.png", "图 6  隧道正常时输入命令有回显"),
              ("07-task6-during-break.png", "图 7  隧道中断后输入无回显（与图 6 画面完全一致）"),
              ("09-task6-after-restore.png", "图 8  隧道恢复后画面变化，之前输入的内容一并出现")],
    ),
    dict(
        title="任务 7：主机 V 上的路由实验",
        cmd=[
            "docker exec host-192.168.60.5 ip route            # 有默认路由 via 192.168.60.11",
            "docker exec host-192.168.60.5 ip route del default",
            "docker exec host-192.168.60.5 ip route add 192.168.53.0/24 via 192.168.60.11",
        ],
        text=[
            "真实 VPN 中回程流量必须沿同一隧道返回，因此内网主机的路由表必须能把发往隧道对端的包"
            "送回 VPN 服务器。本实验的简化处在于主机 V 有一条默认路由（via 192.168.60.11），"
            "所以回程包天然会回到服务器。",
            "实验分三步验证（截图 9、图 10）：第一步保留默认路由，客户端 ping 主机 V 正常（0% 丢包）；"
            "第二步删除默认路由且不加具体路由，此时主机 V 的表中只剩 192.168.60.0/24 直连，"
            "回程包（目的 192.168.53.1）无路可走，客户端 ping **100% 丢包**；"
            "第三步添加 192.168.53.0/24 via 192.168.60.11，回程包重新有了出口，"
            "ping 恢复正常（3 发 3 收、0% 丢包）。",
            "这一步说明：VPN 只解决了「封装与解封装」，能不能通还取决于两端内网的路由表——"
            "主机 V 必须知道「去往隧道对端网段的包交给 VPN 服务器」，"
            "在真实拓扑里这条路由往往需要手工配置，而不是靠默认路由碰巧成立。",
        ],
        figs=[("10-task7-no-route.png", "图 9  删除默认路由后回程无路可走，客户端 ping 100% 丢包"),
              ("11-task7-specific-route.png", "图 10  添加 192.168.53.0/24 via 192.168.60.11 后恢复正常")],
    ),
    dict(
        title="任务 8：两个专用网络之间的 VPN",
        cmd=[
            "docker-compose -f docker-compose2.yml up -d",
            "# 站点B网关（10.9.0.11）作 server：--tun-ip 192.168.53.2/24 --route 192.168.50.0/24",
            "# 站点A网关（10.9.0.12）作 client：--peer 10.9.0.11:9090 --route 192.168.60.0/24",
        ],
        text=[
            "用 docker-compose2.yml 换成双站点拓扑：站点 A 为 192.168.50.0/24（网关 10.9.0.12 / "
            "192.168.50.12），站点 B 为 192.168.60.0/24（网关 10.9.0.11 / 192.168.60.11），"
            "两个站点只能通过 10.9.0.0/24 这个「互联网」相连。",
            "先验证 baseline：站点 A 主机 ping 站点 B 主机 100% 丢包，但各自能 ping 自己的网关、"
            "两个网关之间也能互通（截图 11）——这正是需要 VPN 的场景。"
            "然后复用前面写的 vpn_tunnel.py：站点 B 网关作 server、站点 A 网关作 client，"
            "两端分别把对端网段（192.168.50.0/24 与 192.168.60.0/24）路由到 tun0（截图 12）。",
            "结果双向互通：站点 A 主机 ping 站点 B 主机 3 发 3 收、0% 丢包；"
            "反向由站点 B 主机 ping 站点 A 主机同样 0% 丢包（截图 13）。",
            "隧道证据：在站点 B 网关的公网接口上抓包，只能看到 "
            "10.9.0.12.9090 > 10.9.0.11.9090: UDP, length 84 这样的封装包（截图 14）；"
            "而隧道日志里记录的内层地址是 192.168.50.5 -> 192.168.60.5，"
            "即真实的站点间流量。公网看不到 192.168.50/24 与 192.168.60/24 的任何地址，"
            "证明两个私有网络之间的通信确实全部经过 VPN 隧道。",
        ],
        figs=[("14-task8-baseline.png", "图 11  baseline：两站点无法互通，但各自网关可达"),
              ("15-task8-routes.png", "图 12  两端网关把对端网段路由到 tun0"),
              ("16-task8-ping-both-ways.png", "图 13  建立隧道后两个私有网络双向互通（0% 丢包）"),
              ("17-task8-tcpdump.png", "图 14  公网接口上只有 IP-in-UDP 封装包，证明流量走隧道")],
    ),
    dict(
        title="任务 9：用 TAP 接口实验",
        cmd=[
            "# tap.py：IFF_TAP 创建 tap0，用 scapy Ether() 解析读到的帧",
            "python3 /volumes/tap.py --fake",
            "arping -c 2 -I tap0 1.2.3.4      # 1.2.3.4 并不存在",
        ],
        text=[
            "把创建接口的类型从 IFF_TUN 换成 IFF_TAP，其余代码不变。此时从接口读到的不再是"
            "「裸 IP 包」，而是完整的以太网帧，用 scapy 的 Ether() 解析后可以看到 MAC 头与 ARP 等"
            "二层内容（截图 15）。",
            "实验中 tap.py 抓到的是 ARP 请求帧：Ether / ARP who has 1.2.3.4 says 192.168.53.1 / "
            "Padding，长度 58 字节；这说明 TAP 的内核端挂在 MAC 层，能拿到 TUN 拿不到的 ARP 帧。",
            "在此基础上实现伪造 ARP 应答：判断帧里是否 ARP 且 op==1（请求），"
            "若是则构造 Ether(dst=原发送者, src=aa:bb:cc:dd:ee:ff) / ARP(op=2, psrc=请求的目标 IP, "
            "hwsrc=伪造 MAC) 写回 TAP。",
            "验证效果：用 arping 询问一个根本不存在的地址 1.2.3.4，结果收到 "
            "42 bytes from aa:bb:cc:dd:ee:ff (1.2.3.4)，2 发 2 收、0% unanswered（截图 16）。"
            "这说明伪造的 ARP 应答生效——主机「以为」1.2.3.4 就在链路上。"
            "这正是 ARP 欺骗/中间人攻击的原理基础。",
        ],
        figs=[("12-task9-tap-ping.png", "图 15  TAP 接口读到带 MAC 头的以太网帧"),
              ("13-task9-tap-arping.png", "图 16  arping 不存在的 1.2.3.4 却收到伪造应答")],
    ),
]

# 按 SEED 手册要求，把「关键代码段」挂到对应任务上（见 netsec_code.py）
from netsec_code import attach as _attach_code  # noqa: E402
_attach_code("exp5", TASKS)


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
    "用 docker exec -d bash -c 'pkill -f vpn_tunnel; python3 ...' 一次性「清理+启动」时，"
    "pkill -f 会匹配到自己所在的这行 bash 命令行（其中含 vpn_tunnel 字样），把自身杀掉，"
    "导致 python3 根本没执行、隧道起不来；改为「先单独 pkill，再单独启动」两步后解决。",
    "用裸 socket 连 telnetd 时一直没有输出，原因是 telnetd 先发 IAC 协商字节（\\xff\\xfd\\x18 等），"
    "不回应协商就收不到 login 提示；改用 telnetlib 让其自动处理协商后正常。",
    "第一次做任务 6 验证时时序没对齐：脚本执行太快，隧道还没断就已经读完了，所有命令都在同一秒完成；"
    "在「发命令」与「读响应」之间显式 sleep，并在外部按固定时间点掐断/恢复隧道后才观察到预期现象。",
    "任务 7 第一次验证时「删掉默认路由后 ping 仍然通」，原因是上一步留下的具体路由 "
    "192.168.53.0/24 还在表里；必须先把具体路由删掉再删默认路由，才能看到回程无路可走的现象。",
    "任务 9 的 tap.py 最初写成 from scapy.all import ... bytes ...，scapy 并没有导出 bytes，"
    "导致 ImportError；删除该无用导入后正常（Python 内置 bytes 仍然可用）。",
    "telnet 的回显依赖对端（远端回显），隧道中断时本地输入的字符不会显示在屏幕上，"
    "容易被误认为「键盘输入没生效」；因此另外用一个带时间戳的 TCP 长连接会话做对照，"
    "用服务端日志确认「数据确实是在恢复后才集中到达」，两种观察互相印证。",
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
