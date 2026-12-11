"""
Microsoft Defender / Windows Firewall integration.

Everything here goes through the official Defender PowerShell cmdlets.
SPIDER never disables protection, never adds exclusions and never changes
firewall rules - it reads status and starts actions the user confirmed.

Author: Arian (ArianIsHere)
"""

from datetime import datetime, timezone
import json
import os
import platform
import re
import subprocess
import time

IS_WINDOWS = platform.system() == "Windows"
_NO_WINDOW = getattr(subprocess, "CREATE_NO_WINDOW", 0)

# Forces UTF-8 output so Persian / non-English paths are not garbled.
_PS_PREFIX = (
    "[Console]::OutputEncoding=[System.Text.Encoding]::UTF8;"
    "$ProgressPreference='SilentlyContinue';"
)

SEVERITY = {0: "Unknown", 1: "Low", 2: "Moderate", 4: "High", 5: "Severe"}


class SecurityError(RuntimeError):
    """Raised when a Windows security command fails."""


def _powershell_args(command):
    return [
        "powershell.exe", "-NoProfile", "-NonInteractive",
        "-Command", _PS_PREFIX + command,
    ]


def _clean_error(text):
    lines = [line.strip() for line in (text or "").splitlines() if line.strip()]
    for line in lines:
        if not line.startswith(("At line:", "+", "CategoryInfo", "FullyQualifiedErrorId")):
            return line
    return lines[0] if lines else "The Windows security command failed."


def ps_quote(value):
    return "'" + str(value).replace("'", "''") + "'"


def run_powershell(command, timeout=90):
    if not IS_WINDOWS:
        raise SecurityError("This feature needs Windows 10/11 with Microsoft Defender.")
    try:
        result = subprocess.run(
            _powershell_args(command),
            capture_output=True, text=True, timeout=timeout,
            encoding="utf-8", errors="replace", creationflags=_NO_WINDOW,
        )
    except subprocess.TimeoutExpired:
        raise SecurityError(f"Windows did not answer within {timeout} seconds.")
    except OSError as exc:
        raise SecurityError(f"PowerShell could not be started: {exc}")
    if result.returncode != 0:
        raise SecurityError(_clean_error(result.stderr))
    return result.stdout.strip()


def _json(output):
    if not output:
        return None
    try:
        return json.loads(output)
    except (json.JSONDecodeError, TypeError):
        return None


def _as_list(data):
    if data is None:
        return []
    return data if isinstance(data, list) else [data]


_DATE_RE = re.compile(r"/Date\((-?\d+)")


def parse_date(value):
    """Turn PowerShell '/Date(1702...)/' or ISO strings into readable text."""
    if not value:
        return "-"
    if isinstance(value, dict):
        value = value.get("value") or value.get("DateTime") or ""
    text = str(value)
    match = _DATE_RE.search(text)
    try:
        if match:
            stamp = int(match.group(1)) / 1000
            return datetime.fromtimestamp(stamp, timezone.utc).astimezone().strftime("%Y-%m-%d %H:%M")
        return datetime.fromisoformat(text.replace("Z", "+00:00")).strftime("%Y-%m-%d %H:%M")
    except (ValueError, OSError, OverflowError):
        return text


def _as_bool(value):
    if isinstance(value, bool):
        return value
    if isinstance(value, (int, float)):
        return value != 0
    if isinstance(value, str):
        return value.strip().lower() in ("true", "1", "yes")
    return None


# --------------------------------------------------------------- status ----

STATUS_FIELDS = [
    "AMServiceEnabled", "AntivirusEnabled", "RealTimeProtectionEnabled",
    "BehaviorMonitorEnabled", "IoavProtectionEnabled", "OnAccessProtectionEnabled",
    "AntispywareEnabled", "IsTamperProtected", "NISEnabled",
    "AntivirusSignatureVersion", "AntivirusSignatureLastUpdated", "AntivirusSignatureAge",
    "QuickScanAge", "FullScanAge", "QuickScanEndTime", "AMProductVersion", "AMEngineVersion",
]


def get_defender_status():
    output = run_powershell(
        "Get-MpComputerStatus -ErrorAction Stop | Select-Object "
        + ",".join(STATUS_FIELDS) + " | ConvertTo-Json -Depth 3 -Compress"
    )
    data = _json(output)
    if not isinstance(data, dict):
        raise SecurityError("Microsoft Defender returned no status. Another antivirus may be active.")
    for key in ("AntivirusSignatureLastUpdated", "QuickScanEndTime"):
        data[key] = parse_date(data.get(key))
    return data


def get_firewall_profiles():
    output = run_powershell(
        "ConvertTo-Json -Depth 3 -Compress -InputObject "
        "@(Get-NetFirewallProfile -ErrorAction Stop | Select-Object Name,Enabled,"
        "DefaultInboundAction,DefaultOutboundAction)"
    )
    profiles = []
    for item in _as_list(_json(output)):
        actions = {0: "NotConfigured", 1: "Allow", 2: "Block", 4: "Block"}
        inbound = item.get("DefaultInboundAction")
        profiles.append({
            "name": item.get("Name", "?"),
            "enabled": _as_bool(item.get("Enabled")),
            "inbound": actions.get(inbound, str(inbound)),
        })
    return profiles


def security_score(status, firewall=None):
    """Return (score 0-100, list of human readable issues)."""
    if not status:
        return 0, ["Defender status is unavailable."]
    checks = [
        ("AntivirusEnabled", 15, "Antivirus is turned off."),
        ("RealTimeProtectionEnabled", 20, "Real-time protection is off."),
        ("BehaviorMonitorEnabled", 10, "Behaviour monitoring is off."),
        ("IoavProtectionEnabled", 5, "Download/attachment scanning (IOAV) is off."),
        ("AntispywareEnabled", 5, "Antispyware is off."),
        ("IsTamperProtected", 10, "Tamper protection is off."),
    ]
    score, issues = 0, []
    for key, weight, issue in checks:
        if _as_bool(status.get(key)):
            score += weight
        else:
            issues.append(issue)
    age = status.get("AntivirusSignatureAge")
    if isinstance(age, int) and age <= 3:
        score += 15
    else:
        issues.append(f"Virus definitions are {age if age is not None else '?'} days old - update them.")
    scan_age = status.get("QuickScanAge")
    if isinstance(scan_age, int) and scan_age <= 7:
        score += 5
    else:
        issues.append("No quick scan in the last 7 days.")
    if firewall:
        if all(p.get("enabled") for p in firewall):
            score += 15
        else:
            off = ", ".join(p["name"] for p in firewall if not p.get("enabled"))
            issues.append(f"Firewall is off for: {off}.")
    else:
        score += 0
        issues.append("Firewall status unknown.")
    return min(100, score), issues


# -------------------------------------------------------------- threats ----

def get_threats():
    """Detected threats with names, severity and history merged together."""
    catalog_raw = run_powershell(
        "ConvertTo-Json -Depth 4 -Compress -InputObject @(Get-MpThreat -ErrorAction SilentlyContinue | "
        "Select-Object ThreatID,ThreatName,SeverityID,IsActive,DidThreatExecute,Resources)"
    )
    detections_raw = run_powershell(
        "ConvertTo-Json -Depth 4 -Compress -InputObject @(Get-MpThreatDetection -ErrorAction SilentlyContinue | "
        "Select-Object ThreatID,InitialDetectionTime,ActionSuccess,Resources,ThreatStatusID)"
    )
    catalog = {str(t.get("ThreatID")): t for t in _as_list(_json(catalog_raw)) if t}
    threats = []
    seen = set()
    for det in _as_list(_json(detections_raw)):
        if not det:
            continue
        tid = str(det.get("ThreatID"))
        info = catalog.get(tid, {})
        seen.add(tid)
        threats.append(_threat_row(tid, info, det))
    for tid, info in catalog.items():
        if tid not in seen:
            threats.append(_threat_row(tid, info, {}))
    threats.sort(key=lambda t: t["detected"], reverse=True)
    return threats


def _threat_row(tid, info, det):
    resources = det.get("Resources") or info.get("Resources") or []
    if isinstance(resources, str):
        resources = [resources]
    return {
        "id": tid,
        "name": info.get("ThreatName") or f"Threat #{tid}",
        "severity": SEVERITY.get(info.get("SeverityID"), "Unknown"),
        "active": bool(_as_bool(info.get("IsActive"))),
        "executed": bool(_as_bool(info.get("DidThreatExecute"))),
        "detected": parse_date(det.get("InitialDetectionTime")),
        "action_ok": _as_bool(det.get("ActionSuccess")),
        "resources": [str(r).split("_", 1)[-1] if str(r).startswith(("file:_", "process:_")) else str(r)
                      for r in resources],
    }


def remove_active_threats():
    run_powershell("Remove-MpThreat -ErrorAction Stop", timeout=600)
    return True


def get_exclusions():
    """Read-only audit of what Defender has been told to ignore."""
    output = run_powershell(
        "Get-MpPreference -ErrorAction Stop | Select-Object ExclusionPath,ExclusionExtension,"
        "ExclusionProcess,ExclusionIpAddress | ConvertTo-Json -Depth 3 -Compress"
    )
    data = _json(output) or {}
    result = {"admin_required": False, "items": []}
    labels = {
        "ExclusionPath": "Path", "ExclusionExtension": "Extension",
        "ExclusionProcess": "Process", "ExclusionIpAddress": "IP address",
    }
    for key, label in labels.items():
        for value in _as_list(data.get(key)):
            text = str(value)
            if text.startswith("N/A"):
                result["admin_required"] = True
                continue
            result["items"].append({"type": label, "value": text})
    return result


def check_signature(path):
    """Authenticode signature of a single file."""
    output = run_powershell(
        f"Get-AuthenticodeSignature -LiteralPath {ps_quote(path)} | "
        "Select-Object @{n='Status';e={$_.Status.ToString()}},"
        "@{n='Signer';e={$_.SignerCertificate.Subject}} | ConvertTo-Json -Compress",
        timeout=60,
    )
    data = _json(output) or {}
    return {"status": data.get("Status", "Unknown"), "signer": data.get("Signer") or "-"}


# ---------------------------------------------------------------- actions ---

def update_signatures():
    run_powershell("Update-MpSignature -ErrorAction Stop", timeout=900)
    return True


class DefenderScan:
    """
    A Defender scan running in its own PowerShell process.
    Scans can take hours, so we never block on them with a timeout.
    """

    KINDS = {"quick": "QuickScan", "full": "FullScan", "custom": "CustomScan"}

    def __init__(self, kind, path=None):
        if not IS_WINDOWS:
            raise SecurityError("Defender scans need Windows.")
        if kind not in self.KINDS:
            raise ValueError(kind)
        command = f"Start-MpScan -ScanType {self.KINDS[kind]} -ErrorAction Stop"
        if kind == "custom":
            if not path or not os.path.exists(path):
                raise SecurityError("Choose an existing file or folder to scan.")
            command += f" -ScanPath {ps_quote(path)}"
        self.kind = kind
        self.path = path
        self.started = time.monotonic()
        try:
            self.process = subprocess.Popen(
                _powershell_args(command),
                stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                text=True, encoding="utf-8", errors="replace",
                creationflags=_NO_WINDOW,
            )
        except OSError as exc:
            raise SecurityError(f"PowerShell could not be started: {exc}")

    @property
    def label(self):
        return {"quick": "Quick scan", "full": "Full scan", "custom": "Custom scan"}[self.kind]

    def elapsed(self):
        return int(time.monotonic() - self.started)

    def poll(self):
        """None while running, otherwise (ok, error_message)."""
        code = self.process.poll()
        if code is None:
            return None
        _, err = self.process.communicate()
        return (code == 0, "" if code == 0 else _clean_error(err))


def start_offline_scan():
    """Microsoft Defender Offline scan - the PC restarts to scan before Windows loads."""
    run_powershell("Start-MpWDOScan -ErrorAction Stop", timeout=120)
    return True


def open_windows_security(page=""):
    if not IS_WINDOWS:
        return False
    try:
        os.startfile("windowsdefender:" + (("//" + page) if page else ""))
        return True
    except OSError:
        try:
            subprocess.Popen(["explorer.exe", "windowsdefender:"], creationflags=_NO_WINDOW)
            return True
        except OSError:
            return False


def get_security_report():
    report = {}
    for key, func in (("defender", get_defender_status), ("firewall", get_firewall_profiles),
                      ("threats", get_threats), ("exclusions", get_exclusions)):
        try:
            report[key] = func()
        except SecurityError as exc:
            report[key] = {"error": str(exc)}
    defender = report.get("defender") if isinstance(report.get("defender"), dict) and "error" not in report["defender"] else None
    firewall = report.get("firewall") if isinstance(report.get("firewall"), list) else None
    report["score"], report["issues"] = security_score(defender, firewall)
    return report
