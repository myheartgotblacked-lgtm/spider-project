"""
SPIDER PROJECT command line mode.

    python main.py --version          print the version
    python main.py --about            author and project info
    python main.py --status           Defender + firewall status and security score
    python main.py --scan <path>      Smart Scan a file or folder
    python main.py --scan <path> --json
    python main.py --defender-scan quick|full
    python main.py --minimized        start the GUI hidden in the tray

Author: Arian (ArianIsHere)
"""

import argparse
import json
import os
import sys

from core.version import (
    APP_NAME, APP_VERSION, APP_CODENAME, RELEASE_DATE, AUTHOR, AUTHOR_HANDLE,
    REPOSITORY, version_string,
)

RED, GREEN, YELLOW, GREY, BOLD, RESET = "\033[91m", "\033[92m", "\033[93m", "\033[90m", "\033[1m", "\033[0m"
LEVEL_COLOR = {"Critical": RED, "High": RED, "Suspicious": YELLOW, "Low": YELLOW, "Clean": GREEN}

CLI_FLAGS = {"--version", "-v", "--short-version", "--about", "--status", "--scan",
             "--defender-scan", "--help", "-h", "--json"}


def wants_cli(argv):
    return any(arg.split("=")[0] in CLI_FLAGS for arg in argv[1:])


def _prepare_console():
    if os.name == "nt":
        os.system("")  # enables ANSI colours in CMD on Windows 10+
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def banner():
    print(f"{RED}{BOLD}  /\\  .-\"\"\"-.  /\\{RESET}")
    print(f"{RED}{BOLD}  \\ \\/  o o  \\/ /   {APP_NAME} v{APP_VERSION}{RESET}")
    print(f"{RED}{BOLD}   \\|  \\___/  |/    {GREY}\"{APP_CODENAME}\" by {AUTHOR}{RESET}")
    print()


def cmd_status(as_json):
    from core.security import get_security_report
    report = get_security_report()
    if as_json:
        print(json.dumps(report, indent=2, ensure_ascii=False, default=str))
        return 0
    banner()
    score = report["score"]
    color = GREEN if score >= 80 else YELLOW if score >= 50 else RED
    print(f"{BOLD}Security score:{RESET} {color}{score}/100{RESET}\n")
    defender = report.get("defender", {})
    if "error" in defender:
        print(f"{RED}Defender: {defender['error']}{RESET}")
    else:
        for key in ("AntivirusEnabled", "RealTimeProtectionEnabled", "BehaviorMonitorEnabled",
                    "IsTamperProtected", "AntivirusSignatureVersion", "AntivirusSignatureLastUpdated"):
            value = defender.get(key)
            mark = GREEN if value is True else RED if value is False else GREY
            print(f"  {key:<32} {mark}{value}{RESET}")
    if isinstance(report.get("firewall"), list):
        print()
        for profile in report["firewall"]:
            mark = f"{GREEN}ON{RESET}" if profile["enabled"] else f"{RED}OFF{RESET}"
            print(f"  Firewall {profile['name']:<23} {mark}")
    if report["issues"]:
        print(f"\n{YELLOW}Issues:{RESET}")
        for issue in report["issues"]:
            print(f"  - {issue}")
    return 0


def cmd_scan(path, as_json):
    from core.scanner import scan_path
    if not os.path.exists(path):
        print(f"{RED}Path not found: {path}{RESET}")
        return 2

    def progress(done, total, current):
        if not as_json:
            print(f"\r{GREY}Scanning {done}/{total}...{RESET}", end="", flush=True)

    results = scan_path(path, progress=progress)
    if as_json:
        print(json.dumps(results, indent=2, ensure_ascii=False))
    else:
        print("\r" + " " * 40 + "\r", end="")
        banner()
        flagged = [r for r in results if r["score"] > 0]
        print(f"{BOLD}Files analysed:{RESET} {len(results)}   {BOLD}Flagged:{RESET} {len(flagged)}\n")
        for result in flagged:
            color = LEVEL_COLOR.get(result["level"], GREY)
            print(f"{color}[{result['level'].upper():<10} {result['score']:>3}]{RESET} {result['file']}")
            for reason in result["reasons"]:
                print(f"{GREY}      - {reason}{RESET}")
        if not flagged:
            print(f"{GREEN}No suspicious files found.{RESET}")
    worst = max((r["score"] for r in results), default=0)
    return 1 if worst >= 50 else 0


def cmd_defender_scan(kind):
    from core.security import DefenderScan, SecurityError
    import time
    try:
        job = DefenderScan(kind)
    except SecurityError as exc:
        print(f"{RED}{exc}{RESET}")
        return 2
    print(f"{job.label} started - this window will wait until Defender finishes.")
    while (result := job.poll()) is None:
        print(f"\r{GREY}Running... {job.elapsed()}s{RESET}", end="", flush=True)
        time.sleep(1)
    ok, error = result
    print()
    print(f"{GREEN}{job.label} finished.{RESET}" if ok else f"{RED}{job.label} failed: {error}{RESET}")
    return 0 if ok else 1


def main(argv=None):
    _prepare_console()
    parser = argparse.ArgumentParser(
        prog="spider", description=f"{APP_NAME} v{APP_VERSION} - created by {AUTHOR}")
    parser.add_argument("-v", "--version", action="store_true", help="show the full version")
    parser.add_argument("--short-version", action="store_true", help="print only the version number")
    parser.add_argument("--about", action="store_true", help="author and project information")
    parser.add_argument("--status", action="store_true", help="show Defender/firewall status and score")
    parser.add_argument("--scan", metavar="PATH", help="Smart Scan a file or folder")
    parser.add_argument("--defender-scan", choices=["quick", "full"], help="run a Microsoft Defender scan")
    parser.add_argument("--json", action="store_true", help="JSON output for --status / --scan")
    parser.add_argument("--minimized", action="store_true", help="start the GUI in the tray")
    args = parser.parse_args(argv)

    if args.short_version:
        print(APP_VERSION)
        return 0
    if args.version:
        print(version_string())
        return 0
    if args.about:
        banner()
        print(f"  Version   : {APP_VERSION} ({RELEASE_DATE})")
        print(f"  Developer : {AUTHOR} ({AUTHOR_HANDLE})")
        print(f"  Repository: {REPOSITORY}")
        return 0
    if args.status:
        return cmd_status(args.json)
    if args.scan:
        return cmd_scan(args.scan, args.json)
    if args.defender_scan:
        return cmd_defender_scan(args.defender_scan)
    parser.print_help()
    return 0
