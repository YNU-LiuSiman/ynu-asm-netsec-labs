#!/usr/bin/env python3
# Task 2.d: write a crafted IP packet into the TUN interface
import fcntl, struct, os, socket
TUNSETIFF = 0x400454ca; IFF_TUN = 0x0001; IFF_NO_PI = 0x1000
tun = os.open("/dev/net/tun", os.O_RDWR)
ifname = fcntl.ioctl(tun, TUNSETIFF, struct.pack('16sH', b'tun%d', IFF_TUN | IFF_NO_PI)).decode()[:16].strip("\x00")
os.system("ip addr add 192.168.53.1/24 dev %s; ip link set dev %s up" % (ifname, ifname))
print("Interface Name:", ifname, flush=True)
# 构造一个 ICMP echo 请求（从 192.168.53.1 发往 192.168.60.5）
ip_ver_ihl = 0x45; tos = 0; total_len = 84; ident = 0; frag = 0; ttl = 64
proto = 1; check = 0
src = socket.inet_aton("192.168.53.1"); dst = socket.inet_aton("192.168.60.5")
iphdr = struct.pack('!BBHHHBBH4s4s', ip_ver_ihl, tos, total_len, ident, frag, ttl, proto, check, src, dst)
icmp = struct.pack('!BBHHH', 8, 0, 0, 0, 0) + b'hello-from-161'
pkt = iphdr + icmp
os.write(tun, pkt)
print("Wrote %d bytes to %s" % (len(pkt), ifname), flush=True)
print(os.popen("ip address show %s" % ifname).read(), flush=True)
