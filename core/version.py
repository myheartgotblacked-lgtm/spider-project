"""
SPIDER PROJECT - version, author and release notes.

This is the single place where the version lives. The window title,
the tray icon, the CMD launcher and `python main.py --version` all
read it from here, so they can never disagree again.

Author: Arian (ArianIsHere)
"""

APP_NAME = "SPIDER PROJECT"
APP_VERSION = "4.0.0"
APP_CODENAME = "Venom Shield"
RELEASE_DATE = "2026-12-11"

AUTHOR = "Arian"
AUTHOR_HANDLE = "ArianIsHere"
GITHUB_PROFILE = "https://github.com/myheartgotblacked-lgtm"
REPOSITORY = GITHUB_PROFILE + "/spider-project"
RELEASES_URL = REPOSITORY + "/releases"
COPYRIGHT = f"\u00a9 2026 {AUTHOR}. All rights reserved."


def version_string(short=False):
    if short:
        return APP_VERSION
    return f"{APP_NAME} v{APP_VERSION} \"{APP_CODENAME}\" ({RELEASE_DATE}) - by {AUTHOR}"


RELEASE_NOTES = [
    {
        "version": APP_VERSION,
        "date": RELEASE_DATE,
        "title": APP_CODENAME,
        "changes": [
            "NEW: Smart Scan engine - heuristic analysis of files (fake double extensions, hidden RTLO names, "
            "executables disguised as documents, packed binaries, dangerous script commands).",
            "NEW: Local hash blocklist - add SHA-256 hashes you never want on your PC.",
            "NEW: SPIDER Quarantine - isolate, restore or permanently delete suspicious files.",
            "NEW: Downloads Guard - new downloads are analysed automatically with tray alerts.",
            "NEW: Defender custom scan for any file or folder, plus offline (boot-time) scan.",
            "NEW: Threat center - active threats with names and severity, detection history, remove active threats.",
            "NEW: Defender exclusions audit - shows paths/extensions that Defender is told to ignore.",
            "NEW: System Audit - startup programs, suspicious processes and listening network ports.",
            "NEW: Security Score gauge and live protection status chips.",
            "NEW: Export full security report as HTML or JSON.",
            "NEW: Command line mode - --version, --status, --scan, --about (works from CMD).",
            "UI: redesigned dashboard, animated score gauge, live sparkline charts, toast notifications, "
            "real page fade transitions, new splash screen with loading steps.",
            "FIX: version mismatch - CMD launcher and logs said 2.0 while the app said 3.1.0.",
            "FIX: full/quick scans timed out after 3 minutes and were wrongly reported as failed.",
            "FIX: CPU usage always showed 0% on the first refresh.",
            "FIX: Persian / non-English paths were garbled in PowerShell output.",
            "FIX: PowerShell errors were hidden; real error messages are now shown.",
            "FIX: Defender dates were shown as raw /Date(...)/ values.",
            "FIX: a second launch created a second tray icon; SPIDER is now single-instance.",
            "FIX: closing while a task ran could crash with 'QThread destroyed while running'.",
            "FIX: app became unreachable when the system tray was unavailable.",
            "FIX: launcher reinstalled dependencies on every start (and failed offline).",
            "FIX: console windows flashed when Defender commands ran.",
            "FIX: log file grew forever; it now rotates at 1 MB.",
            "CLEANUP: removed unused defender_bridge.py and compiled __pycache__ files from the repository.",
        ],
    },
    {
        "version": "3.1.0",
        "date": "2026-12-10",
        "title": "Stability & Update Center",
        "changes": [
            "Added an in-app Updates page with version information and a readable changelog.",
            "Fixed disk monitoring so it uses the system drive instead of assuming C:\\ exists.",
            "Improved fallback handling when system telemetry is temporarily unavailable.",
        ],
    },
    {
        "version": "3.0.0",
        "date": "2026-12-10",
        "title": "Visual Edition",
        "changes": [
            "Introduced the dark red cyber dashboard, animated background, and startup screen.",
            "Added the system tray menu.",
        ],
    },
]
