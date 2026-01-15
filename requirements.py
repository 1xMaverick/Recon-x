#!/usr/bin/env python3

import subprocess
import os
import sys
import shutil
import signal

# -------------------- HELPERS --------------------

def run(cmd):
    subprocess.run(cmd, shell=True, check=False)

def exists(cmd):
    return shutil.which(cmd) is not None

def banner(msg):
    print(f"\n[+] {msg}")

def info(msg):
    print(f"[*] {msg}")

def success(msg):
    print(f"[✔] {msg}")

def warn(msg):
    print(f"[!] {msg}")

# -------------------- CTRL+C HANDLER --------------------

def handle_interrupt(sig, frame):
    print("\n\n[!] Installation stopped by the user (Ctrl+C).")
    print("[!] No further changes were made.")
    sys.exit(0)

signal.signal(signal.SIGINT, handle_interrupt)

# -------------------- START --------------------

banner("AutoReconX Requirements Installer")

if os.name != "posix":
    warn("This installer supports Linux only.")
    sys.exit(1)

# -------------------- SUDO CHECK --------------------

banner("Checking sudo access")
run("sudo -v")

# -------------------- GO INSTALL --------------------

banner("Checking Go installation")

if exists("go"):
    success("Go already installed")
else:
    info("Go not found, installing Go")
    run("sudo apt update")
    run("sudo apt install -y golang")

# -------------------- PATH FIX --------------------

banner("Checking GOPATH configuration")

bashrc = os.path.expanduser("~/.bashrc")
go_bin = subprocess.getoutput("go env GOPATH") + "/bin"
export_line = f"export PATH=$PATH:{go_bin}"

if os.path.exists(bashrc):
    with open(bashrc, "r") as f:
        content = f.read()
else:
    content = ""

if export_line not in content:
    info("Adding GOPATH/bin to PATH")
    with open(bashrc, "a") as f:
        f.write(f"\n{export_line}\n")
else:
    success("GOPATH/bin already in PATH")

os.environ["PATH"] += ":" + go_bin

# -------------------- SYSTEM TOOLS --------------------

banner("Checking system dependencies")

SYSTEM_TOOLS = ["curl", "jq", "nmap", "git"]
missing_system = [t for t in SYSTEM_TOOLS if not exists(t)]

if not missing_system:
    success("All system tools already installed")
else:
    info(f"Installing system tools: {', '.join(missing_system)}")
    run("sudo apt update")
    run(f"sudo apt install -y {' '.join(missing_system)}")

# -------------------- GO TOOLS --------------------

banner("Checking Go-based security tools")

GO_TOOLS = {
    "subfinder": "github.com/projectdiscovery/subfinder/v2/cmd/subfinder@latest",
    "assetfinder": "github.com/tomnomnom/assetfinder@latest",
    "amass": "github.com/owasp-amass/amass/v4/...@latest",
    "httpx": "github.com/projectdiscovery/httpx/cmd/httpx@latest",
    "nuclei": "github.com/projectdiscovery/nuclei/v2/cmd/nuclei@latest",
    "katana": "github.com/projectdiscovery/katana/cmd/katana@latest",
    "gau": "github.com/lc/gau/v2/cmd/gau@latest",
    "waybackurls": "github.com/tomnomnom/waybackurls@latest"
}

for tool, repo in GO_TOOLS.items():
    if exists(tool):
        success(f"{tool} already installed")
    else:
        info(f"Installing {tool}")
        run(f"go install {repo}")

# -------------------- PYTHON ENVIRONMENT --------------------

banner("Checking Python environment")

is_kali = False
if os.path.exists("/etc/os-release"):
    if "Kali" in open("/etc/os-release").read():
        is_kali = True

if is_kali:
    info("Kali Linux detected")
    info("Skipping pip installs (externally managed environment)")
    success("Python environment OK")
else:
    if exists("pip3"):
        info("Installing Python dependencies")
        run("pip3 install --upgrade pip")
        run("pip3 install requests")
        success("Python dependencies installed")
    else:
        warn("pip3 not found, skipping Python dependencies")

# -------------------- FINAL STATUS --------------------

banner("Final Status")

all_ok = True

for tool in SYSTEM_TOOLS + list(GO_TOOLS.keys()):
    if exists(tool):
        success(f"{tool} OK")
    else:
        warn(f"{tool} NOT FOUND")
        all_ok = False

if all_ok:
    banner("All requirements are installed and ready 🎉")
    print("[+] You can now run AutoReconX safely")
else:
    banner("Some tools may be missing")
    print("[!] Restart terminal and re-run this script if needed")
