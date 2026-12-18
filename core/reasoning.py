from datetime import datetime


class ReasoningEngine:

    def analyze(self, user_input):
        if not isinstance(user_input, str):
            raise TypeError("Input must be text")

        question = user_input.strip()

        if not question:
            return None

        analysis = {
            "timestamp": datetime.now().isoformat(),
            "length": len(question),
            "category": self.detect_category(question),
            "priority": self.detect_priority(question),
            "question": question
        }

        return analysis

    def detect_category(self, text):
        text = text.lower()

        categories = {
            "python": ["python", "pip", "traceback", "module"],
            "linux": ["linux", "ubuntu", "kali", "terminal"],
            "termux": ["termux", "pkg install", "android shell"],
            "android": ["adb", "android", "apk", "device"],
            "cybersecurity": [
                "security", "vulnerability",
                "firewall", "crapi", "owasp"
            ],
            "ai_development": [
                "ai", "model", "api", "agent", "llm"
            ]
        }

        for category, keywords in categories.items():
            if any(word in text for word in keywords):
                return category

        return "general"

    def detect_priority(self, text):
        text = text.lower()

        if any(word in text for word in [
            "error", "crash", "failed", "broken"
        ]):
            return "high"

        return "normal"
