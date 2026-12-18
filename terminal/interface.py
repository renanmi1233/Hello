import os
import shlex
import shutil
import subprocess
import sys
import time
from pathlib import Path

from rich.console import Console
from rich.panel import Panel
from rich.layout import Layout
from rich.table import Table
from rich.text import Text
from rich.prompt import Prompt, Confirm
from rich import box

from core.conversation import ConversationEngine


class TerminalUI:

    def __init__(self):
        self.console = Console()
        self.engine = None

        self.root = Path(__file__).resolve().parent.parent

        self.history = []
        self.terminal_history = [
            "RENAN AI V3 terminal initialized.",
            f"Workspace: {self.root}",
            "System ready."
        ]

        self.status = "READY"
        self.detected_skill = "GENERAL"
        self.running = False

    # --------------------------------------------------
    # HISTORY
    # --------------------------------------------------

    def add_chat(self, role, message):
        self.history.append((role, str(message)))
        self.history = self.history[-30:]

    def add_terminal(self, message):
        self.terminal_history.append(str(message))
        self.terminal_history = self.terminal_history[-100:]

    # --------------------------------------------------
    # HEADER
    # --------------------------------------------------

    def header(self):

        table = Table.grid(expand=True)

        table.add_column()
        table.add_column(justify="right")

        table.add_row(
            "[bold green]RENAN AI V3[/bold green] "
            "[dim]INTELLIGENT CODING AGENT[/dim]",

            f"[green]● {self.status}[/green]"
        )

        return Panel(
            table,
            border_style="green",
            box=box.DOUBLE
        )

    # --------------------------------------------------
    # WORKSPACE
    # --------------------------------------------------

    def sidebar(self):

        content = Text()

        content.append("WORKSPACE\n", style="bold cyan")

        content.append("📁 RENAN-AI-V3\n")
        content.append(" ├── 📁 core\n")
        content.append(" ├── 📁 skills\n")
        content.append(" ├── 📁 terminal\n")
        content.append(" ├── 📁 data\n")
        content.append(" ├── 📄 main.py\n")
        content.append(" ├── 📄 config.py\n")
        content.append(" └── 📄 requirements.txt\n\n")

        content.append("ENGINES\n", style="bold cyan")

        engines = [
            "AI Engine",
            "Memory",
            "Reasoning",
            "Skill Router",
            "Tool Engine"
        ]

        for engine in engines:
            content.append(" ● ", style="green")
            content.append(engine + "\n")

        content.append("\nDETECTED SKILL\n", style="bold cyan")
        content.append(self.detected_skill + "\n", style="yellow")

        content.append("\nSHORTCUTS\n", style="bold cyan")
        content.append("/help\n")
        content.append("/tools\n")
        content.append("/memories\n")
        content.append("/clear\n")
        content.append("/exit\n")

        return Panel(
            content,
            title="EXPLORER",
            border_style="blue"
        )

    # --------------------------------------------------
    # CHAT
    # --------------------------------------------------

    def chat_panel(self):

        content = Text()

        if not self.history:

            content.append(
                "RENAN AI V3 READY\n\n",
                style="bold green"
            )

            content.append(
                "Describe a task or ask a question.\n",
                style="dim"
            )

        for role, message in self.history[-12:]:

            if role == "USER":
                content.append("\nYOU\n", style="bold cyan")

            else:
                content.append("\nRENAN AI\n", style="bold green")

            content.append(message + "\n")

        return Panel(
            content,
            title="AI CHAT",
            border_style="cyan"
        )

    # --------------------------------------------------
    # INTEGRATED TERMINAL
    # --------------------------------------------------

    def terminal_panel(self):

        content = Text()

        for line in self.terminal_history[-18:]:

            if line.startswith("ERROR"):
                style = "bold red"

            elif line.startswith("SUCCESS"):
                style = "bold green"

            elif line.startswith("$"):
                style = "bold yellow"

            else:
                style = "white"

            content.append(line + "\n", style=style)

        return Panel(
            content,
            title="INTEGRATED TERMINAL",
            border_style="yellow"
        )

    # --------------------------------------------------
    # RENDER
    # --------------------------------------------------

    def render(self):

        self.console.clear()

        layout = Layout()

        layout.split_column(
            Layout(self.header(), size=3),
            Layout(name="main"),
            Layout(name="terminal", size=12)
        )

        layout["main"].split_row(
            Layout(self.sidebar(), size=29),
            Layout(self.chat_panel(), ratio=1)
        )

        layout["terminal"].update(self.terminal_panel())

        self.console.print(layout)

    # --------------------------------------------------
    # SKILL DETECTOR
    # --------------------------------------------------

    def detect_task(self, message):

        text = message.lower()

        if any(word in text for word in [
            "update termux",
            "upgrade termux",
            "pkg update",
            "pkg upgrade"
        ]):
            return "TERMUX", "PACKAGE MAINTENANCE"

        if any(word in text for word in [
            "python", "script", "traceback"
        ]):
            return "PYTHON", "PYTHON TASK"

        if any(word in text for word in [
            "linux", "ubuntu", "kali", "bash"
        ]):
            return "LINUX", "LINUX TASK"

        if any(word in text for word in [
            "network", "dns", "ping"
        ]):
            return "NETWORK", "NETWORK DIAGNOSTICS"

        if any(word in text for word in [
            "security", "vulnerability", "owasp"
        ]):
            return "CYBERSECURITY", "SECURITY TASK"

        return "GENERAL", "AI CONVERSATION"

    # --------------------------------------------------
    # COMMAND VALIDATION
    # --------------------------------------------------

    def validate_command(self, command):

        try:
            args = shlex.split(command)

            if not args:
                return None, "Empty command"

            executable = args[0]

            if executable == "pwd":
                return args, None

            if executable == "ls":

                if len(args) > 2:
                    return None, "Too many arguments"

                target = args[1] if len(args) == 2 else "."

                path = Path(target)

                if path.is_absolute() or ".." in path.parts:
                    return None, "Invalid path"

                resolved = (self.root / path).resolve()

                if not resolved.is_relative_to(self.root):
                    return None, "Outside workspace"

                return ["ls", "-la", str(resolved)], None

            if executable == "python":

                if args == ["python", "--version"]:
                    return args, None

                if (
                    len(args) == 4
                    and args[1:3] == ["-m", "py_compile"]
                ):

                    path = Path(args[3])

                    if (
                        path.is_absolute()
                        or ".." in path.parts
                        or path.suffix != ".py"
                    ):
                        return None, "Invalid Python path"

                    target = (self.root / path).resolve()

                    if not target.is_relative_to(self.root):
                        return None, "Outside workspace"

                    if not target.is_file():
                        return None, "Python file not found"

                    return [
                        sys.executable,
                        "-m",
                        "py_compile",
                        str(target)
                    ], None

                return None, "Python command not approved"

            if executable == "git":

                if args[1:] == ["status"]:
                    return args, None

                return None, "Only git status is approved"

            return None, "Command not in approved command list"

        except ValueError as error:
            return None, str(error)

    # --------------------------------------------------
    # LIVE EXECUTION
    # --------------------------------------------------

    def execute_terminal(self, command):

        args, error = self.validate_command(command)

        if error:
            self.add_terminal("ERROR: " + error)
            return

        self.add_terminal("$ " + command)

        self.status = "EXECUTING"
        self.render()

        try:

            process = subprocess.Popen(
                args,
                cwd=self.root,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            for line in process.stdout:

                self.add_terminal(line.rstrip())

                self.render()

            code = process.wait()

            if code == 0:

                self.add_terminal("SUCCESS: Execution completed.")

            else:

                self.add_terminal(
                    f"ERROR: Process exited with code {code}"
                )

        except subprocess.TimeoutExpired:

            self.add_terminal("ERROR: Execution timed out.")

        except Exception as error:

            self.add_terminal("ERROR: " + str(error))

        finally:

            self.status = "READY"
            self.render()

    # --------------------------------------------------
    # TERMUX UPDATE
    # --------------------------------------------------

    def update_termux(self):

        if "TERMUX_VERSION" not in os.environ:
            self.add_terminal(
                "ERROR: This environment is not detected as Termux."
            )
            return

        self.add_terminal(
            "Detected: Termux package maintenance."
        )

        self.add_terminal(
            "$ pkg update && pkg upgrade"
        )

        self.render()

        approved = Confirm.ask(
            "[yellow]Allow Termux package update and upgrade?[/yellow]",
            default=False
        )

        if not approved:

            self.add_terminal("Update cancelled.")
            return

        self.status = "UPDATING"
        self.render()

        try:

            process = subprocess.Popen(
                ["pkg", "update"],
                cwd=self.root,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            for line in process.stdout:
                self.add_terminal(line.rstrip())
                self.render()

            code = process.wait()

            if code != 0:
                self.add_terminal(
                    f"ERROR: pkg update failed ({code})"
                )
                return

            self.add_terminal("SUCCESS: Repository update completed.")

            self.add_terminal("$ pkg upgrade")

            self.render()

            process = subprocess.Popen(
                ["pkg", "upgrade"],
                cwd=self.root,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                bufsize=1
            )

            for line in process.stdout:
                self.add_terminal(line.rstrip())
                self.render()

            code = process.wait()

            if code == 0:
                self.add_terminal(
                    "SUCCESS: Termux upgrade completed."
                )
            else:
                self.add_terminal(
                    f"ERROR: pkg upgrade exited with code {code}"
                )

        except Exception as error:

            self.add_terminal("ERROR: " + str(error))

        finally:

            self.status = "READY"
            self.render()

    # --------------------------------------------------
    # HELP
    # --------------------------------------------------

    def help(self):

        return """
RENAN AI V3 COMMANDS

/help
/tools
/memories
/clear
/exit

INTEGRATED TERMINAL

/term pwd
/term ls
/term python --version
/term python -m py_compile main.py
/term git status

AUTOMATION

update termux

Commands outside the approved list are blocked.
"""

    # --------------------------------------------------
    # MAIN LOOP
    # --------------------------------------------------

    def run(self):

        self.engine = ConversationEngine()

        try:

            while True:

                self.render()

                user_input = Prompt.ask(
                    "[bold cyan]RENAN[/bold cyan]"
                ).strip()

                if not user_input:
                    continue

                lower = user_input.lower()

                if lower in ("exit", "quit", "/exit"):
                    break

                if lower == "/help":

                    self.add_chat("AI", self.help())
                    continue

                if lower == "/clear":

                    self.history.clear()
                    self.engine.memory.clear()

                    self.add_terminal(
                        "Conversation memory cleared."
                    )

                    continue

                if lower == "/tools":

                    result = "\n".join(
                        self.engine.tools.available_tools()
                    )

                    self.add_chat("AI", result)
                    continue

                if lower == "/memories":

                    result = self.engine.respond("/memories")
                    self.add_chat("AI", result)
                    continue

                if lower.startswith("/term "):

                    self.execute_terminal(user_input[6:])
                    continue

                self.add_chat("USER", user_input)

                skill, task = self.detect_task(user_input)

                self.detected_skill = skill

                self.add_terminal(
                    f"[DETECTOR] Skill: {skill}"
                )

                self.add_terminal(
                    f"[DETECTOR] Task: {task}"
                )

                if skill == "TERMUX":

                    self.update_termux()
                    self.add_chat(
                        "AI",
                        "Termux maintenance task detected. "
                        "Check the integrated terminal for execution results."
                    )
                    continue

                self.status = "THINKING"
                self.render()

                try:

                    response = self.engine.respond(user_input)

                    self.add_chat("AI", response)

                    self.add_terminal(
                        "SUCCESS: AI response completed."
                    )

                except Exception as error:

                    self.add_chat(
                        "AI",
                        "Execution error: " + str(error)
                    )

                    self.add_terminal(
                        "ERROR: " + str(error)
                    )

                finally:

                    self.status = "READY"

        except KeyboardInterrupt:
            pass

        finally:

            if self.engine:
                self.engine.close()

            self.console.print(
                "\n[bold green]RENAN AI V3 SESSION CLOSED.[/bold green]"
            )
