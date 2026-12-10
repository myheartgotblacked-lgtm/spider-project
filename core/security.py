
import json
import subprocess
import platform

def run_powershell(command):
    if platform.system() != "Windows":
        return None

    try:
        result = subprocess.run(
            ["powershell", "-NoProfile", "-Command", command],
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode != 0:
            return None

        return result.stdout.strip()

    except Exception:
        return None


def check_antivirus():
    result = run_powershell(
        "Get-MpComputerStatus | "
        "Select-Object AntivirusEnabled,"
        "RealTimeProtectionEnabled,"
        "AntivirusSignatureLastUpdated | "
        "ConvertTo-Json"
    )

    if not result:
        return None

    try:
        return json.loads(result)
    except Exception:
        return None


def update_defender():
    result = run_powershell(
        "Update-MpSignature"
    )
    return result is not None


def open_windows_security():
    try:
        subprocess.Popen(
            ["cmd", "/c", "start", "", "windowsdefender:"],
            shell=False
        )
        return True
    except Exception:
        return False
