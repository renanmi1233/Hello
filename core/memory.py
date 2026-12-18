import json
from pathlib import Path
from threading import RLock

from config import MEMORY_FILE, MAX_HISTORY


class MemoryEngine:

    def __init__(self):
        self.path = Path(MEMORY_FILE)
        self.facts_path = self.path.parent / "long_term_memory.json"
        self.lock = RLock()

        self.history = []
        self.facts = []

        self.load()
        self.load_facts()

    def load(self):
        with self.lock:
            try:
                data = json.loads(
                    self.path.read_text(encoding="utf-8")
                ) if self.path.exists() else []

                if isinstance(data, list):
                    self.history = [
                        item for item in data
                        if isinstance(item, dict)
                        and item.get("role") in ("user", "assistant")
                        and isinstance(item.get("content"), str)
                    ][-MAX_HISTORY:]

            except (OSError, json.JSONDecodeError):
                self.history = []

    def save(self):
        with self.lock:
            self.path.parent.mkdir(parents=True, exist_ok=True)

            temporary = self.path.with_suffix(".tmp")

            temporary.write_text(
                json.dumps(
                    self.history[-MAX_HISTORY:],
                    ensure_ascii=False,
                    indent=2
                ),
                encoding="utf-8"
            )

            temporary.replace(self.path)

    def load_facts(self):
        with self.lock:
            try:
                data = json.loads(
                    self.facts_path.read_text(encoding="utf-8")
                ) if self.facts_path.exists() else []

                self.facts = data if isinstance(data, list) else []

            except (OSError, json.JSONDecodeError):
                self.facts = []

    def save_facts(self):
        with self.lock:
            self.facts_path.parent.mkdir(
                parents=True,
                exist_ok=True
            )

            temporary = self.facts_path.with_suffix(".tmp")

            temporary.write_text(
                json.dumps(
                    self.facts,
                    ensure_ascii=False,
                    indent=2
                ),
                encoding="utf-8"
            )

            temporary.replace(self.facts_path)

    def add(self, role, content):
        if role not in ("user", "assistant"):
            raise ValueError("Invalid role")

        if not isinstance(content, str) or not content.strip():
            return

        with self.lock:
            self.history.append({
                "role": role,
                "content": content
            })

            self.history = self.history[-MAX_HISTORY:]
            self.save()

    def remember(self, fact):
        fact = fact.strip()

        if not fact:
            return False

        with self.lock:
            if fact not in self.facts:
                self.facts.append(fact)
                self.save_facts()

        return True

    def get_facts(self):
        with self.lock:
            return self.facts.copy()

    def forget(self, index):
        with self.lock:
            if 0 <= index < len(self.facts):
                self.facts.pop(index)
                self.save_facts()
                return True

        return False

    def get_history(self):
        with self.lock:
            return self.history.copy()

    def clear(self):
        with self.lock:
            self.history = []
            self.save()
