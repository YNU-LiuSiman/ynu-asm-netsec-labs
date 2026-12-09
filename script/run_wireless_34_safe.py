# -*- coding: utf-8 -*-
"""实验 3 (Snort IDS 防御检测与网络配置分析) 与 实验 4 (WPA2 4-Way Handshake / WPA3-SAE 协议抓包分析)"""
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
    with sftp.open("/tmp/_wl_34.sh", "w") as f:
        f.write(script_text.replace("\r\n", "\n"))
    sftp.close()
    return ssh.run("echo dees | sudo -S bash /tmp/_wl_34.sh")


def gui_shot_wireshark(ssh, pcap_path, display_filter, out_png):
    os.makedirs(os.path.dirname(out_png), exist_ok=True)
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
    ssh.run(f"{vmshot.ENV} gnome-screenshot -f /tmp/ws_shot.png")
    time.sleep(0.5)
    sftp = ssh.c.open_sftp()
    sftp.get("/tmp/ws_shot.png", out_png)
    sftp.close()
    ssh.run("pkill -9 wireshark 2>/dev/null || true")
    print("Saved Wireshark GUI shot:", out_png, os.path.getsize(out_png), "B")


def main():
    os.makedirs(os.path.join(SHOT_ROOT, "exp3"), exist_ok=True)
    os.makedirs(os.path.join(SHOT_ROOT, "exp4"), exist_ok=True)
    ssh = SSH()

    # --- 1. 补拍实验 2 终端 tshark 协议分析图 ---
    lab = vmshot.Lab(cwd="/home/seed/161/wireless/exp2")
    lab.run("clear")
    lab.run(
        "ls -lh exp2_http_sniff.pcap && "
        "tshark -r exp2_http_sniff.pcap -Y 'http.request.method == POST' "
        "-T fields -e frame.number -e wlan.sa -e wlan.da -e ip.src -e ip.dst -e http.request.uri",
        settle=2.0,
    )
    lab.shot("wireless/exp2/01-attack-env-capture")
    lab.close()

    # --- 2. 实验 3：Snort IDS 规则检测 + 本地无线子网状态 ---
    setup_exp3 = r"""
mkdir -p /home/seed/161/wireless/exp3
cat << 'EOF' > /home/seed/161/wireless/exp3/local_161.rules
alert icmp any any -> 192.168.161.1 any (msg:"YNU-161 IDS Alert: ICMP Ping to Wireless AP"; sid:1000161; rev:1;)
alert tcp any any -> 192.168.161.1 80 (msg:"YNU-161 IDS Alert: HTTP Request to AP"; sid:1000162; rev:1;)
EOF

cat << 'EOF' > /home/seed/161/wireless/exp3/snort_161.conf
include /home/seed/161/wireless/exp3/local_161.rules
EOF

chown -R seed:seed /home/seed/161/wireless/exp3

# 在 wlan0 上启动短时 Snort 监测，同时从 sta1 发送 ICMP 测试包触发告警
rm -f /home/seed/161/wireless/exp3/snort_alerts.txt
timeout -s INT 6 snort -A console -q -c /home/seed/161/wireless/exp3/snort_161.conf -i wlan0 > /home/seed/161/wireless/exp3/snort_alerts.txt 2>&1 &
SNORT_PID=$!
sleep 1.5
ip netns exec sta1 ping -c 4 -W 1 192.168.161.1 > /home/seed/161/wireless/exp3/ping_test.txt 2>&1 || true
sleep 1
wait $SNORT_PID 2>/dev/null || true
chown seed:seed /home/seed/161/wireless/exp3/snort_alerts.txt /home/seed/161/wireless/exp3/ping_test.txt
echo "=== SNORT ALERTS ==="
cat /home/seed/161/wireless/exp3/snort_alerts.txt
"""
    rc, out, err = run_sudo(ssh, setup_exp3)
    print(out)

    lab = vmshot.Lab(cwd="/home/seed/161/wireless/exp3")
    lab.run("clear")
    lab.run(
        "cat local_161.rules && echo '--- Snort Live Console Alerts ---' && head -n 12 snort_alerts.txt",
        settle=1.5,
    )
    lab.shot("wireless/exp3/01-snort-ids-rules")

    lab.run("clear")
    lab.run(
        "snort -V 2>&1 | head -n 5 && ls /etc/snort/rules/ | head -n 15",
        settle=1.5,
    )
    lab.shot("wireless/exp3/02-snort-env-rules")
    lab.close()

    # --- 3. 实验 4：WPA2-PSK 4-Way Handshake 与 WPA3-SAE 协议抓包分析 ---
    setup_exp4 = r"""
mkdir -p /home/seed/161/wireless/exp4
pkill -TERM hostapd wpa_supplicant 2>/dev/null || true
pkill -9 tcpdump 2>/dev/null || true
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

cat << 'EOF' > /home/seed/161/wireless/exp4/hostapd_wpa2.conf
interface=wlan0
driver=nl80211
ssid=YNU-161-WPA2
hw_mode=g
channel=6
wpa=2
wpa_passphrase=ynu16188
wpa_key_mgmt=WPA-PSK
rsn_pairwise=CCMP
EOF

cat << 'EOF' > /home/seed/161/wireless/exp4/wpa_wpa2.conf
ctrl_interface=/var/run/wpa_supplicant_sta1
network={
    ssid="YNU-161-WPA2"
    psk="ynu16188"
    key_mgmt=WPA-PSK
}
EOF

hostapd -B /home/seed/161/wireless/exp4/hostapd_wpa2.conf > /tmp/hostapd_wpa2.log 2>&1
sleep 1.5
ip addr flush dev wlan0
ip addr add 192.168.161.1/24 dev wlan0
ip link set wlan0 up

rm -f /tmp/exp4_wpa2.pcap
ip link set hwsim0 up
timeout -s INT 7 tcpdump -i hwsim0 -U -w - > /tmp/exp4_wpa2.pcap 2>/tmp/tcpdump_wpa2.log &
TCP_PID=$!
sleep 1

ip netns exec sta1 ip link set wlan1 up
ip netns exec sta1 wpa_supplicant -B -i wlan1 -c /home/seed/161/wireless/exp4/wpa_wpa2.conf > /tmp/wpa_wpa2.log 2>&1
for i in $(seq 1 15); do
    if ip netns exec sta1 iw dev wlan1 link | grep -q "Connected"; then
        break
    fi
    sleep 0.5
done
ip netns exec sta1 ip addr flush dev wlan1
ip netns exec sta1 ip addr add 192.168.161.10/24 dev wlan1
ip netns exec sta1 ping -c 2 -W 1 192.168.161.1 >/dev/null 2>&1 || true
wait $TCP_PID 2>/dev/null || true

cp /tmp/exp4_wpa2.pcap /home/seed/161/wireless/exp4/exp4_wpa2.pcap
chown -R seed:seed /home/seed/161/wireless/exp4
echo "=== EXP4 WPA2 EAPOL ==="
tshark -r /home/seed/161/wireless/exp4/exp4_wpa2.pcap -Y "eapol"

# --- WPA3-SAE 协议测试 ---
pkill -TERM hostapd wpa_supplicant 2>/dev/null || true
sleep 0.5
ip netns del sta1 2>/dev/null || true
modprobe -r mac80211_hwsim 2>/dev/null || true
sleep 0.5
modprobe mac80211_hwsim radios=3
sleep 1.0
nmcli dev set wlan0 managed no 2>/dev/null || true
nmcli dev set wlan1 managed no 2>/dev/null || true
ip netns add sta1
PHY1=$(iw dev wlan1 info | awk '/wiphy/{print "phy"$2}')
iw phy "$PHY1" set netns name sta1
rm -rf /var/run/wpa_supplicant_sta1
mkdir -p /var/run/wpa_supplicant_sta1

cat << 'EOF' > /home/seed/161/wireless/exp4/hostapd_wpa3.conf
interface=wlan0
driver=nl80211
ssid=YNU-161-WPA3
hw_mode=g
channel=6
wpa=2
wpa_key_mgmt=SAE
rsn_pairwise=CCMP
ieee80211w=2
sae_password=ynu16188
EOF

cat << 'EOF' > /home/seed/161/wireless/exp4/wpa_wpa3.conf
ctrl_interface=/var/run/wpa_supplicant_sta1
sae_pwe=0
network={
    ssid="YNU-161-WPA3"
    psk="ynu16188"
    key_mgmt=SAE
    ieee80211w=2
}
EOF

hostapd -B /home/seed/161/wireless/exp4/hostapd_wpa3.conf > /tmp/hostapd_wpa3.log 2>&1
sleep 1.5
rm -f /tmp/exp4_wpa3.pcap
ip link set hwsim0 up
timeout -s INT 7 tcpdump -i hwsim0 -U -w - > /tmp/exp4_wpa3.pcap 2>/tmp/tcpdump_wpa3.log &
TCP_PID=$!
sleep 1
ip netns exec sta1 ip link set wlan1 up
ip netns exec sta1 wpa_supplicant -B -i wlan1 -c /home/seed/161/wireless/exp4/wpa_wpa3.conf > /tmp/wpa_wpa3.log 2>&1
for i in $(seq 1 15); do
    if ip netns exec sta1 iw dev wlan1 link | grep -q "Connected"; then
        break
    fi
    sleep 0.5
done
wait $TCP_PID 2>/dev/null || true
cp /tmp/exp4_wpa3.pcap /home/seed/161/wireless/exp4/exp4_wpa3.pcap
chown -R seed:seed /home/seed/161/wireless/exp4
echo "=== EXP4 WPA3 SAE ==="
tshark -r /home/seed/161/wireless/exp4/exp4_wpa3.pcap -Y "wlan.fc.type_subtype == 0x0b || eapol"
"""
    rc, out, err = run_sudo(ssh, setup_exp4)
    print(out)

    # Wireshark 截图：WPA2 4-way EAPOL Handshake
    gui_shot_wireshark(
        ssh,
        "/home/seed/161/wireless/exp4/exp4_wpa2.pcap",
        "eapol",
        os.path.join(SHOT_ROOT, "exp4", "01-wpa2-handshake-wireshark.png"),
    )

    # 终端截图：WPA2 EAPOL 4 次握手字段与 WPA3-SAE 协议帧对比
    lab = vmshot.Lab(cwd="/home/seed/161/wireless/exp4")
    lab.run("clear")
    lab.run(
        "echo '=== WPA2-PSK 4-Way Handshake (EAPOL) ===' && "
        "tshark -r exp4_wpa2.pcap -Y 'eapol' && "
        "echo '=== WPA3-SAE Authentication & Protected Frames ===' && "
        "tshark -r exp4_wpa3.pcap -Y 'wlan.fc.type_subtype == 0x0b || eapol' | head -n 10",
        settle=2.0,
    )
    lab.shot("wireless/exp4/02-wpa2-vs-wpa3-protocol")
    lab.close()

    ssh.close()
    print("LAB 3 & 4 SAFE DONE!")


if __name__ == "__main__":
    main()
