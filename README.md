# HIDInject

<p align="center">
  <img src="INSERT_IMAGE_URL_HERE" alt="HIDInject banner" width="600"/>
</p>

<p align="center">
  <b>CVE-2023-45866 — Unauthenticated Bluetooth HID Keystroke Injection</b><br/>
  <i>Force-pairs an emulated Bluetooth keyboard with a vulnerable host and injects arbitrary keystrokes. Runs from a rooted Android phone (NetHunter/Termux) or a Linux laptop using the device's own Bluetooth adapter.</i>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/CVE-2023--45866-red" alt="CVE"/>
  <img src="https://img.shields.io/badge/platform-Android%20%7C%20Linux-blue" alt="platform"/>
  <img src="https://img.shields.io/badge/python-3.8%2B-yellow" alt="python"/>
  <img src="https://img.shields.io/badge/license-MIT-green" alt="license"/>
</p>

---

## Table of Contents

- [About](#about)
- [How It Works](#how-it-works)
- [Features](#features)
- [Requirements](#requirements)
- [Installation](#installation)
- [Usage](#usage)
- [Payload Reference](#payload-reference)
- [Attack Loop](#attack-loop)
- [Project Structure](#project-structure)
- [Troubleshooting](#troubleshooting)
- [Legal & Ethics](#legal--ethics)
- [Credits](#credits)

---

## About

**HIDInject** is a Python terminal tool that exploits **CVE-2023-45866**, an authentication bypass in the Bluetooth HID host state machine affecting **Android, Linux (BlueZ), macOS, and iOS**. A nearby attacker can force-pair with a vulnerable device as a fake Bluetooth keyboard — with **no user confirmation** — and then inject arbitrary keystrokes, effectively controlling the target as if a physical keyboard were attached.

This tool is designed for **authorized penetration testing**, with first-class support for running on a **rooted Android phone** via Kali NetHunter — meaning the entire attack chain fits in your pocket.

> Reference research: [Marc Newlin (SkySafe) — "Hi, My Name is Keyboard"](https://github.com/marcnewlin/hi_my_name_is_keyboard)

---

## How It Works

```
  ┌──────────────────────┐                        ┌──────────────────────┐
  │   ATTACKER (phone)   │                        │   TARGET (phone/PC)  │
  │                      │                        │                      │
  │  1. take over hci0   │                        │                      │
  │  2. register HID     │     L2CAP PSM 1        │  vulnerable HID host │
  │     profile (SDP)    │ ─────────────────────► │  state machine       │
  │  3. force-pair as    │                        │  (no user confirm)   │
  │     fake keyboard    │     L2CAP PSM 17/19    │                      │
  │  4. inject keystrokes│ ─────────────────────► │  typed as the user   │
  └──────────────────────┘                        └──────────────────────┘
```

1. **Adapter takeover** — Android's own Bluetooth stack is stopped (`svc bluetooth disable`, `stop bt_stack`), giving the script exclusive control of the internal chip (`hci0`).
2. **Profile registration** — a HID keyboard SDP record is registered over DBus, making the phone announce itself as a Bluetooth keyboard.
3. **Unauthenticated pairing** — the attacker connects out to the target on L2CAP PSM 1 (SDP). Because the *peripheral* initiates, the target's state machine pairs automatically — no prompt on the victim's screen.
4. **HID channels** — connections open on PSM 17 (HID Control) and PSM 19 (HID Interrupt).
5. **Keystroke injection** — raw HID keyboard reports (`A1 01 <modifier> 00 <key> …`) are pushed over the interrupt channel, typed on the target exactly as a physical keyboard would.

---

## Features

- **Rooted-phone native** — auto-detects lack of root and re-launches itself through `su`.
- **Adapter auto-takeover** — disables Android's BT stack, configures `hci0` as a keyboard-class peripheral.
- **DBXus preflight** — auto-starts a system `dbus-daemon` if one isn't running (required for `RegisterProfile`).
- **Interactive BLE scan** — discovers nearby devices, lists them with **name + MAC address**, and lets you pick the target.
- **Platform selection** — choose Android or iOS at launch; the correct keystroke routine is loaded accordingly.
- **App open/close loop** — iterates a list of apps, opening and closing each one on the target.
- **Black-wallpaper routine** — periodically drives the target's Settings UI to change the wallpaper.
- **Runs until stopped** — the attack loop continues until the operator hits `Ctrl+C`, then tears down cleanly (sockets closed, profile unregistered).
- **DuckyScript support** — payloads can be supplied as classic Rubber Ducky `.txt` scripts.

---

## Requirements

| Component | Notes |
|---|---|
| Rooted Android phone | **Kali NetHunter** custom kernel strongly recommended (needed for raw HCI access to the internal chip) |
| — or — Linux host | Ubuntu/Debian/Kali/etc., laptop or Raspberry Pi |
| Bluetooth adapter | Internal chip on phone; on desktop, a Broadcom-based USB dongle is known to work |
| BlueZ + tools | `bluez`, `bluez-tools`, `bluez-hcidump` |
| Python packages | `pybluez`, `dbus-python`, `PyGObject` |
| Target device | Unpatched Android (pre 2023-12-05 patch level), unpatched Linux/BlueZ host, or macOS/iOS with a paired Magic Keyboard |

---

## Installation

### On rooted Android (NetHunter / Termux)

```bash
# enter the NetHunter chroot
nethunter

# clone and set up
git clone https://github.com/YOUR_USERNAME/hidinject.git
cd hidinject
chmod +x setup.sh
./setup.sh
```

`setup.sh` installs BlueZ, Python deps, starts a system `dbus-daemon`, and installs the Python requirements in one go.

### On a Linux laptop

```bash
sudo apt update
sudo apt install -y bluez bluez-tools bluez-hcidump libbluetooth-dev \
                    python3-pip python3-dbus python3-gi git gcc
git clone https://github.com/YOUR_USERNAME/hidinject.git
cd hidinject
pip3 install -r requirements.txt
```

---

## Usage

```bash
python3 main.py -i hci0
```

The tool walks you through an interactive flow:

```
1. Root check       — auto-relaunches via su if needed
2. Platform choice  — 1) Android   2) iPhone (iOS)
3. Adapter setup    — takes over hci0 as a fake keyboard
4. BLE scan         — lists nearby devices (name + MAC), you pick one
5. Force-pairing    — registers HID profile, connects PSM 1 → 17 → 19
6. Attack loop      — opens/closes apps, black wallpaper, loops forever
7. Ctrl+C           — clean shutdown, profile unregistered
```

### Command-line options

| Flag | Default | Description |
|---|---|---|
| `-i, --interface` | `hci0` | Bluetooth interface to use |

### Example session

```
$ python3 main.py -i hci0

  
  ██╗  ██╗██╗██████╗     ██╗███╗   ██╗     ██╗███████╗ ██████╗████████╗
  ██║ ██╔╝██║██╔══██╗    ██║████╗  ██║     ██║██╔════╝██╔════╝╚══██╔══╝
  █████╔╝ ██║██║  ██║    ██║██╔██╗ ██║     ██║█████╗  ██║        ██║
  ██╔═██╗ ██║██║  ██║    ██║██║╚██╗██║██   ██║██╔══╝  ██║        ██║
  ██║  ██╗██║██████╔╝    ██║██║ ╚████║╚█████╔╝███████╗╚██████╗   ██║
  ╚═╝  ╚═╝╚═╝╚═════╝     ╚═╝╚═╝  ╚═══╝ ╚════╝ ╚══════╝ ╚═════╝   ╚═╝
    This Project is Just For Fun.
    if You Use it for Criminal Activity We Are Not Responsible!
    [NASA Cyber Hackers Team]

[+] running as root

  Target platform:
   1) Android
   2) iPhone (iOS)
  choice > 1

[*] configuring hci0 as fake keyboard...
[+] adapter hci0 configured as fake keyboard
[*] scanning on hci0 ...

  #   MAC ADDRESS         NAME
  --------------------------------------------------
  1   5C:F3:70:AA:07:BD   Pixel 5
  2   58:28:39:E6:AE:1C   Ubuntu 22.04 LTS

  select target:
  target # (1-2) > 1
[+] target locked: 5C:F3:70:AA:07:BD (Pixel 5)
[*] connecting SDP -> 5C:F3:70:AA:07:BD (pairing trigger)
[+] HID channels established (ctrl 17 / intr 19)
[*] entering attack loop - press Ctrl+C to stop
[+] [loop 1] opened+closed Settings
[+] [loop 2] opened+closed Chrome
...
```

---

## Payload Reference

Beyond the built-in open/close loop, you can drive the target with a DuckyScript file via `core/duck.py`:

| Command | Example | What it does |
|---|---|---|
| `STRING` | `STRING hello world` | Types literal text |
| `DELAY` | `DELAY 500` | Pauses (ms) |
| `ENTER` / `TAB` / `ESC` etc. | `ENTER` | Named keypress |
| `MODIFIER key` | `GUI r` | Modifier combo (e.g., Win+R, Cmd+Space) |
| `REM` | `REM note` | Comment (ignored) |

Example `payload.txt`:

```
GUI h
DELAY 800
GUI s
DELAY 600
STRING airplane mode
ENTER
```

---

## Attack Loop

The attack runs in an endless cycle until you stop it:

```
┌─────────────────────────────────────────────────┐
│  for each app in APP_LIST:                      │
│      open launcher → type app name → ENTER      │
│      wait → back out (ALT+ESC / home)           │
├─────────────────────────────────────────────────┤
│  every N iterations:                            │
│      drive Settings → wallpaper → apply black   │
├─────────────────────────────────────────────────┤
│  loop forever until Ctrl+C                      │
└─────────────────────────────────────────────────┘
```

- **Android**: `GUI+<letter>` opens the launcher, typing finds the app, `ENTER` opens it, `ALT+ESC` closes it, `GUI+h` returns home.
- **iOS**: `GUI+SPACE` opens Spotlight, typing finds the app, `ENTER` opens it, `GUI+h` returns home.
- **Wallpaper**: drives the Settings UI by keystrokes to the wallpaper picker every `WALLPAPER_EVERY` loops (see `core/config.py` to tune frequency).

---

## Project Structure

```
hidinject/
├── main.py             # entry point: root check → platform → scan → attack loop
├── text_banner.py      # ASCII banner + colored logging helpers
├── requirements.txt    # python dependencies
├── setup.sh            # one-shot installer for NetHunter chroot
└── core/
    ├── config.py       # tunables (scan timeout, delays, app lists)
    ├── keys.py         # HID usage codes, char→key mapping
    ├── system.py       # root check, su auto-relaunch, adapter setup, dbus preflight
    ├── scanner.py      # BLE device discovery, name+MAC listing
    ├── injector.py     # L2CAP HID channel management, keystroke injection
    ├── duck.py         # DuckyScript interpreter
    └── payloads.py     # android/ios open-close loops + wallpaper routine
```

---

## Troubleshooting

| Problem | Likely cause | Fix |
|---|---|---|
| `hci0 not found` | Kernel doesn't expose raw HCI | Flash a NetHunter kernel, or use an OTG BT dongle (`-i hci1`) |
| `btmgmt ... Invalid Index` | Wrong index format | `btmgmt --index 0` (not `--index hci0`) on some versions |
| DBus registration fails | No system dbus-daemon | Run `dbus-daemon --system --fork` in the chroot |
| Target never pairs | Target is patched, or not discoverable/connectable | Verify target is in the affected-version list; Linux targets need Bluetooth panel open |
| Keystrokes land but nothing opens | Target's launcher doesn't index `GUI+letter` | Adjust timing in `core/config.py`, or use Spotlight/assistant instead |
| Errno 22 on PSM 19 during connect | Normal — pairing isn't finished yet | The retry loop handles this automatically |

---

## Legal & Ethics

> **This tool is for authorized security research and penetration testing only.** Unauthorized keystroke injection against devices you do not own or lack explicit written permission to test is illegal in most jurisdictions (e.g., CFAA, Computer Misuse Act).
>
> CVE-2023-45866 was responsibly disclosed by Marc Newlin (SkySafe) in December 2023. Patches have shipped for Android 11–14, current BlueZ, and macOS/iOS; this tool exists to verify defenses and demonstrate exposure on legacy/unpatched devices within your own lab.

---

## Credits

- **Marc Newlin** ([@_zc00l](https://twitter.com/marcnewlin) / [SkySafe](https://www.skysafe.io)) — original discovery and the [hi_my_name_is_keyboard](https://github.com/marcnewlin/hi_my_name_is_keyboard) reference PoC
- **BlueDucky** ([pentestfunctions](https://github.com/pentestfunctions/BlueDucky)) — DuckyScript integration ideas
- BlueZ project — the Bluetooth stack this tool drives

---
