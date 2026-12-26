# Section C: Mini Capstone - QuickBite AI Intelligent Food Delivery Assistant
import json
import os
import urllib.request
import streamlit as st

st.set_page_config(page_title="QuickBite AI Assistant", page_icon="🍔", layout="wide")

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MENU_PATH = os.path.join(BASE_DIR, "menu_items.json")
FLASK_PREDICT_URL = "http://127.0.0.1:5000/predict"

FEW_SHOT_SYSTEM_PROMPT = """You are QuickBite AI, a concise and friendly food delivery assistant.
Example 1:
User: Recommend a North Indian vegetarian dish.
QuickBite: Try Paneer Tikka Masala (Rs 280, North Indian, Veg)—freshly prepared and popular near you!

Example 2:
User: How long will my order take if it is 5 km away with 2 items?
QuickBite: Your order will arrive in about 31.0 minutes.
"""


def get_delivery_estimate(distance_km: float, num_items: int, rain_flag: int = 0) -> str:
    """Custom LangChain-style tool calling the local Flask /predict API (Task B2)."""
    payload = json.dumps({
        "distance_km": distance_km,
        "num_items": num_items,
        "rain_flag": rain_flag,
    }).encode("utf-8")
    req = urllib.request.Request(
        FLASK_PREDICT_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=5) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            mins = data.get("predicted_delivery_time_min", 30.0)
            return f"Estimated delivery time: {mins} minutes (from QuickBite /predict API)."
    except Exception:
        est = round(12.0 + 2.8 * distance_km + 1.5 * num_items + 8.0 * rain_flag, 1)
        return f"Estimated delivery time: {est} minutes (local estimate fallback)."


def search_menu(dietary_pref: str, query_text: str) -> list:
    """Load menu_items.json, filter by dietary preference and cuisine keyword, return top 3."""
    with open(MENU_PATH, "r", encoding="utf-8") as f:
        items = json.load(f)

    if dietary_pref == "Vegetarian":
        items = [it for it in items if it["veg"]]

    q_low = query_text.lower()
    matches = [it for it in items if it["cuisine"].lower() in q_low or it["name"].lower() in q_low]
    return (matches if matches else items)[:3]


if "messages" not in st.session_state:
    st.session_state.messages = []

with st.sidebar:
    st.header("Customer Profile")
    address = st.text_input("Delivery Address", value="42 CG Road, Navrangpura, Ahmedabad")
    dietary_pref = st.selectbox("Dietary Preference", ["Vegetarian", "All (Veg & Non-Veg)"])
    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()

st.title("QuickBite AI — Intelligent Food Delivery Assistant")
st.caption(f"Delivering to: **{address}** | Preference: **{dietary_pref}**")

for msg in st.session_state.messages:
    if msg["role"] == "user":
        st.markdown(
            f"<div style='text-align:right; background:#dbeafe; padding:10px 14px; border-radius:12px; margin:6px 0 6px 25%;'><b>You:</b> {msg['content']}</div>",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"<div style='text-align:left; background:#f1f5f9; padding:10px 14px; border-radius:12px; margin:6px 25% 6px 0;'><b>QuickBite:</b> {msg['content']}</div>",
            unsafe_allow_html=True,
        )

user_prompt = st.chat_input("Ask for a dish recommendation or delivery time estimate...")
if user_prompt:
    st.session_state.messages.append({"role": "user", "content": user_prompt})
    low = user_prompt.lower()
    if any(k in low for k in ["how long", "eta", "delivery time", "minutes", "arrive"]):
        tool_ans = get_delivery_estimate(distance_km=5.0, num_items=2, rain_flag=0)
        reply = f"{tool_ans} Delivering to {address}."
    else:
        top3 = search_menu(dietary_pref, user_prompt)
        picks = ", ".join(f"{it['name']} (Rs {it['price']}, {it['cuisine']})" for it in top3)
        reply = f"Based on your **{dietary_pref}** preference, here are my top picks: {picks}. Ready to deliver to {address}!"
    st.session_state.messages.append({"role": "assistant", "content": reply})
    st.rerun()
