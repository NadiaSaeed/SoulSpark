import json
import os
import re
import streamlit as st
from groq import Groq

st.set_page_config(
    page_title="SoulSpark — a little joy for your day",
    page_icon="✨",
    layout="centered",
    initial_sidebar_state="collapsed",
)

# ---------- Soft, joyful visual design ----------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

    :root { --ink:#34304a; --muted:#77738b; --pink:#ffe6ef; --lav:#eee9ff; --gold:#fff2cf; }
    .stApp {
        background:
          radial-gradient(circle at 8% 5%, rgba(255,220,235,.75), transparent 28%),
          radial-gradient(circle at 92% 18%, rgba(224,218,255,.8), transparent 30%),
          linear-gradient(145deg, #fffaf7 0%, #fff8fc 48%, #f8f7ff 100%);
        color:var(--ink);
        font-family:'DM Sans', sans-serif;
    }
    .block-container { max-width: 850px; padding-top: 2.2rem; padding-bottom: 4rem; }
    .hero { text-align:center; padding: 1.1rem 1rem .8rem; }
    .sparkle { font-size:2.4rem; letter-spacing:.35rem; }
    .hero h1 {
        font-family:'Playfair Display',serif; font-size: clamp(2.5rem, 7vw, 4rem);
        line-height:1.05; color:#51466d; margin:.4rem 0 .65rem;
    }
    .hero p { color:#77718b; font-size:1.08rem; margin:0 auto; max-width:590px; }
    .mini-note {
        text-align:center; color:#8a8297; font-size:.88rem; margin:1.1rem 0 1.6rem;
    }
    div[data-testid="stTextArea"] textarea {
        border:1px solid #e9dfee; border-radius:18px; background:rgba(255,255,255,.82);
        font-size:1.02rem; padding:1rem; color:#39334d;
    }
    div[data-testid="stTextArea"] textarea:focus { border-color:#c9b8ed; box-shadow:0 0 0 2px #eee8ff; }
    div.stButton > button {
        border:0; border-radius:999px; padding:.72rem 1.5rem; font-weight:700;
        color:white; background:linear-gradient(100deg,#e68caf,#9c8bd8);
        box-shadow:0 8px 22px rgba(168,130,190,.22); transition:transform .15s ease;
    }
    div.stButton > button:hover { color:white; transform:translateY(-2px); border:0; }
    .result-heading { font-family:'Playfair Display',serif; color:#594d73; font-size:1.65rem; margin:1.3rem 0 .2rem; }
    .emoji-card {
        background:rgba(255,255,255,.82); border:1px solid #eee5f0; border-radius:22px;
        padding:1rem 1.15rem; margin:.75rem 0; box-shadow:0 7px 24px rgba(105,83,125,.06);
    }
    .emoji-art { font-size:2.35rem; line-height:1.5; letter-spacing:.08rem; }
    .emoji-label { color:#6d5b83; font-weight:700; margin:.2rem 0; }
    .emoji-caption { color:#77738b; font-size:.94rem; }
    .blessing {
        background:linear-gradient(120deg,rgba(255,235,242,.95),rgba(239,235,255,.95));
        border:1px solid #f0e3f0; border-radius:24px; padding:1.35rem 1.4rem; margin-top:1.1rem;
        text-align:center;
    }
    .blessing .quote { font-family:'Playfair Display',serif; color:#594d73; font-size:1.35rem; line-height:1.45; }
    .blessing .small { color:#82788f; font-size:.9rem; margin-top:.5rem; }
    .footer { text-align:center; color:#aaa1b2; font-size:.8rem; margin-top:2.4rem; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.markdown(
    """
    <div class="hero">
      <div class="sparkle">✨ 🌷 💗</div>
      <h1>SoulSpark</h1>
      <p>A tiny pocket of warmth. Share what’s on your heart, and let’s turn it into
      colourful emoji art, a gentle blessing, and a little moment of joy.</p>
    </div>
    <div class="mini-note">Your feelings are welcome here — happy, messy, hopeful, or somewhere in between.</div>
    """,
    unsafe_allow_html=True,
)

with st.container():
    feeling = st.text_area(
        "What is your heart feeling today?",
        placeholder="For example: I finally finished something I was worried about, and I feel relieved and proud...",
        height=135,
        max_chars=1200,
        label_visibility="visible",
    )
    col1, col2 = st.columns([1, 1])
    with col1:
        style = st.selectbox(
            "Choose your sparkle style",
            ["Surprise me ✨", "Cute & cuddly 🧸", "Dreamy & magical 🌙", "Bright & playful 🎉", "Calm & comforting 🌿"],
        )
    with col2:
        language = st.selectbox("Blessing language", ["English", "Urdu", "Roman Urdu"])

    create = st.button("✨ Turn my feeling into joy", use_container_width=True)

def get_client():
    api_key = st.secrets.get("GROQ_API_KEY", None) if hasattr(st, "secrets") else None
    api_key = api_key or os.getenv("GROQ_API_KEY")
    if not api_key:
        return None
    return Groq(api_key=api_key)

def clean_json(text):
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return json.loads(text)

def create_soul_message(client, feeling_text, selected_style, selected_language):
    model = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")
    system_prompt = """
You are SoulSpark, a warm, uplifting creative companion. You are not a therapist
and must not diagnose, make promises, or dismiss difficult emotions. Respond with
kindness, emotional validation, gentle optimism, and culturally respectful language.
Create original emoji compositions using Unicode emoji, symbols, spacing and decorative
characters. Make each composition visually distinct and fun, not just a repeated emoji row.
Do not claim that everything will definitely be fine. Never shame the user for a feeling.
If the user expresses immediate intent to hurt themselves or someone else, prioritize a
short compassionate safety response encouraging them to contact local emergency services
or a trusted person immediately; do not treat emoji art as the main response.
Return ONLY valid JSON with this exact structure:
{
  "mood_name": "short gentle mood name",
  "intro": "one validating sentence",
  "emoji_designs": [
    {"name":"design name","art":"emoji art on one or two lines","meaning":"short explanation"},
    {"name":"design name","art":"emoji art on one or two lines","meaning":"short explanation"},
    {"name":"design name","art":"emoji art on one or two lines","meaning":"short explanation"}
  ],
  "blessing": "a short warm blessing or kind wish",
  "affirmation": "one gentle, believable affirmation"
}
Use the requested blessing language. Keep all content concise, safe, and personal to the feeling.
"""
    user_prompt = f"""
The person's feeling: {feeling_text}
Visual style preference: {selected_style}
Blessing language: {selected_language}
Create three distinct, interesting emoji-art designs and a warm blessing.
"""
    response = client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_prompt},
        ],
        temperature=0.9,
        max_tokens=850,
        response_format={"type": "json_object"},
    )
    return clean_json(response.choices[0].message.content)

if create:
    if not feeling.strip():
        st.warning("Write just a sentence or two about how you feel. There is no perfect way to say it. 💗")
    else:
        client = get_client()
        if client is None:
            st.error(
                "The Groq API key is missing. Add GROQ_API_KEY to your Streamlit secrets "
                "or environment variables, then try again."
            )
        else:
            try:
                with st.spinner("Gathering a little sparkle for you... ✨"):
                    result = create_soul_message(client, feeling.strip(), style, language)

                st.markdown('<div class="result-heading">A little reflection for your heart 💞</div>', unsafe_allow_html=True)
                st.markdown(
                    f'<div class="emoji-card"><div class="emoji-label">{result.get("mood_name", "Your moment")}</div>'
                    f'<div class="emoji-caption">{result.get("intro", "")}</div></div>',
                    unsafe_allow_html=True,
                )

                st.markdown("### Your emoji creations")
                for item in result.get("emoji_designs", [])[:3]:
                    art = item.get("art", "")
                    # Escape model-provided text before inserting it into HTML.
                    import html
                    st.markdown(
                        f'<div class="emoji-card"><div class="emoji-label">{html.escape(item.get("name", "A little design"))}</div>'
                        f'<div class="emoji-art">{html.escape(art).replace(chr(10), "<br>")}</div>'
                        f'<div class="emoji-caption">{html.escape(item.get("meaning", ""))}</div></div>',
                        unsafe_allow_html=True,
                    )

                import html
                st.markdown(
                    f'<div class="blessing"><div class="quote">“{html.escape(result.get("blessing", ""))}”</div>'
                    f'<div class="small">A little blessing, just for this moment 🌸</div></div>',
                    unsafe_allow_html=True,
                )
                st.markdown("### Keep this close 🌼")
                st.success(result.get("affirmation", "You deserve patience and kindness, including from yourself."))
                st.caption("A gentle reminder: you do not have to solve everything today. One small breath and one small step are enough.")
            except Exception as exc:
                st.error("I couldn’t create your SoulSpark just now. Please check your API key/model setting and try again.")
                with st.expander("Technical details"):
                    st.code(str(exc))

st.markdown(
    '<div class="footer">Made with kindness • SoulSpark is a creative companion, not a substitute for professional support.</div>',
    unsafe_allow_html=True,
)
