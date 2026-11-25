import socket, sys, time
# 每个包用独立 socket（独立源端口）连发，模拟多个客户端；
# 载荷末尾带换行，方便接收端用 wc -l 直接数包数。
n = int(sys.argv[1]) if len(sys.argv) > 1 else 60
gap = float(sys.argv[2]) if len(sys.argv) > 2 else 0.02
for i in range(n):
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    s.sendto(("pk%d\n" % i).encode(), ("10.9.0.11", 8080))
    s.close()
    time.sleep(gap)
print("sent %d (gap %.0f ms)" % (n, gap * 1000))
