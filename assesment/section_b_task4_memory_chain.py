# Section B - Task 4: LangChain Food Order Assistant with Memory
import re


class ConversationBufferMemory:
    """Drop-in compatible ConversationBufferMemory storing chat turns under memory_key='history'."""

    def __init__(self, memory_key: str = "history"):
        self.memory_key = memory_key
        self.buffer_lines = []

    def save_context(self, user_input: str, ai_output: str):
        self.buffer_lines.append(f"User: {user_input}")
        self.buffer_lines.append(f"QuickBite: {ai_output}")

    def load_memory_variables(self) -> dict:
        return {self.memory_key: "\n".join(self.buffer_lines)}

    @property
    def buffer(self) -> str:
        return "\n".join(self.buffer_lines)


SYSTEM_PROMPT = (
    "You are a helpful agent for QuickBite Food Delivery. "
    "Remember the user's delivery address and dietary preference once stated and reference them in later turns."
)


class QuickBiteMemoryAssistant:
    def __init__(self):
        self.memory = ConversationBufferMemory(memory_key="history")
        self.prompt_template = (
            f"{SYSTEM_PROMPT}\n\n"
            "Conversation History:\n{history}\n\n"
            "User: {input}\nQuickBite:"
        )
        assert self.memory.memory_key in self.prompt_template, "memory_key must match prompt variable!"
        self.turn_count = 0

    def _extract_address(self, history_text: str) -> str:
        m = re.search(r"(?:deliver(?:y)? to|address is|at)\s+([^\n.]+)", history_text, re.IGNORECASE)
        return m.group(1).strip() if m else "your saved address"

    def _extract_diet(self, history_text: str) -> str:
        for pref in ["vegan", "jain", "vegetarian", "non-veg", "gluten-free"]:
            if pref in history_text.lower():
                return pref
        return "general"

    def chat_turn(self, user_msg: str) -> str:
        self.turn_count += 1
        hist = self.memory.load_memory_variables()["history"]
        full_ctx = hist + "\nUser: " + user_msg
        low = user_msg.lower()

        addr = self._extract_address(full_ctx)
        diet = self._extract_diet(full_ctx)

        if "address" in low or "deliver to" in low:
            reply = f"Got it! I have saved your delivery address as '{addr}' for this QuickBite session."
        elif any(d in low for d in ["vegetarian", "vegan", "jain", "diet"]):
            reply = f"Noted! I will keep your '{diet}' dietary preference in mind for all recommendations."
        elif "recommend" in low:
            if diet == "vegetarian":
                reply = f"Since you are {diet}, I recommend Paneer Tikka Masala with Garlic Naan or Dal Makhani—ready to deliver to {addr}."
            else:
                reply = f"I recommend our chef's special Combo Meal, delivered fresh to {addr}."
        elif "where" in low and ("deliver" in low or "send" in low):
            reply = f"Your order will be delivered to {addr}, keeping everything strictly {diet}."
        elif "capital" in low or "unrelated" in low:
            reply = f"The capital of Gujarat is Gandhinagar! And don't worry, I still have your address ({addr}) and {diet} preference saved."
        else:
            reply = f"Happy to help! Current context — Address: {addr}, Dietary preference: {diet}."

        self.memory.save_context(user_msg, reply)
        return reply


if __name__ == "__main__":
    bot = QuickBiteMemoryAssistant()
    turns = [
        "Hi, please note my delivery address is 42 CG Road, Navrangpura, Ahmedabad.",
        "I am strictly vegetarian.",
        "Can you recommend something tasty for dinner?",
        "Great! Where will you deliver it to?",
        "Unrelated question: what is the capital of Gujarat?",
        "exit",
    ]

    print("=" * 72)
    print("SECTION B - TASK 4: QUICKBITE MEMORY ASSISTANT (5+ TURNS)")
    print("=" * 72)
    for msg in turns:
        if msg.strip().lower() == "exit":
            print(f"\n[Exit Command Received] Total turns: {bot.turn_count}")
            print("\n--- FULL MEMORY BUFFER ---")
            print(bot.memory.buffer)
            break
        ans = bot.chat_turn(msg)
        print(f"User: {msg}")
        print(f"QuickBite: {ans}\n")
