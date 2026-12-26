# Section D - Step 1: Original AI-Generated Code (Contains 3 Common Bugs)
# BUG 1: Uses deprecated/misspelled `ConversationalChain` name
# BUG 2: Does not handle missing order ID in ORDERS dict (KeyError)
# BUG 3: Prompt template omits `{history}` so memory is ignored on follow-up turns

ORDERS = {
    "#101": "Preparing",
    "#102": "Out for delivery",
    "#103": "Delivered",
}

def ai_order_tracker():
    queried = set()
    while True:
        q = input("You: ")
        if q == "quit":
            break
        order_id = "#" + q.split("#")[1][:3]  # crashes if no '#' present
        status = ORDERS[order_id]              # BUG 2: KeyError if not found
        queried.add(order_id)
        print(f"Bot: Order {order_id} is {status}.")
    print("Unique orders queried:", len(queried))
