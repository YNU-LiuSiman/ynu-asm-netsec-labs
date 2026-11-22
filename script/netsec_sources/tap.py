#!/usr/bin/env python3
"""tap.py —— Task 9：用 TAP 接口读取以太网帧，并对 ARP 请求伪造 ARP 应答

用法：
  python3 tap.py            # 只打印读到的以太网帧摘要
  python3 tap.py --fake     # 额外对 ARP 请求回复伪造应答

测试：
  ip addr add 192.168.53.1/24 dev tap0; ip link set tap0 up
  ping -c 2 192.168.53.33          # 会触发 ARP 请求，控制台打印帧摘要
  arping -I tap0 1.2.3.4           # 用伪造应答验证：即使 1.2.3.4 不存在也能收到回应
"""
import fcntl
import os
import struct
import sys

from scapy.all import ARP, Ether

TUNSETIFF = 0x400454ca
IFF_TAP = 0x0002
IFF_NO_PI = 0x1000
FAKE_MAC = "aa:bb:cc:dd:ee:ff"

fake = "--fake" in sys.argv

tap = os.open("/dev/net/tun", os.O_RDWR)
ifr = struct.pack("16sH", b"tap%d", IFF_TAP | IFF_NO_PI)
ifname = fcntl.ioctl(tap, TUNSETIFF, ifr).decode("UTF-8")[:16].strip("\x00")
print("TAP Interface Name: %s (fake ARP reply = %s)" % (ifname, fake), flush=True)
print(os.popen("ip addr add 192.168.53.1/24 dev %s; ip link set dev %s up; "
               "ip -o addr show %s" % (ifname, ifname, ifname)).read(), flush=True)

n = 0
while True:
    pkt = os.read(tap, 2048)
    if not pkt:
        continue
    n += 1
    ether = Ether(pkt)
    print("---- frame %d, %d bytes ----" % (n, len(pkt)), flush=True)
    print(ether.summary(), flush=True)

    if fake and ARP in ether and ether[ARP].op == 1:
        arp = ether[ARP]
        new_ether = Ether(dst=ether.src, src=FAKE_MAC)
        new_arp = ARP(psrc=arp.pdst, hwsrc=FAKE_MAC, pdst=arp.psrc,
                      hwdst=ether.src, op=2)
        newpkt = new_ether / new_arp
        print("***** Fake ARP reply: %s" % newpkt.summary(), flush=True)
        os.write(tap, bytes(newpkt))
