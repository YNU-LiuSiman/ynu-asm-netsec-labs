#!/usr/bin/env python3
# Task 2.c: read IP packets from the TUN interface
import fcntl, struct, os, time
TUNSETIFF = 0x400454ca; IFF_TUN = 0x0001; IFF_NO_PI = 0x1000
tun = os.open("/dev/net/tun", os.O_RDWR)
ifname = fcntl.ioctl(tun, TUNSETIFF, struct.pack('16sH', b'tun%d', IFF_TUN | IFF_NO_PI)).decode()[:16].strip("\x00")
os.system("ip addr add 192.168.53.1/24 dev %s; ip link set dev %s up" % (ifname, ifname))
print("Interface Name:", ifname, flush=True)
while True:
    pkt = os.read(tun, 2048)
    print("Read %d bytes from %s" % (len(pkt), ifname), flush=True)
    print("   source IP: %d.%d.%d.%d" % tuple(pkt[12:16]), flush=True)
    print("   dest   IP: %d.%d.%d.%d" % tuple(pkt[16:20]), flush=True)
