"""
seed_sh.py —— SEED 虚拟机远程执行封装（供实验脚本调用）

时间   : 2026-11-17
原因   : 实验需要在 SEED VM 内编译、运行、调试并截图；本机无交互式 SSH 终端，
         故用 Paramiko 统一封装 exec / 伪终端 / 上传下载，供各任务脚本复用。
结果   : 被 script/run_task1.py ~ run_task3.py 引用。
用法   : from seed_sh import SSH; s = SSH(); rc, out, err = s.run("ls")
"""
import os
import sys
import time

# 依赖 search path：优先工作区 tmp/pylibs（长期保留），其次会话临时目录 pylibs2
_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(_HERE)
_CANDIDATES = [
    os.path.join(_ROOT, "tmp", "pylibs"),
    os.path.join(os.environ.get("TEMP", ""), "pylibs2"),
]
for _p in _CANDIDATES:
    if os.path.isdir(_p) and _p not in sys.path:
        sys.path.insert(0, _p)
import paramiko  # noqa: E402

HOST = os.environ.get("SEED_HOST", "127.0.0.1")
PORT = int(os.environ.get("SEED_PORT", "2222"))
USER = os.environ.get("SEED_USER", "seed")
PASSWD = os.environ.get("SEED_PASS", "dees")
WORKDIR = "/home/seed/shellcode-lab"


class SSH:
    def __init__(self):
        self.c = paramiko.SSHClient()
        self.c.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        self.c.connect(HOST, port=PORT, username=USER, password=PASSWD, timeout=25,
                       look_for_keys=False, allow_agent=False)

    def close(self):
        try:
            self.c.close()
        except Exception:
            pass

    def run(self, cmd, timeout=600):
        ch = self.c.get_transport().open_session()
        ch.settimeout(timeout)
        ch.exec_command(cmd)
        out, err = b"", b""
        while True:
            got = False
            if ch.recv_ready():
                out += ch.recv(65536)
                got = True
            if ch.recv_stderr_ready():
                err += ch.recv_stderr(65536)
                got = True
            if ch.exit_status_ready() and not got:
                break
            if not got:
                time.sleep(0.02)
        rc = ch.recv_exit_status()
        ch.close()
        return rc, out.decode("utf-8", "replace"), err.decode("utf-8", "replace")

    def tty(self, cmd, cols=118, rows=36, timeout=300):
        """在伪终端中执行（用于让 bash 打印提示符、颜色和交互结果）"""
        ch = self.c.get_transport().open_session()
        ch.get_pty(term="xterm-256color", width=cols, height=rows)
        ch.settimeout(timeout)
        ch.exec_command(cmd)
        out = b""
        while True:
            got = False
            if ch.recv_ready():
                out += ch.recv(65536)
                got = True
            if ch.exit_status_ready() and not got:
                break
            if not got:
                time.sleep(0.03)
        rc = ch.recv_exit_status()
        ch.close()
        return rc, out.decode("utf-8", "replace")

    def put(self, local, remote):
        sftp = self.c.open_sftp()
        d = remote.rsplit("/", 1)[0]
        if d:
            parts = [p for p in d.split("/") if p]
            cur = ""
            for p in parts:
                cur += "/" + p
                try:
                    sftp.stat(cur)
                except IOError:
                    sftp.mkdir(cur)
        sftp.put(local, remote)
        sftp.close()

    def get(self, remote, local):
        sftp = self.c.open_sftp()
        sftp.get(remote, local)
        sftp.close()

    def put_text(self, text, remote):
        tmp = os.path.join(os.environ.get("TEMP", "."), "_seed_upload.tmp")
        with open(tmp, "w", encoding="utf-8", newline="\n") as fh:
            fh.write(text)
        self.put(tmp, remote)
        os.remove(tmp)


def main():
    if len(sys.argv) > 1:
        s = SSH()
        rc, out, err = s.run(" ".join(sys.argv[1:]))
        sys.stdout.write(out)
        sys.stderr.write(err)
        s.close()
        return rc
    print(__doc__)
    return 0


if __name__ == "__main__":
    sys.exit(main())
