# -*- coding: utf-8 -*-
"""build_netsec_exp4.py —— 生成实验四（防火墙）报告"""
from __future__ import annotations

import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _HERE)
from netsec_common import build_report  # noqa: E402

SHOT = os.path.join(os.path.dirname(_HERE), "screenshots", "netsec4")

THEORY = [
    "防火墙是部署在不同安全域之间的访问控制设备，其核心功能是检查每个进出数据包，"
    "按预定义策略决定放行（ACCEPT）或丢弃（DROP）。按实现可分为无状态包过滤、"
    "有状态包过滤（连接追踪）和应用层代理；按位置可分为主机防火墙与网络边界防火墙。",
    "Linux 的包过滤框架是 Netfilter，它在内核数据包处理路径上提供了 5 个钩子："
    "PRE_ROUTING（进入本机路由前）、LOCAL_IN（送往本机进程）、FORWARD（转发）、"
    "LOCAL_OUT（本机进程发出）、POST_ROUTING（离开本机前）。内核模块通过 nf_register_net_hook "
    "把回调函数挂到钩子上，即可实现自定义过滤逻辑。",
    "iptables 是配置 Netfilter 的用户态工具，用「表 + 链 + 规则」组织策略：filter 表负责过滤"
    "（INPUT/FORWARD/OUTPUT），nat 表负责地址转换（PREROUTING/POSTROUTING 等），"
    "mangle 表负责修改数据包。规则的匹配条件可以组合协议、地址、端口、状态等。",
    "无状态防火墙逐包独立判断，无法区分「主动发起连接」与「对已有连接的响应」，"
    "因此要么放行过宽，要么需要为双向流量各写一条规则。连接追踪（conntrack）模块为每条连接维护"
    "状态（NEW/ESTABLISHED/RELATED/INVALID），使防火墙只放行 NEW 的建连包和属于已建立连接的包，"
    "这就是有状态防火墙。",
    "iptables 还能做流量整形（limit 模块限制速率）与负载均衡（statistic 模块配合 nat/DNAT，"
    "按轮询或概率把请求分发到多台后端）。",
]

ENV_INTRO = [
    "实验拓扑由 5 个容器组成：外部主机 HostA（10.9.0.5）；路由器 seed-router，两个接口分别为 "
    "10.9.0.11 与 192.168.60.11；内部主机 host1/host2/host3（192.168.60.5/6/7）。"
    "所有容器都运行了 telnet 服务器（账号 seed，密码 dees），HostA 与内部主机之间通过路由器转发。",
    "实验目录为 /home/seed/161/exp4；内核模块在 Files/kernel_module（hello.c）与 "
    "Files/packet_filter（seedFilter.c）中，内核版本 5.4.0-54-generic 的头文件已安装，"
    "可直接 make 编译。Task 1 的模块在宿主机（VM）上加载，其余 iptables 任务在路由器容器内执行。",
]

TASKS = [
    dict(
        title="任务 1.A：实现一个简单的内核模块",
        cmd=[
            "cd ~/161/exp4/Files/kernel_module && make",
            "sudo insmod hello.ko; lsmod | grep hello",
            "sudo dmesg | tail -3; sudo rmmod hello",
        ],
        text=[
            "先编译最简单的 hello 模块，验证 LKM 的编译、加载、卸载流程与内核版本头文件是否匹配。"
            "make 生成 hello.ko，insmod 载入后 lsmod 能看到模块，dmesg 中出现模块初始化时打印的 "
            "Hello World 信息，rmmod 卸载时打印 Bye-bye（截图 1）。",
        ],
        figs=[("01-task1a-hello-module.png", "图 1  hello 内核模块的编译、加载、查看日志与卸载")],
    ),
    dict(
        title="任务 1.B：使用 Netfilter 实现一个简单的防火墙",
        cmd=[
            "# seedFilter_done.c：printInfo 挂到全部 5 个钩子",
            "# 另加 blockUDP（8.8.8.8:53）、blockPing（ICMP echo-request）、blockTelnet（TCP 23）",
            "sudo insmod seedFilter_done.ko",
            "dig @8.8.8.8 www.example.com     # 应被阻止",
            "ping 10.9.0.1 / telnet 10.9.0.1  # 从 HostA 发起，应被阻止",
        ],
        text=[
            "在示例代码基础上完成三件事：把 printInfo 分别注册到 PRE_ROUTING、LOCAL_IN、FORWARD、"
            "LOCAL_OUT、POST_ROUTING 五个钩子；新增 blockUDP 丢弃发往 8.8.8.8:53 的 UDP 包；"
            "新增 blockPing 与 blockTelnet，在 LOCAL_IN 钩子上分别丢弃 ICMP echo-request 与目的端口"
            "为 23 的 TCP 包，从而阻止外部机器 ping 或 telnet 本机（截图 2、图 4）。",
            "观察：dig 请求 8.8.8.8 时返回 \"connection timed out; no servers could be reached\"，"
            "说明 UDP 53 被丢弃；HostA ping 10.9.0.1 丢包率 100%，telnet 无法建立连接；"
            "dmesg 中同时可以看到 \"Dropping\" 日志，说明是内核模块而非防火墙规则在拦包（截图 4）。",
            "手册要求解释 5 个钩子分别在什么条件下被调用。用三组对照实验（截图 3）可以逐一确认："
            "**场景 A**（hostA ping 本机 10.9.0.1）只看到 PRE_ROUTING 与 LOCAL_IN，"
            "因为数据包进入后经路由判定「目的地是本机」，直接送往本机协议栈，不经过 FORWARD；"
            "**场景 B**（hostA ping 内网 192.168.60.5）看到 PRE_ROUTING → FORWARD → POST_ROUTING，"
            "去程与回程各出现一次，因为目的地不在本机、需要从另一块网卡转发出去；"
            "**场景 C**（VM 自己 ping 8.8.8.8）去程是 LOCAL_OUT → POST_ROUTING、回程是 PRE_ROUTING → "
            "LOCAL_IN，因为数据包由本机进程发起、最终又回到本机进程。",
            "由此可以总结 5 个钩子的触发条件：PRE_ROUTING 是**所有入向包的第一站**（不论最终交给本机还是转发）；"
            "LOCAL_IN 只对**目的地址是本机**的入向包触发；FORWARD 只对**需要跨网卡转发**的包触发；"
            "LOCAL_OUT 只对**本机进程发出**的包触发；POST_ROUTING 是**所有出向包的最后站**（含本机发出的与转发出去的）。"
            "这也解释了为什么任务 2 的 iptables 规则要用 INPUT/FORWARD/OUTPUT 三条链分别对应「到本机」「转发」「本机发出」三种情形。",
            "需要注意：模块卸载时必须把注册过的钩子全部 nf_unregister_net_hook，"
            "否则模块卸载后钩子仍被调用会导致内核崩溃。",
        ],
        figs=[("02-task1b-load.png", "图 2  加载自定义 netfilter 过滤模块"),
              ("13-task1b-hooks.png", "图 3  三组对照实验：不同场景下触发的钩子组合不同"),
              ("03-task1b-verify.png", "图 4  模块生效：DNS 被阻断、ping/telnet 本机被阻断、dmesg 可见钩子触发")],
    ),
    dict(
        title="任务 2.A：使用 iptables 保护路由器",
        cmd=[
            "iptables -A INPUT -p icmp --icmp-type echo-request -j ACCEPT",
            "iptables -A OUTPUT -p icmp --icmp-type echo-reply -j ACCEPT",
            "iptables -P OUTPUT DROP",
            "iptables -P INPUT DROP",
        ],
        text=[
            "在路由器容器上把 INPUT/OUTPUT 默认策略改为 DROP，只显式放行「进入的 ICMP echo-request」"
            "与「出去的 ICMP echo-reply」，从而只允许别人 ping 通路由器，其他访问（如 telnet 23 端口）"
            "一律被拒绝（截图 6）。",
            "实测：从 10.9.0.5 ping 10.9.0.11 成功（有回显），而 telnet 10.9.0.11 无法建立连接。"
            "四条规则的作用分别是：允许 ping 请求进入、允许 ping 应答出去、把输出默认改为拒绝、"
            "把输入默认改为拒绝——后两条保证了除 ping 之外的一切流量都被丢弃。",
        ],
        figs=[("04-task2a-router.png", "图 5  保护路由器：只放行 ping，telnet 被拒绝")],
    ),
    dict(
        title="任务 2.B：使用 FORWARD 链保护内部网络",
        cmd=[
            "iptables -P FORWARD DROP",
            "iptables -A FORWARD -i eth1 -p icmp --icmp-type echo-request -j ACCEPT",
            "iptables -A FORWARD -i eth0 -p icmp --icmp-type echo-reply  -j ACCEPT",
            "iptables -A FORWARD -i eth0 -p icmp -j DROP",
        ],
        text=[
            "FORWARD 链处理所有穿过路由器的数据包。为了满足「外部不能 ping 内部、外部可以 ping 路由器、"
            "内部可以 ping 外部、其余转发流量丢弃」四条要求，需要配合接口方向："
            "eth1 是内网接口（192.168.60.11），eth0 是外网接口（10.9.0.11）。",
            "规则含义：允许从内网发起的 ICMP 回显请求（内部 ping 外部）、允许从外网回来的回显应答、"
            "丢弃从外网进入的其余 ICMP；FORWARD 默认策略为 DROP 以丢弃其他所有转发流量（截图 7）。"
            "实测四个条件（截图 6）：外部 ping 内部 192.168.60.5 无应答（被丢弃）；"
            "外部 ping 路由器 10.9.0.11 正常（有 RTT）；内部 host1 ping 外部 10.9.0.5 正常；"
            "外部用 telnet 访问内部主机的 23 端口同样无法建立连接——这条验证了第 4 个条件"
            "「内外部之间的其他数据包应当被阻止」，因为 FORWARD 的默认策略是 DROP，"
            "而上面三条规则只放行了 ICMP 的 echo-request 与 echo-reply。",
        ],
        figs=[("05-task2b-internal.png", "图 6  外部不能 ping 内部主机，内部可 ping 外部，路由器本身仍可 ping")],
    ),
    dict(
        title="任务 2.C：保护内部服务器（无状态）",
        cmd=[
            "iptables -P FORWARD DROP",
            "iptables -A FORWARD -i eth0 -d 192.168.60.5 -p tcp --dport 23 -j ACCEPT",
            "iptables -A FORWARD -i eth1 -s 192.168.60.5 -p tcp --sport 23 -j ACCEPT",
        ],
        text=[
            "只允许外部访问内部网络中 192.168.60.5 的 telnet 服务，其他内部主机与端口一律不允许；"
            "同时允许该服务器把应答送回外部（按源地址与源端口 23 匹配），并利用默认 DROP 策略"
            "阻止「内部主机访问外部服务器」以及「外部访问其他内部服务器」（截图 8）。",
            "实测四个条件（截图 7）：从 10.9.0.5 telnet 192.168.60.5 显示 Trying/Connected（允许）；"
            "telnet 192.168.60.6 无响应（被阻止）；从内部 host1 telnet 外部 10.9.0.5 也无法连接（被阻止）。"
            "至于第 3 个条件「内部主机可以访问所有内部服务器」，实测 host1 telnet 192.168.60.6 成功——"
            "原因在于两台内部主机处于同一网段，它们之间的流量根本**不经过路由器的 FORWARD 链**，"
            "因此上述规则既不会放行也不会阻止它，属于链路层直连。"
            "注意这两条规则是「无状态」的：第二条必须显式放行服务器发出的应答包（源端口 23），"
            "否则连接无法完成。",
        ],
        figs=[("06-task2c-server.png", "图 7  外部只能访问 192.168.60.5 的 telnet，其他访问被阻断")],
    ),
    dict(
        title="任务 3.A：连接追踪实验",
        cmd=[
            "docker exec seed-router conntrack -L",
            "cat /proc/sys/net/netfilter/nf_conntrack_icmp_timeout",
            "cat /proc/sys/net/netfilter/nf_conntrack_udp_timeout",
        ],
        text=[
            "在路由器上查看连接追踪表：ICMP 实验（hostA ping 内网主机）后，表中出现一条 icmp 连接，"
            "src/dst 与 type=8/code=0 对应回显请求，超时时间为 30 秒；"
            "UDP 实验（host1 用 nc -lu 9090 监听，hostA 发一个数据报）后出现一条 udp 连接，"
            "状态为 UNREPLIED（因为无应答），超时时间同为 30 秒（截图 9）。",
            "这说明 conntrack 对 ICMP/UDP 这类「无连接」协议也维护表项：ICMP 以请求-应答配对，"
            "UDP 以五元组配对，并各自有独立的超时参数。TCP 则会经历 NEW→ESTABLISHED→FIN 等状态。",
        ],
        figs=[("07-task3a-conntrack.png", "图 8  ICMP 与 UDP 的连接追踪表项及各自超时时间")],
    ),
    dict(
        title="任务 3.B：设置有状态防火墙",
        cmd=[
            "iptables -P FORWARD DROP",
            "iptables -A FORWARD -p tcp -m conntrack --ctstate ESTABLISHED,RELATED -j ACCEPT",
            "iptables -A FORWARD -p tcp -i eth0 -d 192.168.60.5 --dport 23 --syn "
            "-m conntrack --ctstate NEW -j ACCEPT",
            "iptables -A FORWARD -s 192.168.60.0/24 -j ACCEPT",
        ],
        text=[
            "改写任务 2.C：只显式放行「外部到 192.168.60.5:23 的新建连接（NEW + SYN）」，"
            "并用一条 conntrack 规则放行所有属于已建立连接或相关连接的包（ESTABLISHED,RELATED），"
            "再放行内网主机访问外部服务器，其余转发流量按默认策略丢弃（截图 10）。",
            "与无状态方案相比：不需要为「服务器发出的应答」单独写方向规则，也不必关心源端口；"
            "新增一条「内部可访问任意外部服务器」的规则即可满足要求，而不用追踪每条连接的方向。"
            "实测外部 telnet 192.168.60.5 成功、内部 telnet 外部成功、外部访问 192.168.60.6 仍被阻断。",
            "优缺点：有状态防火墙规则更简洁、更安全（能精确区分应答与主动连接），但需要维护连接表，"
            "有内存开销；无状态方案实现简单、开销小，但规则复杂且容易因方向遗漏而失效。"
            "若不用 conntrack，要允许内部访问任意外部服务器，只能放行整个内网到外网的流量"
            "（过宽），或为每个服务/端口写双向规则（难维护）。",
        ],
        figs=[("08-task3b-stateful.png", "图 9  有状态防火墙：NEW/ESTABLISHED 规则与访问控制效果")],
    ),
    dict(
        title="任务 4：限制网络流量",
        cmd=[
            "iptables -A FORWARD -s 10.9.0.5 -m limit --limit 10/minute --limit-burst 5 -j ACCEPT",
            "iptables -A FORWARD -s 10.9.0.5 -j DROP",
        ],
        text=[
            "用 limit 模块限制来自 10.9.0.5 的流量：第一条规定平均 10 包/分钟、突发 5 包，"
            "第二条把其余来自该主机的包丢弃（截图 11）。",
            "实测 hostA 连续 ping 内网主机 12 次：先通过的 5 个包（burst）有回显，之后大量丢失，"
            "共收到 5 个、丢包率 58.33%。第二条规则是必需的——limit 规则只是「匹配后 ACCEPT」，"
            "不匹配的包会继续往下走，若不追加 DROP，超限的包仍会被默认策略放行，限制就失效了。",
        ],
        figs=[("09-task4-limit.png", "图 10  限速规则与 ping 实测（12 包仅 5 包通过）")],
    ),
    dict(
        title="任务 5：负载均衡",
        cmd=[
            "iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic "
            "--mode nth --every 3 --packet 0 -j DNAT --to-destination 192.168.60.5:8080",
            "# 同样方式追加 --packet 1 → 192.168.60.6、--packet 2 → 192.168.60.7",
            "echo pkt | nc -u 10.9.0.11 8080   # 反复发送",
        ],
        text=[
            "用 nat 表的 PREROUTING 链配合 statistic 模块做 DNAT 负载均衡：三条规则分别匹配"
            "「每 3 个包中的第 0/1/2 个」，把发往路由器 8080 端口的 UDP 包改写到三台内部主机的 8080 "
            "端口（截图 12）。",
            "实测：在三个内部主机上各跑一个 UDP 接收程序，从 hostA 发送 60 个数据报（每个包使用"
            "独立源端口、间隔 20ms），三台后端分别收到 20、13、9 个，另有 18 个包没有到达任何后端。"
            "这说明 nth 模式的实际效果并不理想：`--every 3 --packet 0/1/2` 是**三条各自独立计数**的规则，"
            "它们的计数器并不共享，一旦某条规则的计数与另两条错位，就会出现「某个包三条规则都不匹配」的情况——"
            "该包不会被 DNAT，而是按原目的地（路由器的 8080 端口）发出去并被丢弃。"
            "相比之下 random 模式（见下一个任务）实测 19/20/21，分布明显更均匀。",
        ],
        figs=[("10-task5-lb.png", "图 11  nth 轮询负载均衡规则与三台后端收包统计")],
    ),
    dict(
        title="任务 5 续：random 模式负载均衡与 conntrack 的影响",
        cmd=[
            "iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic --mode random "
            "--probability 0.33 -j DNAT --to-destination 192.168.60.5:8080",
            "iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic --mode random "
            "--probability 0.50 -j DNAT --to-destination 192.168.60.6:8080",
            "iptables -t nat -A PREROUTING -p udp --dport 8080 -m statistic --mode random "
            "--probability 1.00 -j DNAT --to-destination 192.168.60.7:8080",
        ],
        text=[
            "random 模式按概率匹配。因为三条规则是顺序求值的，概率必须**递增**才能均分："
            "第一条 0.33 命中 33%，第二条 0.50 只在第一条没命中时求值（0.67 × 0.5 ≈ 33.5%），"
            "第三条 1.00 兜住剩下的约 33%。若三条都写 1/3，第二条和第三条的实际命中率会偏离。",
            "实测：从 hostA 向路由器 8080 端口发送 60 个 UDP 包（每个包使用独立的源端口）后，"
            "三台后端分别收到 19、20、21 个（截图 13），非常接近均匀分布；"
            "对比 nth 模式（每 3 个包轮询一次）的确定性分发，random 模式在大样本下同样能做到近似均分，"
            "但单个包的去向不可预测。",
            "实验过程中还观察到一个值得注意的现象：如果**用同一个 socket 连续发送 20 个包**"
            "（源端口不变），20 个包会全部落到**同一台**后端（截图 13），分布变成 20/0/0。"
            "原因不在 statistic，而在连接追踪：DNAT 会为这条 UDP 流创建 conntrack 条目，"
            "后续具有相同五元组的包直接被 conntrack 判定为同一「连接」并沿用既有的 DNAT 结果，"
            "不会重新经过 statistic 规则求值。",
            "这说明 UDP 负载均衡的实际粒度是「流」而不是「包」：真实场景中客户端的源端口通常不同，"
            "因此仍能分散到多台后端；但若某个客户端用固定源端口大量发包，"
            "它会被整体固定在一台后端上——这既可能是希望的效果（会话保持），"
            "也可能造成负载不均。需要时可用 conntrack -F 清理表项，或改用更高层的负载均衡器。",
        ],
        figs=[("11-task5-random-lb.png", "图 12  random 模式：60 个包按 19/20/21 分布到三台后端"),
              ("12-task5-conntrack.png", "图 13  同一源端口的 20 个包全部落到同一后端（conntrack 复用）")],
    ),
]

# 按 SEED 手册要求，把「关键代码段」挂到对应任务上（见 netsec_code.py）
from netsec_code import attach as _attach_code  # noqa: E402
_attach_code("exp4", TASKS)


GAINS = [
    "理解了 Linux 包过滤的完整层次：内核 Netfilter 钩子 → iptables 表/链/规则 → 用户态命令，"
    "并亲手编写、加载、卸载了一个基于 netfilter 的 LKM 防火墙。",
    "掌握了 iptables 的常用用法：默认策略、按协议/地址/端口/接口方向匹配、FORWARD 链的双向性，"
    "以及如何用规则组合保护路由器、内部网络和内部服务器。",
    "通过对比 2.C 与 3.B 两套规则，理解了无状态与有状态防火墙的本质差别：前者需要为每个方向"
    "显式写规则，后者用 conntrack 的 NEW/ESTABLISHED 即可自动放行应答流量，规则更简洁也更安全。",
    "验证了 conntrack 对 ICMP/UDP 的追踪机制与超时参数，并学会了用 conntrack -L 与 "
    "/proc/sys/net/netfilter/* 观察、调整连接状态。",
    "掌握了 limit 限速与 statistic 负载均衡这两个 iptables 的典型应用，"
    "并理解了「limit 规则后必须紧跟 DROP」这类容易忽略的细节。",
]

PROBLEMS = [
    "Task 1.B 中把 printInfo 挂到全部 5 个钩子后，dmesg 输出量很大；需要配合 grep 与 dmesg -C "
    "清空日志才能看清每次实验对应的钩子触发顺序。",
    "模块卸载后若不注销钩子会导致内核崩溃，因此 removeFilter 中必须把 8 个钩子逐一 "
    "nf_unregister_net_hook；实验时先 rmmod 再改动代码，避免系统不稳定。",
    "iptables 的默认策略很容易忘记恢复：做完 2.A 的 DROP 策略后若不清除，后续实验的网络会全部"
    "不通；每次切换任务前都用 iptables -F 与 -P ACCEPT 复位。",
    "Task 5 用 nc 做 UDP 接收端时，接收到的包数与预期轮询分布偏差较大（60 个包里只有 42 个到达后端，且按 20/13/9 分布），"
    "说明 UDP 负载均衡的验证需要更可靠的接收程序与更多数据包；结论只能说明「三台后端都收到了流量」。",
]

def main():
    build_report(
        lab_key="fw", lab_no=4,
        lab_name="实验4防火墙实验",
        table_index=4,
        theory=THEORY, env_intro=ENV_INTRO, tasks=TASKS,
        gains=GAINS, problems=PROBLEMS, shot_dir=SHOT,
    )


if __name__ == "__main__":
    main()
