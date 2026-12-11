"""CPU / RAM / disk / network telemetry.  Author: Arian"""

from datetime import datetime
import os
import platform

import psutil

# The first cpu_percent(None) call always returns 0.0 - prime it once at import.
psutil.cpu_percent(interval=None)


def _system_root():
    if platform.system() == "Windows":
        return os.environ.get("SystemDrive", "C:") + "\\"
    return os.path.abspath(os.sep)


def get_system_status():
    """Return CPU, memory and system-volume usage percentages."""
    status = {"cpu": None, "ram": None, "disk": None}
    try:
        status["cpu"] = psutil.cpu_percent(interval=None)
    except Exception:
        pass
    try:
        status["ram"] = psutil.virtual_memory().percent
    except Exception:
        pass
    try:
        status["disk"] = psutil.disk_usage(_system_root()).percent
    except Exception:
        pass
    return status


def _gb(value):
    return f"{value / (1024 ** 3):.1f} GB"


def get_system_details():
    memory = psutil.virtual_memory()
    details = {
        "Computer": platform.node(),
        "Operating system": f"{platform.system()} {platform.release()} ({platform.version()})",
        "Processor": platform.processor() or platform.machine(),
        "CPU cores": f"{psutil.cpu_count(logical=False) or '?'} physical / {psutil.cpu_count(logical=True)} logical",
        "Memory": f"{_gb(memory.used)} used of {_gb(memory.total)}",
        "Boot time": datetime.fromtimestamp(psutil.boot_time()).strftime("%Y-%m-%d %H:%M:%S"),
        "Running processes": str(len(psutil.pids())),
    }
    try:
        disk = psutil.disk_usage(_system_root())
        details["System disk"] = f"{_gb(disk.used)} used of {_gb(disk.total)} ({_system_root()})"
    except Exception:
        pass
    try:
        battery = psutil.sensors_battery()
        if battery:
            plugged = "charging" if battery.power_plugged else "on battery"
            details["Battery"] = f"{battery.percent:.0f}% ({plugged})"
    except Exception:
        pass
    return details


_last_net = None


def get_network_rate():
    """Return (download_kbps, upload_kbps) since the previous call."""
    global _last_net
    import time
    try:
        counters = psutil.net_io_counters()
    except Exception:
        return 0.0, 0.0
    now = time.monotonic()
    if _last_net is None:
        _last_net = (now, counters.bytes_recv, counters.bytes_sent)
        return 0.0, 0.0
    then, recv, sent = _last_net
    _last_net = (now, counters.bytes_recv, counters.bytes_sent)
    elapsed = max(0.001, now - then)
    return (counters.bytes_recv - recv) / 1024 / elapsed, (counters.bytes_sent - sent) / 1024 / elapsed
