import socket, sys
# 同一个 socket 连续发，源端口不变；载荷带换行，方便接收端 wc -l 数包
n = int(sys.argv[1]) if len(sys.argv) > 1 else 20
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
for i in range(n):
    s.sendto(("same%d\n" % i).encode(), ("10.9.0.11", 8080))
print("sent %d packets from ONE socket (single source port)" % n)
