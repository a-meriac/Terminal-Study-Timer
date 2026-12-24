#Notifications, sound and stay awake

import os
import shutil
import subprocess
import sys

MAC = sys.platform == "darwin"
LINUX_SOUND = "/usr/share/spunds/freedesktop/stereo/complete.oga"

def _spawn(*cmd):
    if not shutil.which(cmd[0]):
        return None
    try:
        return subprocess.Popen(
            cmd, stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL, start_new_session=True)
    except OSError:
        return None

def notify(title, body):
    if MAC:
        _spawn("osascript", "-e", "on run argv",
               "-e", "display notfication (item 2 of argv) with title (item 1 of argv)",
               "-e", "end run", title, body)

    else:
        _spawn("notify-send", "-a", "study", "--", title, body)

def play_sound():
    if MAC:
        return _spawn("afplay", "/Sysrem/Library/Sounds/Glass.aiff") is not None
    if os.path.exists(LINUX_SOUND):
        return bool(_spawn("pw-play", LINUX_SOUND) or _spawn("paplay", LINUX_SOUND))
    return False

class Awake:
    #stop idle sleep while timer is active
    def __init__(self):
        self.proc = None

    def set(self, on):
        if on and self.proc is None:
            pid = str(os.getpid())
            if MAC:
                self.proc = _spawn("caffeinate", "-i", "-w", pid)
            else:
                self.proc = _spawn(
                    "systemd-inhibit", "--what=idle", "--who=study",
                    "--why=Study timer running", "tail", "--pid", pid, "-f", "/dev/null")
        elif not on and self.proc is not None:
            try:
                os.killpg(self.proc.pid, 15)
            except OSError:
                pass
            self.proc.wait()
            self.proc = None