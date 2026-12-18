import os
import sys
import platform
from pathlib import Path


class ToolEngine:

    def __init__(self):
        self.root = Path(__file__).resolve().parent.parent

    def system_info(self):
        return {
            "platform": platform.platform(),
            "system": platform.system(),
            "architecture": platform.machine(),
            "python": sys.version.split()[0],
            "executable": sys.executable,
            "working_directory": str(Path.cwd())
        }

    def python_diagnostics(self):
        return {
            "python_version": sys.version,
            "python_path": sys.executable,
            "prefix": sys.prefix,
            "modules_path": sys.path
        }

    def environment_info(self):
        return {
            "termux": "TERMUX_VERSION" in os.environ,
            "android": "ANDROID_ROOT" in os.environ,
            "home": str(Path.home()),
            "shell": os.environ.get("SHELL", "unknown")
        }

    def project_tree(self):
        result = []

        for path in sorted(self.root.rglob("*")):
            if any(part.startswith(".") for part in path.parts):
                continue

            if "__pycache__" in path.parts:
                continue

            relative = path.relative_to(self.root)

            if path.is_dir():
                result.append(f"[DIR]  {relative}")
            else:
                result.append(f"[FILE] {relative}")

            if len(result) >= 200:
                result.append("[LIMIT] Output truncated")
                break

        return result

    def inspect_python(self, filename):
        relative = Path(filename)

        if relative.is_absolute() or ".." in relative.parts:
            return {"error": "Invalid project path"}

        if relative.suffix != ".py":
            return {"error": "Python files only"}

        target = (self.root / relative).resolve()

        if not target.is_relative_to(self.root):
            return {"error": "Access denied"}

        if not target.is_file():
            return {"error": "File not found"}

        try:
            if target.stat().st_size > 100_000:
                return {"error": "File exceeds 100 KB limit"}

            source = target.read_text(encoding="utf-8")

            return {
                "filename": str(relative),
                "lines": len(source.splitlines()),
                "characters": len(source),
                "source": source
            }

        except (OSError, UnicodeError) as error:
            return {"error": str(error)}

    def available_tools(self):
        return [
            "system_info",
            "python_diagnostics",
            "environment_info",
            "project_tree",
            "inspect_python"
        ]

    def execute(self, name, argument=None):

        tools = {
            "system_info": self.system_info,
            "python_diagnostics": self.python_diagnostics,
            "environment_info": self.environment_info,
            "project_tree": self.project_tree
        }

        if name == "inspect_python":
            if not argument:
                return {"error": "Filename required"}

            return self.inspect_python(argument)

        function = tools.get(name)

        if function is None:
            return {"error": "Unknown or unavailable tool"}

        return function()
