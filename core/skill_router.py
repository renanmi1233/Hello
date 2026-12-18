class SkillRouter:

    SKILLS = {
        "code_intelligence": [
            "analyze code",
            "analyze this code",
            "review code",
            "debug code",
            "find bug",
            "explain code",
            "optimize code",
            "code analysis",
            "source code",
            "code review",
            "programming code"
        ],

        "python": [
            "python", "pip", "traceback",
            "syntax", "debug", "function",
            "class", "script"
        ],

        "linux": [
            "linux", "ubuntu", "kali",
            "bash", "shell", "terminal"
        ],

        "termux": [
            "termux", "pkg install",
            "android shell"
        ],

        "cybersecurity": [
            "cybersecurity", "security",
            "vulnerability", "owasp",
            "crapi", "firewall", "defense"
        ],

        "android": [
            "android", "apk",
            "device", "battery", "logcat"
        ]
    }

    def detect(self, message):
        text = message.lower()
        scores = {}

        for skill, keywords in self.SKILLS.items():
            scores[skill] = sum(
                1 for keyword in keywords
                if keyword in text
            )

        best_skill = max(scores, key=scores.get)

        if scores[best_skill] == 0:
            return {
                "skill": "general",
                "confidence": 0
            }

        return {
            "skill": best_skill,
            "confidence": scores[best_skill]
        }
