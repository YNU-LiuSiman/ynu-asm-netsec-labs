# -*- coding: utf-8 -*-
import os
import time
import paramiko

ROOT = r"D:\WARE_HOUSE\desktop_file\云大学科\汇编语言\汇编期中作业和汇报"
SHOT_DIR = os.path.join(ROOT, "screenshots", "pentest")
os.makedirs(SHOT_DIR, exist_ok=True)


def ssh_exec(ssh, cmd, timeout=45):
    _, out, err = ssh.exec_command(cmd, timeout=timeout)
    return out.read().decode("utf-8", "replace"), err.read().decode("utf-8", "replace")


def take_terminal_shot(ssh, title_cmd, remote_png, local_png, max_wait=35):
    ssh_exec(ssh, "DISPLAY=:0 pkill -TERM qterminal 2>/dev/null || true; rm -f /tmp/shot_done.flag " + remote_png)
    time.sleep(0.5)
    script_body = (
        "#!/bin/bash\n"
        "clear\n"
        f"printf '\\033[1;32mkali@kali\\033[0m:\\033[1;34m~/lazysys_audit\\033[0m$ %s\\n' {repr(title_cmd)}\n"
        f"{title_cmd}\n"
        "echo ''\n"
        "touch /tmp/shot_done.flag\n"
        "read -t 30\n"
    )
    sftp = ssh.open_sftp()
    with sftp.open("/tmp/run_step.sh", "w") as f:
        f.write(script_body)
    sftp.close()

    cmd = (
        f"chmod +x /tmp/run_step.sh && "
        f"DISPLAY=:0 nohup qterminal -e /tmp/run_step.sh >/tmp/qt.log 2>&1 & "
        f"sleep 1.2; "
        f"WID=$(DISPLAY=:0 xdotool search --onlyvisible --class qterminal | tail -n 1); "
        f"if [ -n \"$WID\" ]; then "
        f"  DISPLAY=:0 xdotool windowactivate $WID 2>/dev/null || true; "
        f"  DISPLAY=:0 xdotool windowmove $WID 80 40 2>/dev/null || true; "
        f"  DISPLAY=:0 xdotool windowsize $WID 1140 760 2>/dev/null || true; "
        f"fi; "
        f"for i in $(seq 1 {max_wait * 2}); do [ -f /tmp/shot_done.flag ] && break; sleep 0.5; done; "
        f"sleep 0.6; "
        f"if [ -n \"$WID\" ]; then DISPLAY=:0 import -window \"$WID\" {remote_png} 2>&1 || DISPLAY=:0 import -window root {remote_png}; "
        f"else DISPLAY=:0 import -window root {remote_png}; fi; "
        f"DISPLAY=:0 pkill -TERM qterminal 2>/dev/null || true"
    )
    ssh_exec(ssh, cmd, timeout=max_wait + 15)
    sftp = ssh.open_sftp()
    sftp.get(remote_png, local_png)
    sftp.close()
    print(f"Saved {local_png} ({os.path.getsize(local_png)} B)")


def main():
    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect("127.0.0.1", port=2223, username="kali", password="kali", timeout=10)

    take_terminal_shot(
        ssh,
        "gobuster dir -u http://10.0.2.15 -w /usr/share/wordlists/dirb/common.txt -t 40 -q --no-error",
        "/tmp/shot_01_gobuster.png",
        os.path.join(SHOT_DIR, "01-web-dir-audit.png"),
        max_wait=40,
    )

    take_terminal_shot(
        ssh,
        "curl -sI --max-time 8 http://10.0.2.15/wordpress/wp-login.php | head -n 8 && echo '---' && curl -sI --max-time 8 http://10.0.2.15/phpmyadmin/ | head -n 8",
        "/tmp/shot_04_admin.png",
        os.path.join(SHOT_DIR, "04-web-admin-surface.png"),
        max_wait=20,
    )

    ssh.close()
    print("DONE SYNC SHOTS!")


if __name__ == "__main__":
    main()
