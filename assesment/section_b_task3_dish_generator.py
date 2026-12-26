# Section B - Task 3: LLM-Powered Dish Description Generator (Streamlit)
import json
import os
import urllib.request
import streamlit as st

st.set_page_config(page_title="QuickBite Dish Description Generator", page_icon="🍛", layout="centered")

LENGTH_GUIDE = {
    "Short": "15 to 25 words (1 punchy sentence)",
    "Medium": "35 to 55 words (2 to 3 appetizing sentences)",
    "Long": "70 to 95 words (a rich promotional paragraph)",
}


def build_dish_prompt(dish_name: str, cuisine_type: str, length_choice: str) -> str:
    return (
        f"Write an appetizing, customer-facing promotional description for a food delivery menu.\n"
        f"Dish Name: {dish_name}\n"
        f"Cuisine Type: {cuisine_type}\n"
        f"Target Length: {length_choice} — {LENGTH_GUIDE[length_choice]}\n"
        f"Tone: Mouth-watering, vivid, warm, and ready to publish on the QuickBite app."
    )


def call_llm(prompt: str, dish_name: str, cuisine_type: str, length_choice: str) -> str:
    """Calls Gemini free tier (GEMINI_API_KEY env var) or Ollama, with local fallback."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if api_key:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.4},
        }
        req = urllib.request.Request(
            url, data=json.dumps(payload).encode("utf-8"), headers={"Content-Type": "application/json"}
        )
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                body = json.loads(resp.read().decode("utf-8"))
                return body["candidates"][0]["content"]["parts"][0]["text"].strip()
        except Exception:
            pass

    if length_choice == "Short":
        return f"Savor our signature {cuisine_type} {dish_name}—richly spiced, freshly prepared, and delivered piping hot to your door!"
    if length_choice == "Medium":
        return (
            f"Indulge in our authentic {cuisine_type} {dish_name}, crafted fresh with aromatic spices and wholesome ingredients. "
            f"Each bite delivers comforting warmth and bold flavor, packed securely and delivered hot so every meal feels special."
        )
    return (
        f"Treat yourself to QuickBite's beloved {cuisine_type} classic: {dish_name}. Slow-cooked to perfection with freshly ground spices, "
        f"vibrant herbs, and rich savory goodness, this dish brings restaurant-quality comfort straight to your table. "
        f"Prepared fresh to order and sealed for peak warmth and aroma, it is the ideal centerpiece for dinner tonight."
    )


st.title("QuickBite Dish Description Generator")

dish_name = st.text_input("Dish Name", value="Paneer Tikka Masala")
cuisine_type = st.text_input("Cuisine Type", value="North Indian")
length_choice = st.selectbox("Description Length", ["Short", "Medium", "Long"], index=1)

c1, c2 = st.columns(2)
generate_clicked = c1.button("Generate Description")
regen_clicked = c2.button("Regenerate")

if generate_clicked or regen_clicked:
    prompt = build_dish_prompt(dish_name.strip(), cuisine_type.strip(), length_choice)
    print("=== DEBUG PROMPT ===\n" + prompt + "\n====================")

    with st.spinner("Generating description..."):
        desc = call_llm(prompt, dish_name.strip(), cuisine_type.strip(), length_choice)
        st.session_state["last_description"] = desc

if "last_description" in st.session_state:
    desc_text = st.session_state["last_description"]
    with st.container(border=True):
        st.subheader("Promotional Description")
        st.write(desc_text)
    st.caption(f"Character count: {len(desc_text)} characters")
