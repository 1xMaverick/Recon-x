import os
import sys
import time
import subprocess
import signal
from datetime import datetime

# ------------------ CTRL+C HANDLER ------------------

def handle_interrupt(sig, frame):
    print("\n\n[!] Recon stopped by the user (Ctrl+C).")
    print("[!] Partial results (if any) are saved.")
    sys.exit(0)

signal.signal(signal.SIGINT, handle_interrupt)

# ------------------ UTILS ------------------

def run(cmd):
    return subprocess.run(cmd, shell=True, capture_output=True, text=True).stdout.strip()

def exists(tool):
    return subprocess.call(
        f"type {tool}",
        shell=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE
    ) == 0

# ------------------ TIME CONTROL ------------------

def time_left():
    return MAX_TIME - (time.time() - START_TIME)

def can_run(seconds):
    return time_left() > seconds

# ------------------ RECON FUNCTIONS ------------------

def subdomain_enum(domain):
    print("[+] Subdomain Enumeration")

    run(f"subfinder -silent -d {domain} -o {RECON_DIR}/subfinder.txt")
    run(f"assetfinder --subs-only {domain} > {RECON_DIR}/assetfinder.txt")
    run(
        f"curl -s 'https://crt.sh/?q=%25.{domain}&output=json' | "
        f"jq -r '.[].name_value' | sed 's/\\*\\.//g' | sort -u > {RECON_DIR}/crtsh.txt"
    )

    if MODE == "super" and can_run(3600):
        run(f"amass enum -passive -d {domain} -o {RECON_DIR}/amass.txt")

    run(f"cat {RECON_DIR}/*.txt | sort -u > {RECON_DIR}/all_subdomains.txt")

def port_scan(domain):
    print("[+] Port Scanning (Nmap)")
    run(f"nmap -p- --min-rate 1000 -T4 {domain} -oN {RECON_DIR}/nmap.txt")

def http_probe():
    print("[+] HTTP Probing + Tech Detection")
    run(
        f"httpx -l {RECON_DIR}/all_subdomains.txt "
        f"-status-code -tech-detect -o {RECON_DIR}/httpx.txt"
    )

def urls():
    print("[+] URL Collection")

    run(f"cat {RECON_DIR}/all_subdomains.txt | waybackurls > {RECON_DIR}/wayback.txt")
    run(f"gau -subs $(cat {RECON_DIR}/all_subdomains.txt) > {RECON_DIR}/gau.txt")

    if MODE == "super" and can_run(1800):
        run(f"katana -list {RECON_DIR}/all_subdomains.txt -silent -o {RECON_DIR}/katana.txt")

    run(
        f"cat {RECON_DIR}/wayback.txt {RECON_DIR}/gau.txt "
        f"{RECON_DIR}/katana.txt 2>/dev/null | sort -u > {RECON_DIR}/all_urls.txt"
    )

def nuclei_scan():
    print("[+] Nuclei Vulnerability Scan")

    severity = "critical,high" if MODE == "fast" else "medium,high,critical"
    run(
        f"nuclei -l {RECON_DIR}/all_urls.txt "
        f"-severity {severity} -o {REPORT_DIR}/vulnerabilities.txt"
    )

# ------------------ REPORT ------------------

def generate_report():
    print("[+] Generating Report")

    with open(f"{REPORT_DIR}/summary.txt", "w") as f:
        f.write(f"""
Target Recon Summary
====================
Target       : {DOMAIN}
Mode         : {MODE}
Duration     : {DURATION} hours
Start Time   : {START_DT}
End Time     : {datetime.now()}

Subdomains   : {len(open(f"{RECON_DIR}/all_subdomains.txt").readlines())}
URLs         : {len(open(f"{RECON_DIR}/all_urls.txt").readlines())}
""")

# ------------------ MAIN LOGIC ------------------

def main():
    global DOMAIN, MODE, MAX_TIME, DURATION
    global BASE_DIR, RECON_DIR, REPORT_DIR
    global START_TIME, START_DT

    if len(sys.argv) < 5:
        print("Usage: python3 recon-x.py -d <domain> --mode <fast|super> [--time hours]")
        sys.exit(1)

    DOMAIN = sys.argv[2]
    MODE = sys.argv[4]

    if MODE == "fast":
        MAX_TIME = 3600
        DURATION = 1

    elif MODE == "super":
        if "--time" in sys.argv:
            hrs = int(sys.argv[sys.argv.index("--time") + 1])
            if hrs < 3 or hrs > 6:
                print("[!] Super mode must be between 3–6 hours")
                sys.exit(1)
            MAX_TIME = hrs * 3600
            DURATION = hrs
        else:
            MAX_TIME = 3 * 3600
            DURATION = 3
    else:
        print("[!] Invalid mode (use fast or super)")
        sys.exit(1)

    BASE_DIR = os.path.abspath(DOMAIN)
    RECON_DIR = os.path.join(BASE_DIR, "recon")
    REPORT_DIR = os.path.join(BASE_DIR, "report")

    os.makedirs(RECON_DIR, exist_ok=True)
    os.makedirs(REPORT_DIR, exist_ok=True)

    show_banner()

    START_TIME = time.time()
    START_DT = datetime.now()

    subdomain_enum(DOMAIN)

    if can_run(1200):
        port_scan(DOMAIN)

    http_probe()
    urls()
    nuclei_scan()
    generate_report()

    print(f"[+] Recon Completed Successfully for {DOMAIN}")
    print(f"[+] Results saved under: {BASE_DIR}")

# ==================================================
# BANNER SYSTEM (UI ONLY – AT BOTTOM)
# ==================================================

import random

GREEN  = "\033[92m"
CYAN   = "\033[96m"
PURPLE = "\033[95m"
BLUE   = "\033[94m"
YELLOW = "\033[93m"
WHITE  = "\033[97m"
RESET  = "\033[0m"

def show_banner():
    banners = [

        # OPTION 1 – FIXED GREEN
        (GREEN, r"""
██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗      ██╗  ██╗
██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║      ╚██╗██╔╝
██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║       ╚███╔╝ 
██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║       ██╔██╗ 
██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║      ██╔╝ ██╗
╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝      ╚═╝  ╚═╝

        Recon-X : Time-Bound Reconnaissance Framework
"""),

        (CYAN, r"""
 ______    _______  _______  _______  __    _    __   __ 
|    _ |  |       ||       ||       ||  |  | |  |  |_|  |
|   | ||  |    ___||       ||   _   ||   |_| |  |       |
|   |_||_ |   |___ |       ||  | |  ||       |  |       |
|    __  ||    ___||      _||  |_|  ||  _    |   |     | 
|   |  | ||   |___ |     |_ |       || | |   |  |   _   |
|___|  |_||_______||_______||_______||_|  |__|  |__| |__|
"""),

        (PURPLE, r"""
:::::::::  :::::::::: ::::::::   ::::::::  ::::    :::      :::    ::: 
:+:    :+: :+:       :+:    :+: :+:    :+: :+:+:   :+:      :+:    :+: 
+:+    +:+ +:+       +:+        +:+    +:+ :+:+:+  +:+       +:+  +:+  
+#++:++#:  +#++:++#  +#+        +#+    +:+ +#+ +:+ +#+        +#++:+   
+#+    +#+ +#+       +#+        +#+    +#+ +#+  +#+#+#       +#+  +#+  
#+#    #+# #+#       #+#    #+# #+#    #+# #+#   #+#+#      #+#    #+# 
###    ### ########## ########   ########  ###    ####      ###    ### 
"""),

        (BLUE, r"""
 ______  _______ ______ _____  ______     _    _ 
(_____ \(_______) _____) ___ \|  ___ \   \ \  / /
 _____) )_____ | /    | |   | | |   | |   \ \/ / 
(_____ (|  ___)| |    | |   | | |   | |    )  (  
      | | |____| \____| |___| | |   | |   / /\ \ 
      |_|_______)______)_____/|_|   |_|  /_/  \_\
"""),

        (YELLOW, r"""
   ____    U _____ u   ____   U  ___ u  _   _          __  __   
U |  _"\ u \| ___"|/U /"___|   \/"_ \/ | \ |"|         \ \/"/   
 \| |_) |/  |  _|"  \| | u     | | | |<|  \| |>        /\  /\   
  |  _ <    | |___   | |/__.-,_| |_| |U| |\  |u       U /  \ u  
  |_| \_\   |_____|   \____|\_)-\___/  |_| \_|         /_/\_\   
  //   \\_  <<   >>  _// \\      \\    ||   \\,-.    ,-,>> \\_  
 (__)  (__)(__) (__)(__)(__)    (__)   (_")  (_/      \_)  (__)
"""),

        (WHITE, r"""
_____________________________________   __   ____  __
___  __ \__  ____/_  ____/_  __ \__  | / /   __  |/ /
__  /_/ /_  __/  _  /    _  / / /_   |/ /    __    / 
_  _, _/_  /___  / /___  / /_/ /_  /|  /     _    |  
/_/ |_| /_____/  \____/  \____/ /_/ |_/      /_/|_|  
""")
    ]

    color, art = random.choice(banners)
    print("\033[0m" + color + art + RESET)

# ------------------ ENTRY POINT ------------------

if __name__ == "__main__":
    main()
