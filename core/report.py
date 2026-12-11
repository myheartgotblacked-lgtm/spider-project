"""Export a security report as HTML or JSON.  Author: Arian"""

from datetime import datetime
import html
import json

from core.version import APP_NAME, APP_VERSION, AUTHOR


def _esc(value):
    return html.escape(str(value))


def export_report(path, report):
    report = dict(report)
    report["generated"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    report["generator"] = f"{APP_NAME} v{APP_VERSION} by {AUTHOR}"
    if str(path).lower().endswith(".json"):
        with open(path, "w", encoding="utf-8") as stream:
            json.dump(report, stream, indent=2, ensure_ascii=False, default=str)
        return path

    parts = [
        "<!doctype html><html><head><meta charset='utf-8'><title>SPIDER Security Report</title><style>",
        "body{background:#07090e;color:#e9e6ee;font-family:Segoe UI,Arial,sans-serif;margin:32px}",
        "h1{color:#ff3e58;letter-spacing:3px}h2{color:#ff6b80;border-bottom:1px solid #3a1a24;padding-bottom:6px}",
        "table{border-collapse:collapse;width:100%;margin:10px 0 24px}td,th{border:1px solid #2c2430;padding:7px;text-align:left;font-size:13px}",
        "th{background:#1b1119;color:#ff8a9a}.score{font-size:48px;font-weight:900;color:#ff3e58}.muted{color:#8f93a3}",
        "</style></head><body>",
        f"<h1>&#128375; SPIDER SECURITY REPORT</h1><p class='muted'>{_esc(report['generator'])} &bull; {_esc(report['generated'])}</p>",
    ]
    if "score" in report:
        parts.append(f"<div class='score'>{_esc(report['score'])}/100</div>")
        parts.append("<ul>" + "".join(f"<li>{_esc(i)}</li>" for i in report.get("issues", [])) + "</ul>")

    def table(title, rows, columns):
        if not rows:
            parts.append(f"<h2>{_esc(title)}</h2><p class='muted'>Nothing to show.</p>")
            return
        parts.append(f"<h2>{_esc(title)}</h2><table><tr>" + "".join(f"<th>{_esc(c)}</th>" for c in columns) + "</tr>")
        for row in rows:
            parts.append("<tr>" + "".join(f"<td>{_esc(row.get(c, ''))}</td>" for c in columns) + "</tr>")
        parts.append("</table>")

    defender = report.get("defender")
    if isinstance(defender, dict):
        table("Microsoft Defender", [{"Setting": k, "Value": v} for k, v in defender.items()], ["Setting", "Value"])
    if isinstance(report.get("firewall"), list):
        table("Firewall", report["firewall"], ["name", "enabled", "inbound"])
    if isinstance(report.get("threats"), list):
        table("Threats", report["threats"], ["name", "severity", "active", "detected", "resources"])
    if isinstance(report.get("exclusions"), dict):
        table("Defender exclusions", report["exclusions"].get("items", []), ["type", "value"])
    if report.get("scan"):
        table("Smart Scan findings", [r for r in report["scan"] if r.get("score")], ["level", "score", "file", "reasons"])
    if report.get("audit"):
        table("Startup programs", report["audit"].get("startup", []), ["name", "source", "command", "flags"])
        table("Suspicious processes", report["audit"].get("processes", []), ["pid", "name", "exe", "flags"])
        table("Listening ports", report["audit"].get("ports", {}).get("items", []), ["port", "address", "process", "pid"])
    parts.append(f"<p class='muted'>Created with {_esc(APP_NAME)} &mdash; developed by {_esc(AUTHOR)}.</p></body></html>")
    with open(path, "w", encoding="utf-8") as stream:
        stream.write("".join(parts))
    return path
