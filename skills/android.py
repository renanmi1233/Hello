import subprocess
import shutil


class AndroidDiagnostics:

    def __init__(self):
        self.adb = shutil.which("adb")

    def run_adb(self, args, timeout=15):
        if not self.adb:
            return {"error": "ADB is not installed"}

        try:
            result = subprocess.run(
                [self.adb] + args,
                capture_output=True,
                text=True,
                timeout=timeout
            )

            return {
                "success": result.returncode == 0,
                "output": result.stdout.strip(),
                "error": result.stderr.strip()
            }

        except subprocess.TimeoutExpired:
            return {"error": "ADB timeout"}

        except OSError as error:
            return {"error": str(error)}

    def devices(self):
        return self.run_adb(["devices", "-l"])

    def battery(self, serial):
        return self.run_adb([
            "-s", serial,
            "shell", "dumpsys", "battery"
        ])

    def properties(self, serial):
        return self.run_adb([
            "-s", serial,
            "shell", "getprop"
        ])

    def storage(self, serial):
        return self.run_adb([
            "-s", serial,
            "shell", "df", "-h", "/data"
        ])
