
import json
import subprocess


class DefenderBridge:

    def execute(self, command):
        result = subprocess.run(
            [
                "powershell.exe",
                "-NoProfile",
                "-NonInteractive",
                "-Command",
                command
            ],
            capture_output=True,
            text=True,
            timeout=120
        )

        if result.returncode != 0:
            raise RuntimeError(
                result.stderr.strip() or "Defender operation failed"
            )

        return result.stdout.strip()

    def get_status(self):
        output = self.execute(
            "Get-MpComputerStatus | "
            "Select-Object AntivirusEnabled,"
            "RealTimeProtectionEnabled,"
            "AntivirusSignatureVersion,"
            "AntivirusSignatureLastUpdated,"
            "QuickScanAge,"
            "FullScanAge | ConvertTo-Json"
        )
        return json.loads(output)

    def get_threats(self):
        output = self.execute(
            "Get-MpThreatDetection | "
            "Select-Object ThreatID,InitialDetectionTime,"
            "ActionSuccess,Resources | ConvertTo-Json"
        )

        if not output:
            return []

        data = json.loads(output)

        return data if isinstance(data, list) else [data]

    def quick_scan(self):
        return self.execute(
            "Start-MpScan -ScanType QuickScan"
        )

    def full_scan(self):
        return self.execute(
            "Start-MpScan -ScanType FullScan"
        )

    def update(self):
        return self.execute(
            "Update-MpSignature"
        )
