"""
SPIDER Smart Scan - a lightweight heuristic file analyser.

It does not replace Microsoft Defender. It looks for the classic tricks
used to fool people: fake double extensions, right-to-left name tricks,
programs disguised as documents, packed executables, dangerous script
commands and files whose hash is in your own blocklist.

Author: Arian (ArianIsHere)
"""

import hashlib
import math
import os
import re
import tempfile
from collections import Counter

from core.paths import BLOCKLIST_PATH, QUARANTINE_DIR, ensure_dirs

EXECUTABLE_EXT = {
    ".exe", ".dll", ".scr", ".com", ".pif", ".cpl", ".sys", ".msi", ".msp",
}
SCRIPT_EXT = {
    ".bat", ".cmd", ".vbs", ".vbe", ".js", ".jse", ".wsf", ".wsh", ".ps1",
    ".psm1", ".hta", ".reg", ".lnk", ".jar", ".py", ".sh",
}
MACRO_EXT = {".docm", ".xlsm", ".pptm", ".dotm", ".xlam"}
DISK_IMAGE_EXT = {".iso", ".img", ".vhd", ".vhdx"}
DOCUMENT_EXT = {
    ".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".txt", ".rtf",
    ".jpg", ".jpeg", ".png", ".gif", ".bmp", ".mp3", ".mp4", ".avi", ".mkv",
    ".zip", ".rar", ".7z",
}
SYSTEM_NAMES = {"svchost.exe", "lsass.exe", "csrss.exe", "winlogon.exe", "explorer.exe",
                "services.exe", "smss.exe", "wininit.exe", "spoolsv.exe", "dwm.exe"}

SCRIPT_RULES = [
    (rb"frombase64string", "Decodes hidden Base64 data", 15),
    (rb"invoke-expression|\biex\s*\(", "Executes dynamically built code", 15),
    (rb"downloadstring|downloadfile|invoke-webrequest|net\.webclient|start-bitstransfer",
     "Downloads content from the internet", 15),
    (rb"\s-(e|en|enc|encodedcommand)\s+[a-z0-9+/=]{20,}", "Runs an encoded PowerShell command", 25),
    (rb"-w(indowstyle)?\s+hidden", "Runs PowerShell in a hidden window", 15),
    (rb"vssadmin(\.exe)?\s+delete\s+shadows|wmic\s+shadowcopy\s+delete",
     "Deletes shadow copies (ransomware behaviour)", 40),
    (rb"bcdedit[^\n]*recoveryenabled\s+no", "Disables Windows recovery", 35),
    (rb"set-mppreference[^\n]*-disable", "Tries to switch off Microsoft Defender", 40),
    (rb"add-mppreference[^\n]*-exclusion", "Adds Defender exclusions", 35),
    (rb"netsh\s+(adv)?firewall[^\n]*(off|disable)", "Tries to switch off the firewall", 30),
    (rb"schtasks(\.exe)?\s+/create", "Creates a scheduled task", 10),
    (rb"currentversion\\+run", "Adds itself to Windows startup", 12),
    (rb"certutil[^\n]*-(urlcache|decode)", "Abuses certutil to download/decode", 25),
    (rb"mshta(\.exe)?\s+(http|vbscript|javascript)", "Runs remote HTA code", 25),
    (rb"wscript\.shell|shell\.application", "Uses the Windows script shell", 6),
    (rb"cipher(\.exe)?\s+/w", "Wipes free disk space", 15),
    (rb"reg(\.exe)?\s+add[^\n]*disabletaskmgr", "Disables Task Manager", 30),
]
_COMPILED_RULES = [(re.compile(p, re.IGNORECASE), why, w) for p, why, w in SCRIPT_RULES]

RISK_LEVELS = [(80, "Critical"), (50, "High"), (25, "Suspicious"), (1, "Low"), (0, "Clean")]


def risk_level(score):
    for minimum, name in RISK_LEVELS:
        if score >= minimum:
            return name
    return "Clean"


# ------------------------------------------------------------ blocklist ----

_HASH_RE = re.compile(r"\b[a-fA-F0-9]{64}\b")


def load_blocklist():
    try:
        text = BLOCKLIST_PATH.read_text(encoding="utf-8")
    except OSError:
        return set()
    return {match.lower() for match in _HASH_RE.findall(text)}


def save_blocklist(text):
    ensure_dirs()
    hashes = sorted({m.lower() for m in _HASH_RE.findall(text or "")})
    header = "# SPIDER PROJECT hash blocklist - one SHA-256 per line. Lines starting with # are ignored.\n"
    BLOCKLIST_PATH.write_text(header + "\n".join(hashes) + ("\n" if hashes else ""), encoding="utf-8")
    return len(hashes)


# --------------------------------------------------------------- helpers ----

def calculate_hash(path):
    sha256 = hashlib.sha256()
    try:
        with open(path, "rb") as stream:
            for chunk in iter(lambda: stream.read(1024 * 1024), b""):
                sha256.update(chunk)
        return sha256.hexdigest()
    except OSError:
        return None


def shannon_entropy(data):
    if not data:
        return 0.0
    total = len(data)
    return -sum((n / total) * math.log2(n / total) for n in Counter(data).values())


def _temp_roots():
    roots = {os.path.normcase(tempfile.gettempdir())}
    for var in ("TEMP", "TMP", "APPDATA", "LOCALAPPDATA"):
        value = os.environ.get(var)
        if value:
            roots.add(os.path.normcase(value))
    return roots


_TEMP_ROOTS = _temp_roots()


def _in_risky_location(path):
    normalized = os.path.normcase(os.path.abspath(path))
    return any(normalized.startswith(root) for root in _TEMP_ROOTS)


# -------------------------------------------------------------- analysis ----

def analyze_file(path, blocklist=None, max_analyze_mb=100):
    """Analyse one file and return a result dict."""
    name = os.path.basename(path)
    lower = name.lower()
    ext = os.path.splitext(lower)[1]
    reasons, score = [], 0

    try:
        size = os.path.getsize(path)
    except OSError:
        size = 0

    file_hash = calculate_hash(path)
    if file_hash is None:
        return {"file": path, "name": name, "size": size, "sha256": None,
                "score": 0, "level": "Unreadable", "reasons": ["File could not be read (locked or no permission)."]}

    if blocklist and file_hash in blocklist:
        score += 100
        reasons.append("SHA-256 matches your blocklist.")

    if "\u202e" in name or "\u202d" in name:
        score += 45
        reasons.append("File name contains a hidden right-to-left character (name spoofing).")

    parts = lower.split(".")
    if len(parts) >= 3:
        fake = "." + parts[-2]
        if fake in DOCUMENT_EXT and (ext in EXECUTABLE_EXT or ext in SCRIPT_EXT):
            score += 40
            reasons.append(f"Double extension '{fake}{ext}' - looks like a document but is a program.")
    if re.search(r"\s{5,}\.\w+$", name):
        score += 20
        reasons.append("Many spaces before the extension (hides the real extension).")

    header = b""
    content = b""
    if size and size <= max_analyze_mb * 1024 * 1024:
        try:
            with open(path, "rb") as stream:
                content = stream.read(2 * 1024 * 1024)
                header = content[:4]
        except OSError:
            pass

    is_pe = header[:2] == b"MZ"
    if is_pe and ext not in EXECUTABLE_EXT and ext not in {".bin", ".dat", ".tmp", ".node", ".pyd", ".ocx", ".drv", ".efi", ".mui", ".ax", ".tlb"}:
        score += 45 if ext in DOCUMENT_EXT else 20
        reasons.append(f"This is a Windows program hidden behind the '{ext or 'no'}' extension.")

    if is_pe and len(content) > 4096:
        entropy = shannon_entropy(content[:1024 * 1024])
        if entropy > 7.4:
            score += 15
            reasons.append(f"Very high entropy ({entropy:.2f}) - the program is packed or encrypted.")
        if b"UPX0" in content[:4096] or b"UPX!" in content[:4096]:
            score += 10
            reasons.append("Packed with UPX.")

    if is_pe and lower in SYSTEM_NAMES and "system32" not in os.path.normcase(path) and "syswow64" not in os.path.normcase(path):
        score += 35
        reasons.append(f"Uses a Windows system name ({name}) outside System32.")

    if ext in SCRIPT_EXT or ext in MACRO_EXT or (content and not is_pe and size < 2 * 1024 * 1024 and ext in {".txt", ".log", ""}):
        hits = 0
        for pattern, why, weight in _COMPILED_RULES:
            if pattern.search(content):
                score += weight
                reasons.append(why)
                hits += 1
        if hits >= 3:
            score += 10
            reasons.append("Several dangerous behaviours combined.")

    if ext in MACRO_EXT:
        score += 10
        reasons.append("Office document with macros enabled.")
    if ext in DISK_IMAGE_EXT and _in_risky_location(path):
        score += 8
        reasons.append("Disk image in a download/temp folder (common malware delivery).")
    if (is_pe or ext in SCRIPT_EXT) and _in_risky_location(path):
        score += 10
        reasons.append("Program/script stored in a Temp or AppData folder.")

    score = min(100, score)
    return {
        "file": path, "name": name, "size": size, "sha256": file_hash,
        "score": score, "level": risk_level(score), "reasons": reasons,
    }


def collect_files(target, skip_hidden=True):
    if os.path.isfile(target):
        return [target]
    quarantine = os.path.normcase(str(QUARANTINE_DIR))
    files = []
    for root, dirs, names in os.walk(target):
        if os.path.normcase(root).startswith(quarantine):
            dirs[:] = []
            continue
        if skip_hidden:
            dirs[:] = [d for d in dirs if not d.startswith(".") and d not in ("node_modules", "__pycache__")]
        for name in names:
            files.append(os.path.join(root, name))
    return files


def scan_path(target, progress=None, cancel=None, max_analyze_mb=100, skip_hidden=True):
    """
    Analyse a file or folder.
    progress(done, total, current_path) is called while scanning.
    cancel is an object with is_set() (threading.Event) to stop early.
    """
    blocklist = load_blocklist()
    files = collect_files(target, skip_hidden)
    total = len(files)
    results = []
    for index, path in enumerate(files, 1):
        if cancel is not None and cancel.is_set():
            break
        results.append(analyze_file(path, blocklist, max_analyze_mb))
        if progress and (index == total or index % 5 == 0):
            progress(index, total, path)
    results.sort(key=lambda r: r["score"], reverse=True)
    return results


def scan_folder(folder):
    """Backward-compatible SHA-256 inventory used by older versions."""
    return [{"file": r["file"], "sha256": r["sha256"]} for r in scan_path(folder) if r["sha256"]]
