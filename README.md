# 🕷️ SPIDER PROJECT

### Advanced Desktop Security Dashboard

A modern desktop security dashboard built with **Python and PySide6**, featuring a futuristic red-and-black interface.

SPIDER PROJECT is designed to provide a visual control center for system monitoring, Microsoft Defender status, folder scanning, and developer project showcases.

---

## ✨ Features

- 🕷️ Animated Spider Interface
- 🔴 Modern Red & Black UI
- 📊 CPU, RAM and Disk Monitoring
- 🛡️ Microsoft Defender Status Checker
- 🔄 Microsoft Defender Update
- 📁 Folder Scanner
- 🔐 SHA-256 File Hash Calculation
- 🖥️ Windows Security Launcher
- 🌐 Developer Showcase / GitHub Page
- 🎨 Animated Dashboard Effects

## 🖥️ Requirements

Before installing, make sure you have:

- Windows 10 or Windows 11
- Python 3.10 or newer
- pip
- Internet connection for installing dependencies

## 📥 Installation Guide

### 1. Download the project

Clone the repository:

```bash
git clone https://github.com/myheartgotblacked-lgtm/spider-project.git
```

Or download the ZIP file from GitHub and extract it.

### 2. Open the project folder

```bash
cd spider-project
```

### 3. Install dependencies

```bash
python -m pip install -r requirements.txt
```

If you don't have a requirements.txt file, install the main dependencies:

```bash
python -m pip install PySide6 psutil
```

### 4. Run SPIDER PROJECT

```bash
python main.py
```

The application should now launch.

---

## 📂 Project Structure

```text
spider-project/
│
├── main.py
├── requirements.txt
│
├── core/
│   ├── __init__.py
│   ├── security.py
│   ├── scanner.py
│   └── system_monitor.py
│
├── ui/
│   ├── __init__.py
│   ├── dashboard.py
│   ├── spider.py
│   └── promo.py
│
└── assets/
```

## ⚙️ Main Modules

| Module | Description |
|---|---|
| dashboard.py | Main application interface |
| spider.py | Animated spider graphics |
| promo.py | Developer showcase |
| security.py | Windows Defender integration |
| scanner.py | Folder scanning and SHA-256 |
| system_monitor.py | System performance monitoring |

## 🔒 Security Information

SPIDER PROJECT uses Windows Defender integration for status checks and update requests.

- Defender settings are not disabled or bypassed.
- Folder scanning calculates SHA-256 hashes.
- The scanner does not delete files.
- Security updates are requested with user confirmation.

Run with appropriate Windows permissions when required.

## 🛠️ Troubleshooting

**Problem: ModuleNotFoundError**

Install dependencies again:

```bash
python -m pip install -r requirements.txt
```

**Problem: Python is not recognized**

Install Python and enable the "Add Python to PATH" option.

**Problem: Defender status cannot be read**

Check that Microsoft Defender is available and Windows Security is functioning correctly.

**Problem: Application does not launch**

Run:

```bash
python main.py
```

Then check the error displayed in CMD.

## 👨‍💻 Developer

**ARIAN — ArianIsHere**

GitHub Profile:

https://github.com/myheartgotblacked-lgtm

## ⭐ Support the Project

If you like SPIDER PROJECT, visit the GitHub repository, explore the source code, and consider giving it a star.

---

**SPIDER PROJECT — YOUR DIGITAL SYSTEM GUARDIAN.**

*Developed with Python & PySide6.*
