#!/usr/bin/env python3
# VPN client: read IP packets from tun, wrap into UDP to VPN server; and unwrap replies.
import fcntl, struct, os, socket, select, time

TUNSETIFF = 0x400454ca
IFF_TUN = 0x0001
IFF_NO_PI = 0x1000
SERVER = ("10.9.0.11", 9090)

tun = os.open("/dev/net/tun", os.O_RDWR)
ifname = fcntl.ioctl(tun, TUNSETIFF, struct.pack('16sH', b'tun%d', IFF_TUN | IFF_NO_PI)).decode()[:16].strip("\x00")
os.system("ip addr add 192.168.53.1/24 dev %s" % ifname)
os.system("ip link set dev %s up" % ifname)
os.system("ip route add 192.168.60.0/24 dev %s" % ifname)
print("VPN client on %s, tunnel to %s" % (ifname, SERVER), flush=True)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("10.9.0.5", 9090))

while True:
    r, _, _ = select.select([tun, sock], [], [])
    if tun in r:
        pkt = os.read(tun, 2048)
        sock.sendto(pkt, SERVER)
        print("tun -> udp (%d bytes)" % len(pkt), flush=True)
    if sock in r:
        pkt, addr = sock.recvfrom(2048)
        os.write(tun, pkt)
        print("udp -> tun (%d bytes) from %s" % (len(pkt), addr), flush=True)
