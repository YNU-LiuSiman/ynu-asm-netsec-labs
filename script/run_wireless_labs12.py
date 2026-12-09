# -*- coding: utf-8 -*-
"""
run_wireless_labs12.py —— 无线网络安全实验 1 & 实验 2 实操与真实截图脚本

时间   : 2026-12-09
原因   : 使用 SEED 虚拟机原生 mac80211_hwsim 虚拟 802.11 网卡（phy0=AP, phy1 放入独立
         netns sta1 模拟独立无线客户端, phy2=Monitor 监听抓包），真实完成实验 1（组网与
         Beacon 帧 Wireshark 分析）和实验 2（无线局域网 HTTP 登录凭据嗅探与 Wireshark 分析）。
结果   : 截图输出至 screenshots/wireless/exp1/ 与 screenshots/wireless/exp2/。
"""
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
import vmshot  # noqa: E402
from seed_sh import SSH  # noqa: E402

SHOT_ROOT = os.path.join(_ROOT, "screenshots", "wireless")
os.makedirs(os.path.join(SHOT_ROOT, "exp1"), exist_ok=True)
os.makedirs(os.path.join(SHOT_ROOT, "exp2"), exist_ok=True)


def run_sudo(ssh, script_text):
    sftp = ssh.c.open_sftp()
    with sftp.open("/tmp/_wl_step.sh", "w") as f:
        f.write(script_text.replace("\r\n", "\n"))
    sftp.close()
    return ssh.run("echo dees | sudo -S bash /tmp/_wl_step.sh")


def gui_shot_wireshark(ssh, pcap_path, display_filter, out_png, wait_sec=5.5, expand_keys=None):
    """在 SEED 桌面 :0 打开真实 Wireshark GUI，应用过滤并截屏取回本地。"""
    ssh.run("pkill -9 wireshark 2>/dev/null || true")
    time.sleep(0.5)
    cmd = (
        f"{vmshot.ENV} nohup wireshark -r {pcap_path} -Y '{display_filter}' "
        f">/tmp/ws.log 2>&1 &"
    )
    ssh.run(cmd)
    time.sleep(wait_sec)
    ssh.run(
        f"{vmshot.ENV} bash -c '"
        "WID=$(xdotool search --onlyvisible --class wireshark | tail -n 1); "
        "[ -n \"$WID\" ] && xdotool windowactivate --sync $WID && "
        "xdotool key --window $WID alt+F10'"
    )
    time.sleep(1.0)
    if expand_keys:
        for k in expand_keys:
            ssh.run(f"{vmshot.ENV} xdotool key {k}")
            time.sleep(0.5)
    ssh.run(f"{vmshot.ENV} gnome-screenshot -f /tmp/ws_shot.png")
    time.sleep(0.5)
    sftp = ssh.c.open_sftp()
    sftp.get("/tmp/ws_shot.png", out_png)
    sftp.close()
    ssh.run("pkill -9 wireshark 2>/dev/null || true")
    print("Saved Wireshark GUI shot:", out_png, os.path.getsize(out_png), "B")


def main():
    ssh = SSH()

    # ------------------------------------------------------------------
    # 阶段 1：实验 1 —— 虚拟 AP + 独立 netns STA 组网 + Beacon 抓包
    # ------------------------------------------------------------------
    setup_exp1 = r"""
pkill -9 hostapd wpa_supplicant tcpdump tshark python3 2>/dev/null || true
ip netns del sta1 2>/dev/null || true
sleep 0.5
modprobe -r mac80211_hwsim 2>/dev/null || true
modprobe mac80211_hwsim radios=3
sleep 0.5
nmcli dev set wlan0 managed no 2>/dev/null || true
nmcli dev set wlan1 managed no 2>/dev/null || true
nmcli dev set wlan2 managed no 2>/dev/null || true

# 启用 mac80211_hwsim 原生无线监控口 hwsim0 (IEEE802_11_RADIO)
ip link set hwsim0 up
ip link set wlan2 down
iw dev wlan2 set type monitor
ip link set wlan2 up
iw dev wlan2 set channel 6

# 将 phy1 (wlan1) 移入独立网络命名空间 sta1，模拟真实的独立无线客户端主机
ip netns add sta1
PHY1=$(iw dev wlan1 info | awk '/wiphy/{print "phy"$2}')
iw phy "$PHY1" set netns name sta1
ip netns exec sta1 ip link set lo up
ip netns exec sta1 ip link set wlan1 up

mkdir -p /home/seed/161/wireless/exp1 /home/seed/161/wireless/exp2

cat << 'EOF' > /home/seed/161/wireless/exp1/hostapd_exp1.conf
interface=wlan0
driver=nl80211
ssid=YNU-161-Lab1
hw_mode=g
channel=6
wmm_enabled=0
auth_algs=1
wpa=2
wpa_passphrase=ynu20241120161
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
EOF

cat << 'EOF' > /home/seed/161/wireless/exp1/wpa_exp1.conf
ctrl_interface=/var/run/wpa_supplicant_sta1
network={
    ssid="YNU-161-Lab1"
    psk="ynu20241120161"
}
EOF

chown -R seed:seed /home/seed/161/wireless
rm -rf /var/run/wpa_supplicant_sta1

hostapd -B /home/seed/161/wireless/exp1/hostapd_exp1.conf > /tmp/hostapd_exp1.log 2>&1
sleep 1.5
ip addr flush dev wlan0
ip addr add 192.168.161.1/24 dev wlan0
ip link set wlan0 up

# tcpdump 在 hwsim0 上捕获 802.11 Beacon 与连接帧
rm -f /tmp/exp1_beacon.pcap
timeout -s INT 8 tcpdump -i hwsim0 -U -w - > /tmp/exp1_beacon.pcap 2>/tmp/tcpdump_exp1.log &
TCP_PID=$!
sleep 1
ip netns exec sta1 wpa_supplicant -B -i wlan1 -c /home/seed/161/wireless/exp1/wpa_exp1.conf > /tmp/wpa_exp1.log 2>&1
sleep 4
ip netns exec sta1 ip addr flush dev wlan1
ip netns exec sta1 ip addr add 192.168.161.10/24 dev wlan1
sleep 1
wait $TCP_PID 2>/dev/null || true

cp /tmp/exp1_beacon.pcap /home/seed/161/wireless/exp1/exp1_beacon.pcap
chown seed:seed /home/seed/161/wireless/exp1/exp1_beacon.pcap
echo "=== EXP1 BEACON CHECK ==="
tshark -r /home/seed/161/wireless/exp1/exp1_beacon.pcap -Y "wlan.fc.type_subtype == 0x08" | head -n 5
echo "=== EXP1 STA LINK & PING ==="
ip netns exec sta1 iw dev wlan1 link
ip netns exec sta1 ping -c 3 192.168.161.1
"""
    rc, out, err = run_sudo(ssh, setup_exp1)
    print(out)
    if err.strip():
        print("STDERR:", err[-500:])

    # 拍摄实验 1 终端截图 01 & 02
    lab = vmshot.Lab(cwd="/home/seed/161/wireless/exp1")
    lab.run("clear")
    lab.run("iw dev && echo '--- STA (netns sta1) ---' && sudo ip netns exec sta1 iw dev && lsmod | grep mac80211_hwsim", settle=1.5)
    lab.shot("wireless/exp1/01-wifi-interfaces")

    lab.run("clear")
    lab.run("cat hostapd_exp1.conf && echo '--- STA Link & Ping ---' && sudo ip netns exec sta1 iw dev wlan1 link && sudo ip netns exec sta1 ping -c 2 192.168.161.1", settle=3.0)
    lab.shot("wireless/exp1/02-ap-sta-setup")
    lab.close()

    # 拍摄实验 1 Wireshark GUI Beacon 帧分析截图 03
    gui_shot_wireshark(
        ssh,
        "/home/seed/161/wireless/exp1/exp1_beacon.pcap",
        "wlan.fc.type_subtype == 0x08",
        os.path.join(SHOT_ROOT, "exp1", "03-wireshark-beacon.png"),
        wait_sec=5.5,
        expand_keys=["Ctrl+Shift+E"],
    )

    # ------------------------------------------------------------------
    # 阶段 2：实验 2 —— 开放无线局域网明文 HTTP 登录凭据嗅探
    # ------------------------------------------------------------------
    setup_exp2 = r"""
pkill -9 hostapd wpa_supplicant tcpdump python3 2>/dev/null || true
sleep 0.5
rm -rf /var/run/wpa_supplicant_sta1

cat << 'EOF' > /home/seed/161/wireless/exp2/hostapd_open.conf
interface=wlan0
driver=nl80211
ssid=YNU-161-OpenWiFi
hw_mode=g
channel=6
wmm_enabled=0
auth_algs=1
EOF

cat << 'EOF' > /home/seed/161/wireless/exp2/wpa_open.conf
ctrl_interface=/var/run/wpa_supplicant_sta1
network={
    ssid="YNU-161-OpenWiFi"
    key_mgmt=NONE
}
EOF

cat << 'EOF' > /home/seed/161/wireless/exp2/login_server.py
from http.server import HTTPServer, BaseHTTPRequestHandler
class H(BaseHTTPRequestHandler):
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(n).decode("utf-8", "ignore")
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(("Login OK: " + body + "\n").encode("utf-8"))
    def log_message(self, fmt, *args):
        pass
HTTPServer(("192.168.161.1", 8080), H).serve_forever()
EOF

chown -R seed:seed /home/seed/161/wireless/exp2

hostapd -B /home/seed/161/wireless/exp2/hostapd_open.conf > /tmp/hostapd_exp2.log 2>&1
sleep 1.5
ip addr flush dev wlan0
ip addr add 192.168.161.1/24 dev wlan0
ip link set wlan0 up

ip netns exec sta1 wpa_supplicant -B -i wlan1 -c /home/seed/161/wireless/exp2/wpa_open.conf > /tmp/wpa_exp2.log 2>&1
sleep 2.5
ip netns exec sta1 ip addr flush dev wlan1
ip netns exec sta1 ip addr add 192.168.161.10/24 dev wlan1

python3 /home/seed/161/wireless/exp2/login_server.py >/tmp/login_srv.log 2>&1 &
SRV_PID=$!
sleep 1

rm -f /tmp/exp2_http_sniff.pcap
ip link set hwsim0 up
timeout -s INT 6 tcpdump -i hwsim0 -U -w - > /tmp/exp2_http_sniff.pcap 2>/tmp/tcpdump_exp2.log &
TCP_PID=$!
sleep 1
ip netns exec sta1 curl -s -X POST -d "username=liaochuanyuan&student_id=20241120161&password=YNU_WiFi_Test161" http://192.168.161.1:8080/login
sleep 2
wait $TCP_PID 2>/dev/null || true
kill $SRV_PID 2>/dev/null || true

cp /tmp/exp2_http_sniff.pcap /home/seed/161/wireless/exp2/exp2_http_sniff.pcap
chown seed:seed /home/seed/161/wireless/exp2/exp2_http_sniff.pcap
echo "=== EXP2 HTTP POST CHECK ==="
tshark -r /home/seed/161/wireless/exp2/exp2_http_sniff.pcap -Y "http.request.method == POST" -V | grep -E "Frame |IEEE 802.11|POST /login|Form item" | head -n 20
"""
    rc, out, err = run_sudo(ssh, setup_exp2)
    print(out)
    if err.strip():
        print("STDERR:", err[-500:])

    # 拍摄实验 2 终端截图 01
    lab = vmshot.Lab(cwd="/home/seed/161/wireless/exp2")
    lab.run("clear")
    lab.run("sudo ip netns exec sta1 iw dev wlan1 link && ls -lh exp2_http_sniff.pcap && tshark -r exp2_http_sniff.pcap -Y 'http.request.method == POST' -T fields -e wlan.sa -e wlan.da -e ip.src -e ip.dst -e http.request.uri -e urlencoded-form.value", settle=2.0)
    lab.shot("wireless/exp2/01-attack-env-capture")
    lab.close()

    # 拍摄实验 2 Wireshark GUI HTTP 凭据捕获截图 02
    gui_shot_wireshark(
        ssh,
        "/home/seed/161/wireless/exp2/exp2_http_sniff.pcap",
        'http.request.method == "POST"',
        os.path.join(SHOT_ROOT, "exp2", "02-wireshark-http-creds.png"),
        wait_sec=5.5,
        expand_keys=["Ctrl+Shift+E"],
    )

    ssh.close()
    print("ALL LAB 1 & 2 DONE!")


if __name__ == "__main__":
    main()
