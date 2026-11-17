#!/usr/bin/env python3
# Task 2.a/2.b: TUN interface named with surname pinyin prefix (liao), and set IP/up
import fcntl, struct, os, time

TUNSETIFF = 0x400454ca
IFF_TUN   = 0x0001
IFF_NO_PI = 0x1000

tun = os.open("/dev/net/tun", os.O_RDWR)
ifr = struct.pack('16sH', b'liao%d', IFF_TUN | IFF_NO_PI)
ifname = fcntl.ioctl(tun, TUNSETIFF, ifr).decode('UTF-8')[:16].strip("\x00")
print("Interface Name: {}".format(ifname), flush=True)

os.system("ip addr add 192.168.53.1/24 dev %s" % ifname)
os.system("ip link set dev %s up" % ifname)
os.system("ip route add 192.168.60.0/24 dev %s" % ifname)
print(os.popen("ip address show %s" % ifname).read(), flush=True)

while True:
    time.sleep(10)
