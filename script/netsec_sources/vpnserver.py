#!/usr/bin/env python3
# VPN server: receive UDP, inject payload into tun; read tun (replies), send back to client.
import fcntl, struct, os, socket, select

TUNSETIFF = 0x400454ca
IFF_TUN = 0x0001
IFF_NO_PI = 0x1000

tun = os.open("/dev/net/tun", os.O_RDWR)
ifname = fcntl.ioctl(tun, TUNSETIFF, struct.pack('16sH', b'tun%d', IFF_TUN | IFF_NO_PI)).decode()[:16].strip("\x00")
os.system("ip addr add 192.168.53.2/24 dev %s" % ifname)
os.system("ip link set dev %s up" % ifname)
print("VPN server on %s" % ifname, flush=True)

sock = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
sock.bind(("0.0.0.0", 9090))
client = None

while True:
    r, _, _ = select.select([tun, sock], [], [])
    if sock in r:
        pkt, addr = sock.recvfrom(2048)
        client = addr
        os.write(tun, pkt)
        print("udp -> tun (%d bytes) from %s" % (len(pkt), addr), flush=True)
    if tun in r:
        pkt = os.read(tun, 2048)
        if client:
            sock.sendto(pkt, client)
            print("tun -> udp (%d bytes) to %s" % (len(pkt), client), flush=True)
