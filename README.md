# 🕷️ SPIDER PROJECT — v4.0.0 "Venom Shield"
### Advanced Desktop Security Center for Windows

**Created by Arian (ArianIsHere)**

SPIDER PROJECT is a Windows security center built with **Python** and **PySide6**, with a futuristic black-and-red interface. It works *with* Microsoft Defender — controlling scans, updates and threats — and adds its own **Smart Scan** heuristic engine, a **quarantine**, a **Downloads Guard** and a read-only **system audit**.

## ✨ What's new in 4.0.0

### 🛡️ Antivirus features
- **Smart Scan engine** — SPIDER's own heuristic analyser. Detects:
  - fake double extensions (`invoice.pdf.exe`)
  - hidden right-to-left (RTLO) characters in file names
  - Windows programs disguised as PDFs, images or documents
  - packed / encrypted executables (entropy + UPX detection)
  - dangerous script behaviour: encoded/hidden PowerShell, downloaders, shadow-copy deletion, disabling Defender, adding exclusions, startup persistence, certutil abuse…
  - fake system process names outside `System32`
  - files whose SHA-256 is in **your own blocklist**
- **Risk levels** — Clean, Low, Suspicious, High, Critical with a 0–100 score and the reasons behind it
- **SPIDER Quarantine** — isolate files (encoded so they can't run), restore or delete permanently
- **Downloads Guard** — every new file in Downloads is analysed automatically, with tray alerts
- **Defender custom scan** for any file or folder, plus quick, full and **offline (boot-time) scan**
- **Threat Center** — threat names, severity, status, affected files, and *Remove active threats*
- **Defender exclusions audit** — shows what Defender has been told to ignore (a favourite malware trick)
- **System Audit** — startup programs, suspicious processes and listening network ports
- **Digital signature check** for any scanned file
- **Security Score** (0–100) with a list of what to fix
- **Export report** as HTML or JSON

### 🎨 Interface
- Animated security-score gauge, live sparkline charts for CPU / RAM / disk / network
- Protection status chips, toast notifications, real page fade transitions
- New splash screen with loading steps (click to skip)
- Tables with colour-coded risk, sorting and detail view

### 🐞 Bug fixes
- Version mismatch — the CMD launcher and the log said **2.0** while the app said 3.1.0. The version now lives only in `core/version.py`
- Quick/Full scans timed out after 3 minutes and were reported as failed
- CPU always showed 0% on the first refresh
- Persian / non-English paths were garbled in PowerShell output
- Real PowerShell error messages were hidden
- Defender dates displayed as raw `/Date(...)/`
- A second launch created a second tray icon — SPIDER is now single-instance
- Closing during a task could crash with *QThread destroyed while running*
- The app became unreachable when the system tray was unavailable
- The launcher re-installed dependencies on every start (and failed offline)
- Console windows flashed when Defender commands ran
- The log file grew forever — it now rotates at 1 MB
- Compiled `__pycache__` files and the personal log were committed to the repository

## 💻 Command line (CMD)

Open CMD inside the project folder:

```bat
spider --version
spider --about
spider --status
spider --scan "%USERPROFILE%\Downloads"
spider --scan "D:\folder" --json
spider --defender-scan quick
spider --minimized
```

`spider.cmd` is a shortcut for `python main.py`, so `python main.py --version` works the same way.
`--scan` returns exit code **1** when a High/Critical file is found — handy for scripts.

## 🖥️ Requirements

- Windows 10 or Windows 11 with Microsoft Defender
- Python 3.10 or newer
- `PySide6`, `psutil` (installed automatically by the launcher)

> Showing Defender exclusions and all listening ports needs **Run as administrator**.

## 📥 Installation

```bash
git clone https://github.com/myheartgotblacked-lgtm/spider-project.git
cd spider-project
python -m pip install -r requirements.txt
python main.py
```

Or just double-click **`Run_SPIDER_PROJECT.bat`**.

## 📂 Project structure

```text
spider-project/
├── main.py                  # entry point (GUI + CLI)
├── Run_SPIDER_PROJECT.bat   # Windows launcher
├── spider.cmd               # CMD shortcut
├── requirements.txt
├── core/
│   ├── version.py           # version, author, changelog (single source of truth)
│   ├── cli.py               # command line mode
│   ├── security.py          # Defender / firewall / threats / scans
│   ├── scanner.py           # Smart Scan heuristic engine + blocklist
│   ├── quarantine.py        # SPIDER quarantine
│   ├── audit.py             # startup / processes / ports audit
│   ├── report.py            # HTML / JSON reports
│   ├── system_monitor.py    # CPU / RAM / disk / network
│   ├── settings.py          # saved preferences
│   ├── logger.py            # rotating activity log
│   └── paths.py
├── ui/
│   ├── dashboard.py         # main window
│   ├── widgets.py           # gauge, sparklines, chips, toasts, background
│   ├── theme.py             # colours + stylesheet
│   ├── splash.py
│   ├── spider.py
│   └── promo.py
├── assets/spider.png
└── data/                    # created at runtime (log, settings, quarantine, reports) - not committed
```

## 🧩 Dashboard sections

| Section | Description |
|---|---|
| Overview | Security score, protection chips, live telemetry, quick actions |
| Protection | Defender engine status, updates, quick / full / custom / offline scans, firewall |
| Threat Center | Detected threats, remove active threats, exclusions audit |
| Smart Scan | Heuristic file analysis with quarantine, blocklist and signature check |
| Quarantine | Restore or permanently delete isolated files |
| System Audit | Startup programs, suspicious processes, listening ports |
| Monitor | CPU, memory, disk, network with live charts |
| Activity Log | Filterable log, open or clear |
| Settings | Downloads Guard, notifications, tray, animations, blocklist |
| Updates & About | Version, CLI usage, release history |

## 🔒 Security & privacy

- SPIDER **never** disables Defender, never adds exclusions and never changes firewall rules.
- Every action that changes something (scans, removal, quarantine, restore) asks for confirmation.
- Smart Scan is a heuristic helper, not a replacement for Microsoft Defender — use both together.
- Everything stays on your PC; nothing is uploaded.

## 👨‍💻 Developer

**Arian — ArianIsHere**

GitHub: https://github.com/myheartgotblacked-lgtm
Repository: https://github.com/myheartgotblacked-lgtm/spider-project

---

**SPIDER PROJECT — YOUR DIGITAL SYSTEM GUARDIAN.**
Designed & developed by Arian with Python & PySide6.
