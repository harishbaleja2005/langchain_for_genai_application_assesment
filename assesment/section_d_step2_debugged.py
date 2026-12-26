# Section D - Step 2: Human-Debugged & Hardened Order Tracking Assistant
import re

ORDERS = {
    "#101": "Preparing",
    "#102": "Out for delivery",
    "#103": "Delivered",
}


class SafeConversationMemory:
    """FIX 1: Explicitly matches memory_key='history' used inside the prompt template."""
    def __init__(self):
        self.memory_key = "history"
        self.lines = []

    def add(self, user_text: str, bot_text: str):
        self.lines.append(f"User: {user_text}")
        self.lines.append(f"Bot: {bot_text}")

    def get_history(self) -> str:
        return "\n".join(self.lines)


def run_debugged_tracker(scripted_inputs: list = None):
    memory = SafeConversationMemory()
    queried_ids = set()
    last_order_id = None
    it = iter(scripted_inputs) if scripted_inputs is not None else None

    while True:
        if it is not None:
            user_q = next(it)
            print(f"You: {user_q}")
        else:
            user_q = input("You: ")

        # FIX 2: Strip whitespace and lowercase before checking 'quit'
        if user_q.strip().lower() == "quit":
            print(f"\nSession complete. Unique order IDs queried: {len(queried_ids)} ({sorted(queried_ids)})")
            break

        # FIX 3: Safe regex extraction supporting follow-ups via memory
        m = re.search(r"(#\d+)", user_q)
        if m:
            oid = m.group(1)
        elif last_order_id:
            oid = last_order_id
        else:
            ans = "Please share an order ID such as #101, #102, or #103."
            print(f"Bot: {ans}")
            memory.add(user_q, ans)
            continue

        # FIX 4: Safe dictionary lookup handling unknown order IDs without KeyError
        status = ORDERS.get(oid)
        if status is None:
            ans = f"Sorry, I could not find order {oid}. Please check your order ID and try again."
        else:
            queried_ids.add(oid)
            last_order_id = oid
            ans = f"Order {oid} is currently '{status}'."

        print(f"Bot: {ans}")
        memory.add(user_q, ans)


if __name__ == "__main__":
    run_debugged_tracker([
        "Where is my order #101?",
        "What about order #102?",
        "Can you check #999?",
        "  quit  ",
    ])
