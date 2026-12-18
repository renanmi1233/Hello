from core.ai_engine import AIEngine
from core.memory import MemoryEngine
from core.reasoning import ReasoningEngine
from core.skill_router import SkillRouter
from core.tool_engine import ToolEngine


class ConversationEngine:

    def __init__(self):
        self.ai = AIEngine()
        self.memory = MemoryEngine()
        self.reasoning = ReasoningEngine()
        self.router = SkillRouter()
        self.tools = ToolEngine()

    def select_tool(self, message):
        text = message.lower()

        if any(x in text for x in [
            "system information",
            "system info",
            "device environment"
        ]):
            return "system_info"

        if any(x in text for x in [
            "python diagnostics",
            "python environment"
        ]):
            return "python_diagnostics"

        if any(x in text for x in [
            "termux environment",
            "environment information",
            "environment info"
        ]):
            return "environment_info"

        if any(x in text for x in [
            "list project files",
            "show project files",
            "project structure",
            "project tree"
        ]):
            return "project_tree"

        return None

    def respond(self, user_input):
        user_input = user_input.strip()

        if not user_input:
            return "Please enter a message."

        if user_input.lower() == "/clear":
            self.memory.clear()
            return "Conversation memory cleared."

        if user_input.lower() == "/tools":
            return "\\n".join(self.tools.available_tools())

        if user_input.startswith("/remember "):
            fact = user_input[10:].strip()
            if fact:
                self.memory.remember(fact)
                return "Long-term memory saved."
            return "Nothing to remember."

        if user_input.lower() == "/memories":
            facts = self.memory.get_facts()
            if not facts:
                return "No long-term memories saved."
            return "\n".join(
                f"LONG-TERM USER MEMORY:\n"
                for i, fact in enumerate(facts)
            )

        if user_input.startswith("/forget "):
            try:
                index = int(user_input[8:].strip())
                if self.memory.forget(index):
                    return "Memory entry deleted."
                return "Memory index not found."
            except ValueError:
                return "Usage: /forget INDEX"

        analysis = self.reasoning.analyze(user_input)
        skill = self.router.detect(user_input)
        messages = self.memory.get_history()

        facts = self.memory.get_facts()
        if facts:
            memory_context = (
                "LONG-TERM USER MEMORY:\\n"
                + "\\n".join(f"- {fact}" for fact in facts)
            )
            messages.insert(0, {
                "role": "system",
                "content": memory_context
            })

        context = (
            "RENAN AI V3 INTELLIGENCE\\n"
            f"Detected Skill: {skill['skill']}\\n"
            f"Confidence: {skill['confidence']}\\n"
            f"Category: {analysis['category']}\\n"
            f"Priority: {analysis['priority']}\\n"
        )

        selected_tool = self.select_tool(user_input)

        if selected_tool:
            result = self.tools.execute(selected_tool)
            context += (
                "\\nTOOL EXECUTION RESULT:\\n"
                f"Tool: {selected_tool}\\n"
                f"Result: {result}\\n"
                "Use this actual result when answering. "
                "Do not invent missing information."
            )

        messages.insert(0, {
            "role": "system",
            "content": context
        })
        messages.append({
            "role": "user",
            "content": user_input
        })

        response = self.ai.chat(messages)

        if response.startswith("ERROR:"):
            return response

        self.memory.add("user", user_input)
        self.memory.add("assistant", response)

        return response

    def close(self):
        self.ai.close()
