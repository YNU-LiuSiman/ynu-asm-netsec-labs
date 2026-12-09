# -*- coding: utf-8 -*-
"""补拍实验 1 Wireshark Beacon 展开图 + 实验 2 开放 Wi-Fi HTTP 明文抓包与 Wireshark 展开图"""
import os
import sys
import time

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
sys.path.insert(0, _HERE)
import vmshot  # noqa: E402
from seed_sh import SSH  # noqa: E402

SHOT_ROOT = os.path.join(_ROOT, "screenshots", "wireless")


def run_sudo(ssh, script_text):
    sftp = ssh.c.open_sftp()
    with sftp.open("/tmp/_wl_fix.sh", "w") as f:
        f.write(script_text.replace("\r\n", "\n"))
    sftp.close()
    return ssh.run("echo dees | sudo -S bash /tmp/_wl_fix.sh")


def gui_shot_wireshark(ssh, pcap_path, display_filter, out_png, click_pos=None):
    ssh.run("pkill -9 wireshark 2>/dev/null || true")
    time.sleep(0.5)
    ssh.run(
        f"{vmshot.ENV} nohup wireshark -r {pcap_path} -Y '{display_filter}' "
        f">/tmp/ws.log 2>&1 &"
    )
    time.sleep(5.5)
    ssh.run(
        f"{vmshot.ENV} bash -c '"
        "WID=$(xdotool search --onlyvisible --class wireshark | tail -n 1); "
        "[ -n \"$WID\" ] && xdotool windowactivate --sync $WID && "
        "xdotool key --window $WID alt+F10'"
    )
    time.sleep(1.0)
    if click_pos:
        for (x, y) in click_pos:
            ssh.run(f"{vmshot.ENV} xdotool mousemove {x} {y} click 1")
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

    # 1. Lab 1 Wireshark Beacon 已通过验收，跳过重拍

    # 2. 重跑实验 2 (重置 mac80211_hwsim 确保干净状态，等待 STA 关联成功后再发 HTTP POST on port 80)
    setup_exp2 = r"""
pkill -9 -x hostapd 2>/dev/null || true
pkill -9 -f 'wpa_supplicant.*wlan1' 2>/dev/null || true
pkill -9 -x tcpdump 2>/dev/null || true
pkill -9 -f 'login_server\.py' 2>/dev/null || true
sleep 0.5
ip netns del sta1 2>/dev/null || true
modprobe -r mac80211_hwsim 2>/dev/null || true
sleep 0.5
modprobe mac80211_hwsim radios=3
sleep 1.0
nmcli dev set wlan0 managed no 2>/dev/null || true
nmcli dev set wlan1 managed no 2>/dev/null || true
nmcli dev set wlan2 managed no 2>/dev/null || true
ip netns add sta1
PHY1=$(iw dev wlan1 info | awk '/wiphy/{print "phy"$2}')
iw phy "$PHY1" set netns name sta1
rm -rf /var/run/wpa_supplicant_sta1
mkdir -p /var/run/wpa_supplicant_sta1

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
HTTPServer(("192.168.161.1", 80), H).serve_forever()
EOF

hostapd -B /home/seed/161/wireless/exp2/hostapd_open.conf > /tmp/hostapd_exp2.log 2>&1
sleep 1.5
ip addr flush dev wlan0
ip addr add 192.168.161.1/24 dev wlan0
ip link set wlan0 up

ip netns exec sta1 ip link set wlan1 up
ip netns exec sta1 wpa_supplicant -B -i wlan1 -c /home/seed/161/wireless/exp2/wpa_open.conf > /tmp/wpa_exp2.log 2>&1
for i in $(seq 1 15); do
    if ip netns exec sta1 iw dev wlan1 link | grep -q "Connected"; then
        break
    fi
    sleep 0.5
done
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
ip netns exec sta1 curl -s -X POST -d "username=liaochuanyuan&student_id=20241120161&password=YNU_WiFi_Test161" http://192.168.161.1/login
sleep 2
wait $TCP_PID 2>/dev/null || true
kill $SRV_PID 2>/dev/null || true

cp /tmp/exp2_http_sniff.pcap /home/seed/161/wireless/exp2/exp2_http_sniff.pcap
chown seed:seed /home/seed/161/wireless/exp2/exp2_http_sniff.pcap
echo "=== EXP2 LINK ==="
ip netns exec sta1 iw dev wlan1 link
echo "=== EXP2 POST CHECK ==="
tshark -r /home/seed/161/wireless/exp2/exp2_http_sniff.pcap -Y "http.request.method == POST" -T fields -e wlan.sa -e wlan.da -e ip.src -e ip.dst -e http.request.uri -e urlencoded-form.value
"""
    rc, out, err = run_sudo(ssh, setup_exp2)
    print(out)

    lab = vmshot.Lab(cwd="/home/seed/161/wireless/exp2")
    lab.run("clear")
    lab.run("sudo ip netns exec sta1 iw dev wlan1 link && ls -lh exp2_http_sniff.pcap && tshark -r exp2_http_sniff.pcap -Y 'http.request.method == POST' -T fields -e wlan.sa -e wlan.da -e ip.src -e ip.dst -e http.request.uri -e urlencoded-form.value", settle=2.0)
    lab.shot("wireless/exp2/01-attack-env-capture")
    lab.close()

    gui_shot_wireshark(
        ssh,
        "/home/seed/161/wireless/exp2/exp2_http_sniff.pcap",
        'http.request.method == "POST"',
        os.path.join(SHOT_ROOT, "exp2", "02-wireshark-http-creds.png"),
        click_pos=[(82, 575)],
    )
    ssh.close()
    print("FIX 1 & 2 DONE!")


if __name__ == "__main__":
    main()
