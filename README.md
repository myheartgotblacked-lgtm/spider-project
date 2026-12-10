# 🕷️ SPIDER PROJECT 3.1.1
### Advanced Desktop System Security Dashboard

**SPIDER PROJECT** is a modern Windows desktop system monitoring and security dashboard built with **Python** and **PySide6**.

Featuring a futuristic black-and-red interface, animated visual effects, system monitoring tools, and Windows security information, SPIDER PROJECT brings essential system utilities together in one desktop application.

## ✨ Features

### 🎨 Interface & Experience
- 🕷️ Animated Spider Interface
- 🔴 Modern Black & Red Cyber Dashboard
- 🌌 Animated Background with Particles and Grid Effects
- 🚀 Animated Startup Screen
- 🕒 Live Dashboard Clock
- 🖥️ Windows System Tray Integration
- 📑 Dashboard Navigation
- 📢 Updates and Changelog Section

### 🛡️ Security Tools
- Microsoft Defender Status
- Defender Security Intelligence Update
- Quick Scan and Full Scan with User Confirmation
- Windows Firewall Profile Status
- Security Threat History
- Windows Security Launcher

### 📊 System Tools
- Live CPU Monitoring
- RAM Usage Monitoring
- Disk Usage Monitoring
- Folder Inspection
- SHA-256 File Hash Calculation
- Application Activity Log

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

You can also use the Windows launcher if included:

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
│   ├── logger.py
│   ├── version.py
│   └── defender_bridge.py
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

*The exact files may vary between releases.*

## 🧩 Dashboard Sections

| Section | Description |
|---|---|
| Overview | Main dashboard and system summary |
| Defender Control | Defender status, updates, and scan requests |
| File Inspector | Folder inspection and SHA-256 hashes |
| System Monitor | CPU, RAM, and disk information |
| Activity Log | Application activity records |
| Updates | Version information and changelog |
| Settings | Application settings |

## 🔄 Version History

### Version 3.1.1
- Improved Qt painting stability.
- Removed problematic widget-level graphics effects.
- Updated startup and dialog fade animations.
- Simplified dashboard page transitions.
- Improved compatibility of custom-painted widgets.

### Version 3.1.0
- Added Updates and Changelog section.
- Added version information.
- Improved dashboard presentation.

### Version 2.0
- Introduced the main security dashboard.
- Added system monitoring.
- Added Defender status and scan controls.
- Added folder inspection and activity logging.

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

Install dependencies:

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

Make sure the archive is fully extracted and that `main.py`, `core/`, and `ui/` are in the correct locations.

## 👨‍💻 Developer

**ARIAN — ArianIsHere**

GitHub: https://github.com/myheartgotblacked-lgtm

Repository: https://github.com/myheartgotblacked-lgtm/spider-project

## ⭐ Support

If you like SPIDER PROJECT, consider starring the repository and sharing your feedback.

---

**SPIDER PROJECT 3.1.1 — YOUR DIGITAL SYSTEM GUARDIAN.**

Developed with Python & PySide6.
