"""
Read-only system audit: startup programs, suspicious processes, open ports.
Nothing is changed - SPIDER only shows you what is there.

Author: Arian (ArianIsHere)
"""

import os
import platform

import psutil

from core.scanner import SYSTEM_NAMES, _in_risky_location

IS_WINDOWS = platform.system() == "Windows"
SCRIPT_HOSTS = ("wscript", "cscript", "mshta", "powershell", "rundll32", "regsvr32", "cmd.exe")


def _startup_flags(command):
    flags = []
    lower = command.lower()
    if any(host in lower for host in SCRIPT_HOSTS):
        flags.append("Starts through a script host")
    temp = os.environ.get("TEMP", "")
    if temp and temp.lower() in lower:
        flags.append("Runs from the Temp folder")
    if "-enc" in lower or "hidden" in lower:
        flags.append("Hidden / encoded command")
    return flags


def get_startup_items():
    items = []
    if IS_WINDOWS:
        import winreg
        keys = [
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKCU Run"),
            (winreg.HKEY_CURRENT_USER, r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKCU RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\Run", "HKLM Run"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\Microsoft\Windows\CurrentVersion\RunOnce", "HKLM RunOnce"),
            (winreg.HKEY_LOCAL_MACHINE, r"Software\WOW6432Node\Microsoft\Windows\CurrentVersion\Run", "HKLM Run (32-bit)"),
        ]
        for hive, path, label in keys:
            try:
                with winreg.OpenKey(hive, path) as key:
                    index = 0
                    while True:
                        try:
                            name, value, _ = winreg.EnumValue(key, index)
                        except OSError:
                            break
                        items.append({"name": name, "command": str(value), "source": label,
                                      "flags": _startup_flags(str(value))})
                        index += 1
            except OSError:
                continue
        folders = [
            (os.path.join(os.environ.get("APPDATA", ""), r"Microsoft\Windows\Start Menu\Programs\Startup"), "User Startup folder"),
            (os.path.join(os.environ.get("PROGRAMDATA", ""), r"Microsoft\Windows\Start Menu\Programs\StartUp"), "All users Startup folder"),
        ]
        for folder, label in folders:
            try:
                for name in os.listdir(folder):
                    if name.lower() == "desktop.ini":
                        continue
                    full = os.path.join(folder, name)
                    items.append({"name": name, "command": full, "source": label,
                                  "flags": _startup_flags(full)})
            except OSError:
                continue
    return items


def get_suspicious_processes():
    results = []
    for proc in psutil.process_iter(["pid", "name", "exe", "username"]):
        try:
            name = (proc.info.get("name") or "").lower()
            exe = proc.info.get("exe") or ""
            flags = []
            if exe and _in_risky_location(exe) and exe.lower().endswith(".exe"):
                flags.append("Running from Temp/AppData")
            if name in SYSTEM_NAMES and exe and "system32" not in exe.lower() and name != "explorer.exe":
                flags.append("System name outside System32")
            if name == "explorer.exe" and exe and not exe.lower().endswith(r"\windows\explorer.exe"):
                flags.append("Fake explorer.exe location")
            if flags:
                results.append({"pid": proc.info["pid"], "name": proc.info.get("name"), "exe": exe,
                                "user": proc.info.get("username") or "-", "flags": flags})
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return results


def get_listening_ports():
    rows = []
    try:
        connections = psutil.net_connections(kind="inet")
    except (psutil.AccessDenied, PermissionError):
        return {"admin_required": True, "items": []}
    names = {}
    for conn in connections:
        if conn.status != psutil.CONN_LISTEN or not conn.laddr:
            continue
        pid = conn.pid or 0
        if pid not in names:
            try:
                names[pid] = psutil.Process(pid).name() if pid else "System"
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                names[pid] = "?"
        rows.append({"address": conn.laddr.ip, "port": conn.laddr.port, "pid": pid,
                     "process": names[pid], "exposed": conn.laddr.ip in ("0.0.0.0", "::")})
    rows.sort(key=lambda r: r["port"])
    return {"admin_required": False, "items": rows}


def full_audit():
    return {
        "startup": get_startup_items(),
        "processes": get_suspicious_processes(),
        "ports": get_listening_ports(),
    }
