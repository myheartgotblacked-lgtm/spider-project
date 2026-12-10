import json
import platform
import os
import subprocess


def run_powershell(command, timeout=60):
    """Run a read-only or explicitly requested Windows security command."""
    if platform.system() != "Windows":
        return None

    try:
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command,
            ],
            capture_output=True,
            text=True,
            timeout=timeout,
            encoding="utf-8",
            errors="replace",
        )
        if result.returncode != 0:
            return None
        return result.stdout.strip()
    except (subprocess.TimeoutExpired, OSError):
        return None


def _json_result(output):
    if not output:
        return None
    try:
        return json.loads(output)
    except (json.JSONDecodeError, TypeError):
        return None


def check_antivirus():
    output = run_powershell(
        "Get-MpComputerStatus | Select-Object "
        "AntivirusEnabled,RealTimeProtectionEnabled,"
        "BehaviorMonitorEnabled,IoavProtectionEnabled,"
        "AntispywareEnabled,AntivirusSignatureVersion,"
        "AntivirusSignatureLastUpdated,QuickScanAge,FullScanAge "
        "| ConvertTo-Json -Depth 3"
    )
    return _json_result(output)


def check_firewall():
    output = run_powershell(
        "Get-NetFirewallProfile | Select-Object Name,Enabled "
        "| ConvertTo-Json -Depth 3"
    )
    data = _json_result(output)
    if isinstance(data, dict):
        return [data]
    return data


def get_threat_history():
    output = run_powershell(
        "Get-MpThreatDetection | Select-Object ThreatID,"
        "InitialDetectionTime,ActionSuccess,Resources "
        "| ConvertTo-Json -Depth 3"
    )
    data = _json_result(output)
    if data is None:
        return []
    return data if isinstance(data, list) else [data]


def update_defender():
    output = run_powershell(
        "Update-MpSignature -ErrorAction Stop",
        timeout=180,
    )
    return output is not None


def quick_scan():
    output = run_powershell(
        "Start-MpScan -ScanType QuickScan -ErrorAction Stop",
        timeout=180,
    )
    return output is not None


def full_scan():
    output = run_powershell(
        "Start-MpScan -ScanType FullScan -ErrorAction Stop",
        timeout=180,
    )
    return output is not None


def open_windows_security():
    try:
        if platform.system() != "Windows":
            return False
        os_command = ["cmd.exe", "/c", "start", "", "windowsdefender:"]
        subprocess.Popen(os_command, shell=False)
        return True
    except OSError:
        return False


def get_security_report():
    return {
        "antivirus": check_antivirus(),
        "firewall": check_firewall(),
        "threat_history": get_threat_history(),
    }
