# 🕷️ SPIDER PROJECT 2.0
### Advanced Desktop System Security Dashboard

SPIDER PROJECT is a modern Windows desktop application built with **Python** and **PySide6**, featuring a futuristic black-and-red interface.

It provides a central dashboard for system monitoring, Windows Defender status, firewall information, folder inspection, and activity logging.

## ✨ Features

- 🕷️ Animated Spider Interface
- 🔴 Modern Black & Red Dashboard
- 🚀 Animated Startup Screen
- 📊 Live CPU, RAM, and Disk Monitoring
- 🛡️ Microsoft Defender Status
- 🔄 Defender Security Intelligence Update
- 🔍 Quick Scan and Full Scan (with user confirmation)
- 🧱 Windows Firewall Profile Status
- 📁 Folder Inspection
- 🔐 SHA-256 File Hash Calculation
- 📋 Security Threat History
- 📝 Activity Log
- ⚙️ Settings and Dashboard Navigation
- 🖥️ Windows System Tray Integration
- 🔗 Windows Security Launcher

## 🖥️ Requirements

- Windows 10 or Windows 11
- Python 3.10 or newer
- pip
- Internet connection for installing dependencies

## 📥 Installation

### 1. Download the project

Clone the repository:

```bash
git clone https://github.com/myheartgotblacked-lgtm/spider-project.git
```

Or download the ZIP archive and extract it.

### 2. Open the project folder

```bash
cd spider-project
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

### 4. Run the application

```bash
python main.py
```

On Windows, you can also use:

```text
Run_SPIDER_PROJECT.bat
```

## 📂 Project Structure

```text
spider-project/
│
├── main.py
├── requirements.txt
├── README.md
│
├── core/
│   ├── __init__.py
│   ├── security.py
│   ├── scanner.py
│   ├── system_monitor.py
│   └── logger.py
│
├── ui/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── spider.py
│   ├── splash.py
│   └── promo.py
│
└── assets/
    └── spider.png
```

*Some optional files may not be present in every distribution.*

## 🧩 Dashboard Sections

| Section | Description |
|---|---|
| Overview | Main dashboard and system summary |
| Defender Control | Defender status, updates, and scan requests |
| File Inspector | Folder inspection and SHA-256 hashes |
| System Monitor | CPU, RAM, and disk information |
| Activity Log | Application activity records |
| Settings | Application settings |

## 🔒 Security & Privacy

SPIDER PROJECT is designed to work alongside Windows security features.

- It does not disable or destroy Microsoft Defender.
- It does not bypass Windows security protections.
- File inspection calculates SHA-256 hashes.
- The scanner does not automatically delete files.
- Security operations require user confirmation.
- Some Windows security information may require appropriate permissions.

SPIDER PROJECT is a system dashboard and inspection utility, not a replacement for professional antivirus software.

## 🛠️ Troubleshooting

### ModuleNotFoundError

Install the dependencies again:

```bash
python -m pip install -r requirements.txt
```

### Python is not recognized

Install Python and enable **Add Python to PATH** during installation.

### Defender information is unavailable

Make sure Microsoft Defender and Windows Security are available and functioning correctly.

### Application does not launch

Run the application from CMD:

```bash
python main.py
```

Check the displayed traceback for the exact error.

### Missing project files

Make sure the downloaded archive was fully extracted and that `main.py`, `core/`, and `ui/` are in the correct locations.

## 👨‍💻 Developer

**ARIAN — ArianIsHere**

GitHub: https://github.com/myheartgotblacked-lgtm

Repository: https://github.com/myheartgotblacked-lgtm/spider-project

## ⭐ Support

If you like SPIDER PROJECT, consider starring the repository and sharing your feedback.

---

**SPIDER PROJECT 2.0 — YOUR DIGITAL SYSTEM GUARDIAN.**

Developed with Python & PySide6.
