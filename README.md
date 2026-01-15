# Recon-X ⚡  
### Time-Bound Reconnaissance Framework for Pentesting & Bug Bounty

Recon-X is a time-bound reconnaissance automation framework designed for penetration testers and bug bounty hunters.  
It balances **speed vs depth** using mode-driven reconnaissance while producing **clean, structured, target-based output**.

Unlike basic recon scripts, Recon-X is **time-aware**, **mode-controlled**, and optimized for real-world security engagements.

---

## ✨ Features

- ⚡ Fast Recon mode (1 hour)
- 🧠 Super Recon mode (3–6 hours)
- Multi-source subdomain enumeration
- Port scanning using Nmap
- Live host probing with HTTP status codes
- Technology stack detection
- URL discovery (historical + crawling)
- Vulnerability scanning using Nuclei
- Smart task skipping based on remaining time
- Clean, organized output per target

---

## 🧰 Tools Used

- subfinder  
- assetfinder  
- amass  
- httpx  
- nmap  
- waybackurls  
- gau  
- katana  
- nuclei  
- jq  
- curl  

---

## 📦 Installation

## 1️⃣ Clone the Repository

```bash
git clone https://github.com/1xMaverick/recon-x.git
cd recon-x
```
## 2️⃣ Install Requirements
Recon-X relies on several external security tools.
An automated checker is provided.
```bash
python3 requirements.py
```
#### What `requirements.py` does

- Checks if required tools are already installed  
- Clearly reports installed vs missing tools  
- Installs Go-based tools when required  
- Uses `apt` for system-level dependencies  
- Handles partial installs and user interruption safely  

---

### ⚠️ System Requirements

- Linux (tested on Kali Linux / Ubuntu)  
- Go installed (`go version`)  
- `sudo` privileges (for system tools)  
- `$GOPATH/bin` added to `$PATH`
Example:
```bash
export PATH=$PATH:$(go env GOPATH)/bin
```

## 🚀 Usage
Recon-X supports two reconnaissance modes depending on time constraints.

###⚡ Fast Recon Mode (1 Hour)
```bash
python3 recon-x.py -d example.com --mode fast
```
Fast mode focuses on **speed** and **high-signal results**.

**Includes**
- Passive subdomain enumeration  
- Live host detection  
- Tech stack identification  
- Fast URL discovery  
- Critical & High severity vulnerability scanning  

**Best for**
- CTFs  
- Quick bug bounty recon  
- Large scopes  

---

### 🧠 Super Recon Mode (3–6 Hours)

**Default (3 hours):**
```bash
python3 recon-x.py -d example.com --mode super
```
**Custom duration (example: 5 hours):**
```bash
python3 recon-x.py -d example.com --mode super --time 5
```
**Constraints**
- Minimum: **3 hours**  
- Maximum: **6 hours**  

Super mode enables **deep reconnaissance**.

**Includes**
- All Fast Recon features  
- Port scanning (Nmap)  
- Active subdomain enumeration  
- Deep crawling  
- Full Nuclei vulnerability scanning  

**Best for**
- Pentesting engagements  
- High-value bug bounty targets  
- Research environments
## 🧠 How It Works
Recon-X follows a **structured execution flow**:

1. Subdomain enumeration from multiple sources  
2. Port scanning to identify exposed services  
3. HTTP probing with tech stack detection  
4. URL discovery using historical and active sources  
5. Vulnerability scanning using Nuclei templates  
6. Automatic report generation  

Tasks are **executed or skipped dynamically** based on the remaining time in the selected mode.

---

## 📁 Output Structure

All results are stored in a **clean, target-based directory**.
```bash
example.com/
├── recon/
│   ├── all_subdomains.txt
│   ├── httpx.txt
│   ├── all_urls.txt
│   ├── nmap.txt
│   └── ...
├── report/
│   ├── summary.txt
│   └── vulnerabilities.txt
```
## 📊 Report Summary

After execution, a summary report is generated at:
```bash
report/summary.txt
```
**This includes**
- Recon mode used  
- Execution time  
- Total subdomains discovered  
- Total URLs collected  

## ⚠️ Disclaimer
Recon-X is intended for authorized security testing and educational purposes only.
Do not use this tool against systems you do not own or have explicit permission to test.
