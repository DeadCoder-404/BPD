import subprocess, re
from dataclasses import dataclass
from . import config
from .system import sh

@dataclass
class Device:
    mac: str
    name: str

def scan_devices(iface="hci0") -> list[Device]:
    sh(f"hciconfig {iface} up")
    # bluetoothctl scan feeds a cache we then read via `devices`
    proc = subprocess.Popen(
        ["bluetoothctl", f"--timeout={config.SCAN_TIMEOUT}", "scan", "on"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    proc.wait()
    out = subprocess.run(["bluetoothctl", "devices"],
                         capture_output=True, text=True).stdout
    seen, devices = set(), []
    for line in out.splitlines():
        m = re.match(r"Device ([0-9A-F:]{17})\s+(.*)", line.strip())
        if not m or m.group(1) in seen:
            continue
        seen.add(m.group(1))
        devices.append(Device(mac=m.group(1), name=m.group(2).strip()))
    return devices

def print_devices(devices):
    if not devices:
        print("[x] no devices found")
        return
    print(f"\n  {'#':<4}{'MAC ADDRESS':<20}{'NAME'}")
    print("  " + "-" * 50)
    for i, d in enumerate(devices, 1):
        print(f"  {i:<4}{d.mac:<20}{d.name or '(unnamed)'}")
    print()