import random

RESET  = "\033[0m"
BOLD   = "\033[1m"
RED    = "\033[91m"
GREEN  = "\033[92m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"

LOGO = r"""
  ██╗  ██╗██╗██████╗     ██╗███╗   ██╗     ██╗███████╗ ██████╗████████╗
  ██║ ██╔╝██║██╔══██╗    ██║████╗  ██║     ██║██╔════╝██╔════╝╚══██╔══╝
  █████╔╝ ██║██║  ██║    ██║██╔██╗ ██║     ██║█████╗  ██║        ██║
  ██╔═██╗ ██║██║  ██║    ██║██║╚██╗██║██   ██║██╔══╝  ██║        ██║
  ██║  ██╗██║██████╔╝    ██║██║ ╚████║╚█████╔╝███████╗╚██████╗   ██║
  ╚═╝  ╚═╝╚═╝╚═════╝     ╚═╝╚═╝  ╚═══╝ ╚════╝ ╚══════╝ ╚═════╝   ╚═╝
    This Project is Just For Fun.
    if You Use it for Criminal Activity We Are Not Responsible!
    [NASA Cyber Hackers Team]
"""

def color(text, c):
    return f"{c}{text}{RESET}"

def show_banner():
    print(color(LOGO, random.choice([RED, CYAN, GREEN, YELLOW])))
    print(color("  [*] authorized use only - run inside your own engagement scope\n", YELLOW))

def warn(msg): print(color(f"[!] {msg}", YELLOW))
def ok(msg):   print(color(f"[+] {msg}", GREEN))
def err(msg):  print(color(f"[x] {msg}", RED))
def info(msg): print(color(f"[*] {msg}", CYAN))