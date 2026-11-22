#!/usr/bin/env python3
"""vpn_tunnel.py —— 可参数化的 IP-in-UDP VPN 隧道端点（Task 3/4/5 与 Task 8 通用）

用法：
  # VPN 服务器（内网站点一侧）：
  python3 vpn_tunnel.py server --tun-ip 192.168.53.2/24 --listen 9090 --route 192.168.50.0/24
  # VPN 客户端（外网站点一侧）：
  python3 vpn_tunnel.py client --peer 10.9.0.11:9090 --local 10.9.0.12 \
          --tun-ip 192.168.53.1/24 --route 192.168.60.0/24

说明：
  * 客户端从 TUN 读包 -> UDP 封装发往 peer；收到 UDP 包 -> 写回 TUN。
  * 服务器收到 UDP -> 写入 TUN；从 TUN 读到包 -> UDP 发回最近一次的客户端地址。
  * --route 把指定的目标网段指向 TUN，使内核把该网段的包交给本程序。
  * 日志同时写到 stdout 与 /tmp/vpn_tunnel.log，便于在不同终端观察。
"""
import argparse
import fcntl
import os
import select
import socket
import struct
import sys
import time

TUNSETIFF = 0x400454ca
IFF_TUN = 0x0001
IFF_NO_PI = 0x1000

LOG = "/tmp/vpn_tunnel.log"


def log(msg):
    line = "[%s] %s" % (time.strftime("%H:%M:%S"), msg)
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def create_tun(name="tun%d"):
    tun = os.open("/dev/net/tun", os.O_RDWR)
    ifr = struct.pack("16sH", name.encode(), IFF_TUN | IFF_NO_PI)
    ifname = fcntl.ioctl(tun, TUNSETIFF, ifr).decode("UTF-8")[:16].strip("\x00")
    return tun, ifname


def ip_str(b):
    return "%d.%d.%d.%d" % tuple(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("role", choices=["client", "server"])
    ap.add_argument("--tun-ip", required=True, help="TUN 接口地址，如 192.168.53.1/24")
    ap.add_argument("--route", action="append", default=[],
                    help="把该网段路由到 TUN，可重复，如 --route 192.168.60.0/24")
    ap.add_argument("--listen", type=int, default=9090, help="服务器监听端口")
    ap.add_argument("--peer", default="", help="客户端：服务器地址 ip:port")
    ap.add_argument("--local", default="", help="客户端：本地绑定地址（可选）")
    ap.add_argument("--tun-name", default="tun%d")
    args = ap.parse_args()

    tun, ifname = create_tun(args.tun_name)
    os.system("ip addr add %s dev %s" % (args.tun_ip, ifname))
    os.system("ip link set dev %s up" % ifname)
    for r in args.route:
        os.system("ip route add %s dev %s" % (r, ifname))
    log("%s: interface %s up, addr %s, routes %s"
        % (args.role, ifname, args.tun_ip, args.route or "-"))
    log("%s: %s" % (ifname, os.popen("ip -o addr show %s" % ifname).read().strip()))

    sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    if args.role == "server":
        sock.bind(("0.0.0.0", args.listen))
        log("server: listening on UDP %d" % args.listen)
    else:
        if args.local:
            sock.bind((args.local, args.listen))
        host, port = args.peer.split(":")
        peer = (host, int(port))
        log("client: peer %s:%s" % peer)

    client_addr = None
    while True:
        r, _, _ = select.select([tun, sock], [], [])
        if tun in r:
            pkt = os.read(tun, 2048)
            if args.role == "client":
                sock.sendto(pkt, peer)
                log("tun -> udp  %3d bytes  %s -> %s (%s)"
                    % (len(pkt), ip_str(pkt[12:16]), ip_str(pkt[16:20]), peer))
            elif client_addr:
                sock.sendto(pkt, client_addr)
                log("tun -> udp  %3d bytes  %s -> %s (%s)"
                    % (len(pkt), ip_str(pkt[12:16]), ip_str(pkt[16:20]), client_addr))
            else:
                log("tun -> udp  %3d bytes (no client yet, dropped)" % len(pkt))
        if sock in r:
            pkt, addr = sock.recvfrom(2048)
            os.write(tun, pkt)
            if args.role == "server":
                client_addr = addr
            if len(pkt) >= 20:
                log("udp -> tun  %3d bytes  %s -> %s (%s)"
                    % (len(pkt), ip_str(pkt[12:16]), ip_str(pkt[16:20]), addr))
            else:
                log("udp -> tun  %3d bytes (short packet)" % len(pkt))


if __name__ == "__main__":
    main()
