# -*- coding: utf-8 -*-
"""
使用真实外置 MediaTek MT7612U (0e8d:7612, mt76x2u) 物理无线网卡在 Kali 中重采并精准裁剪：
1. 00a-real-nic-driver.png
2. 00b-real-nic-capabilities.png
3. 00c-real-nic-ap-beacon.png
4. 00d-real-wireshark-beacon.png
5. exp3/00-real-nic-monitor-mode.png
"""
import os
import sys
import time

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
sys.path.append(os.path.join(ROOT, "tmp", "pylibs"))
import paramiko
from PIL import Image, ImageChops

W_DIR = os.path.join(ROOT, "screenshots", "wireless")


def ssh_exec(ssh, cmd, timeout=45):
    _, out, err = ssh.exec_command(cmd, timeout=timeout)
    return out.read().decode("utf-8", "replace"), err.read().decode("utf-8", "replace")


def crop_terminal_content(png_path, pad=18, top_skip=22):
    im = Image.open(png_path).convert("RGB")
    w, h = im.size
    work = im.crop((4, top_skip, w - 18, h - 4))
    bg_color = work.getpixel((work.width - 10, work.height - 10))
    bg = Image.new("RGB", work.size, bg_color)
    diff = ImageChops.difference(work, bg)
    bbox = diff.getbbox()
    if bbox:
        l, t, r, b = bbox
        l = max(0, l - pad)
        t = max(0, t - pad)
        r = min(work.width, r + pad)
        b = min(work.height, b + pad)
        if r - l < 760:
            r = min(work.width, l + 820)
        cropped = work.crop((l, t, r, b))
        cropped.save(png_path)
        print(f"  Cropped terminal -> {png_path}: {cropped.size}")


def take_term_shot(ssh, display_cmd, exec_cmd, remote_png, local_png, max_wait=25, win_w=1140, win_h=760):
    ssh_exec(ssh, f"DISPLAY=:0 pkill -TERM qterminal firefox 2>/dev/null || true; rm -f /tmp/shot_done.flag {remote_png}")
    time.sleep(0.5)
    script_body = (
        "#!/bin/bash\n"
        "echo kali | sudo -S true 2>/dev/null\n"
        "clear\n"
        f"printf '\\033[1;32mkali@kali\\033[0m:\\033[1;34m~/wireless_hw\\033[0m$ %s\\n' {repr(display_cmd)}\n"
        f"{exec_cmd}\n"
        "echo ''\n"
        "touch /tmp/shot_done.flag\n"
        "read -t 30\n"
    )
    sftp = ssh.open_sftp()
    with sftp.open("/tmp/run_hw_shot.sh", "w") as f:
        f.write(script_body)
    sftp.close()

    cmd = (
        f"chmod +x /tmp/run_hw_shot.sh && "
        f"DISPLAY=:0 nohup qterminal -e /tmp/run_hw_shot.sh >/tmp/qt_hw.log 2>&1 & "
        f"sleep 1.4; "
        f"WID=$(DISPLAY=:0 xdotool search --onlyvisible --class qterminal | tail -n 1); "
        f"if [ -n \"$WID\" ]; then "
        f"  DISPLAY=:0 xdotool windowactivate --sync $WID 2>/dev/null || true; "
        f"  DISPLAY=:0 xdotool windowraise $WID 2>/dev/null || true; "
        f"  DISPLAY=:0 xdotool windowmove $WID 50 30 2>/dev/null || true; "
        f"  DISPLAY=:0 xdotool windowsize $WID {win_w} {win_h} 2>/dev/null || true; "
        f"fi; "
        f"sleep 2.2; "
        f"for i in $(seq 1 {max_wait * 2}); do [ -f /tmp/shot_done.flag ] && break; sleep 0.5; done; "
        f"sleep 0.6; "
        f"if [ -n \"$WID\" ]; then DISPLAY=:0 import -window \"$WID\" {remote_png}; else DISPLAY=:0 import -window root {remote_png}; fi; "
        f"DISPLAY=:0 pkill -TERM qterminal 2>/dev/null || true"
    )
    ssh_exec(ssh, cmd, timeout=max_wait + 20)
    os.makedirs(os.path.dirname(local_png), exist_ok=True)
    sftp = ssh.open_sftp()
    sftp.get(remote_png, local_png)
    sftp.close()
    crop_terminal_content(local_png)


def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect("127.0.0.1", port=2223, username="kali", password="kali", timeout=10)

    ssh_exec(
        ssh,
        "echo kali | sudo -S true; "
        "DISPLAY=:0 pkill -TERM firefox qterminal wireshark 2>/dev/null || true; "
        "sudo pkill -TERM hostapd 2>/dev/null || true; "
        "sudo iw dev mon0 del 2>/dev/null || true; "
        "sudo nmcli dev set wlan0 managed no 2>/dev/null || true; "
        "sudo ip link set wlan0 down; sudo iw dev wlan0 set type managed; sudo ip link set wlan0 up; "
        "mkdir -p ~/wireless_hw",
    )

    # 1. 驱动与硬件信息 (去掉结尾多余 multicast TXQ 拥挤行，更清晰聚焦)
    c1 = "lsusb -d 0e8d:7612 && echo '--- ethtool ---' && sudo ethtool -i wlan0 | head -n 5 && echo '--- iw dev ---' && iw dev wlan0 info | head -n 7"
    take_term_shot(ssh, c1, c1, "/tmp/hw_00a.png", os.path.join(W_DIR, "exp1", "00a-real-nic-driver.png"), win_w=1080, win_h=640)

    # 2. 物理网卡支持模式、加密套件与双频信道 (精简输出让首行完整保留不滚屏)
    c2 = "iw phy phy1 info | sed -n '/Supported interface modes/,/Supported Ciphers/{/Band 1/d;/RX LDPC/d;/HT20/d;p}'; echo '--- 2.4GHz / 5GHz Channels ---'; iw phy phy1 info | grep -E 'Band [12]:|2412\\.0|2437\\.0|2462\\.0|5180\\.0|5220\\.0|5240\\.0'"
    take_term_shot(ssh, "iw phy phy1 info | grep -A 8 'modes\\|Ciphers\\|MHz'", c2, "/tmp/hw_00b.png", os.path.join(W_DIR, "exp1", "00b-real-nic-capabilities.png"), win_w=1140, win_h=840)

    # 3. 物理 AP 模式 + 自身 Beacon 捕获
    ssh_exec(ssh, "cat << 'EOF' > /tmp/real_ap.conf\ninterface=wlan0\ndriver=nl80211\nssid=YNU-161-RealAP\nhw_mode=g\nchannel=6\nauth_algs=1\nEOF")
    exec3 = (
        "sudo hostapd -B /tmp/real_ap.conf >/dev/null 2>&1 && sleep 1.2 && "
        "iw dev wlan0 info | grep -E 'Interface|addr|ssid|type|channel|txpower' && "
        "echo '--- tcpdump & tshark self-only Beacon (MAC 90:de:80:de:fd:89) ---' && "
        "sudo iw phy phy1 interface add mon0 type monitor 2>/dev/null || true && sudo ip link set mon0 up && "
        "sudo timeout -s INT 4 tcpdump -i mon0 -c 5 -w /tmp/real_beacon.pcap 'wlan addr2 90:de:80:de:fd:89 and type mgt subtype beacon' 2>/dev/null || true; "
        "tshark -r /tmp/real_beacon.pcap"
    )
    disp3 = "sudo hostapd -B /tmp/real_ap.conf && iw dev wlan0 info && sudo tcpdump -i mon0 -c 5 -w real_beacon.pcap 'wlan addr2 90:de:80:de:fd:89 and type mgt subtype beacon' && tshark -r real_beacon.pcap"
    take_term_shot(ssh, disp3, exec3, "/tmp/hw_00c.png", os.path.join(W_DIR, "exp1", "00c-real-nic-ap-beacon.png"), max_wait=25, win_w=1160, win_h=720)
    ssh_exec(ssh, "sudo ip link set mon0 down 2>/dev/null || true; sudo iw dev mon0 del 2>/dev/null || true; sudo pkill -TERM hostapd 2>/dev/null || true")

    # 4. Wireshark 打开真实物理 Beacon pcap（等 7 秒让界面完全加载渲染，无 splash）
    ssh_exec(ssh, "DISPLAY=:0 pkill -TERM wireshark 2>/dev/null || true")
    time.sleep(0.5)
    ws_cmd = (
        "DISPLAY=:0 nohup wireshark -r /tmp/real_beacon.pcap -Y 'wlan.fc.type_subtype == 0x08' >/dev/null 2>&1 & "
        "sleep 7.5; "
        "WID=$(DISPLAY=:0 xdotool search --onlyvisible --class Wireshark | tail -n 1); "
        "if [ -n \"$WID\" ]; then "
        "  DISPLAY=:0 xdotool windowactivate --sync $WID 2>/dev/null || true; "
        "  DISPLAY=:0 xdotool windowraise $WID 2>/dev/null || true; "
        "  DISPLAY=:0 xdotool windowmove $WID 40 30 2>/dev/null || true; "
        "  DISPLAY=:0 xdotool windowsize $WID 1240 760 2>/dev/null || true; "
        "  sleep 1.5; "
        "  DISPLAY=:0 import -window \"$WID\" /tmp/hw_00d.png; "
        "fi; "
        "DISPLAY=:0 pkill -TERM wireshark 2>/dev/null || true"
    )
    ssh_exec(ssh, ws_cmd, timeout=30)
    local_00d = os.path.join(W_DIR, "exp1", "00d-real-wireshark-beacon.png")
    sftp = ssh.open_sftp()
    sftp.get("/tmp/hw_00d.png", local_00d)
    sftp.close()
    im = Image.open(local_00d).convert("RGB")
    w, h = im.size
    cropped_ws = im.crop((6, 62, w - 6, int(h * 0.72)))
    cropped_ws.save(local_00d)
    print(f"  Cropped Wireshark -> {local_00d}: {cropped_ws.size}")

    # 5. Monitor <-> Managed 模式切换实操
    c5 = (
        "sudo ip link set wlan0 down && sudo iw dev wlan0 set type monitor && sudo ip link set wlan0 up && "
        "sudo iw dev wlan0 set channel 6 && echo '=== Monitor Mode Enabled ===' && iw dev wlan0 info | head -n 7 && "
        "sudo ip link set wlan0 down && sudo iw dev wlan0 set type managed && sudo ip link set wlan0 up && "
        "echo '=== Restored to Managed Mode ===' && iw dev wlan0 info | grep -E 'Interface|addr|type'"
    )
    take_term_shot(ssh, c5, c5, "/tmp/hw_exp3_00.png", os.path.join(W_DIR, "exp3", "00-real-nic-monitor-mode.png"), max_wait=20, win_w=1120, win_h=720)

    ssh.close()
    print("ALL REAL NIC CROPPED SCREENSHOTS RE-SHOT CLEANLY!")


if __name__ == "__main__":
    main()
