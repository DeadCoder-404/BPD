"""Minimal DuckyScript interpreter on top of Injector."""
import time
from .keys import char_to_key
from .injector import Injector

def run_ducky(inj: Injector, path: str):
    with open(path) as fh:
        for raw in fh:
            line = raw.rstrip("\n")
            if not line.strip() or line.upper().startswith("REM"):
                continue
            cmd, _, arg = line.partition(" ")
            cmd, arg = cmd.upper(), arg.strip()
            if cmd == "STRING":
                inj.type_text(arg)
            elif cmd == "DELAY":
                time.sleep(int(arg) / 1000.0)
            elif cmd in ("ENTER", "TAB", "ESCAPE", "ESC", "BACKSPACE", "SPACE", "DELETE", "UP", "DOWN", "LEFT", "RIGHT"):
                inj.key("ENTER" if cmd == "ENTER" else cmd)
            elif " " in line or "+" in arg:
                # e.g. "GUI r", "CTRL SHIFT n"
                parts = [p for p in line.replace("+", " ").split() if p]
                mods, key = parts[:-1], parts[-1].upper()
                inj.combo([m.upper() for m in mods], key)
            else:
                # bare named key, e.g. just "GUI"
                inj.key(cmd if cmd in ("GUI",) else cmd)