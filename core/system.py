import os, subprocess, shutil
from . import config

def is_root():
    return os.geteuid() == 0

def sh(cmd, quiet=True):
    return subprocess.run(cmd, shell=True, check=False,
                          stdout=subprocess.DEVNULL if quiet else None,
                          stderr=subprocess.DEVNULL if quiet else None)

def ensure_deps():
    if shutil.which("bluetoothctl") is None or shutil.which("hciconfig") is None:
        raise SystemExit("[x] bluez tools missing: apt install bluez bluez-tools")

def setup_adapter(iface, name):
    sh("service bluetooth restart")
    sh(f"hciconfig {iface} up")
    sh(f"hciconfig {iface} name '{name}'")
    sh(f"hciconfig {iface} class {config.DONGLE_CLASS}")
    sh(f"hciconfig {iface} piscan")
    idx = iface.replace("hci", "")
    sh(f"btmgmt --index {idx} io-cap 1")   # NoInputNoOutput
    sh(f"btmgmt --index {idx} ssp 1")