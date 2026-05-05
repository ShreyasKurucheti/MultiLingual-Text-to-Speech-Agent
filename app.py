import streamlit as st
import speech_recognition as sr
from gtts import gTTS
from deep_translator import GoogleTranslator
import google.generativeai as genai
import tempfile
import time
import os

# ─────────────────────────────────────────────
# PAGE CONFIG  (must be first Streamlit call)
# ─────────────────────────────────────────────
st.set_page_config(
    page_title="LINGUA · AI Voice Assistant",
    page_icon="🌐",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─────────────────────────────────────────────
# GLOBAL CSS
# ─────────────────────────────────────────────
st.markdown("""
<style>
/* ── Fonts ─────────────────────────────── */
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;1,300&display=swap');

/* ── Reset & Base ───────────────────────── */
*, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }

html, body, [data-testid="stAppViewContainer"] {
    background: #05070f !important;
    font-family: 'DM Sans', sans-serif;
    color: #e8eaf0;
}

[data-testid="stAppViewContainer"] > .main { padding: 0 !important; }
[data-testid="stHeader"] { display: none !important; }
[data-testid="stSidebar"] { display: none !important; }
footer { display: none !important; }
#MainMenu { display: none !important; }

/* ── Scrollbar ──────────────────────────── */
::-webkit-scrollbar { width: 6px; }
::-webkit-scrollbar-track { background: #0a0d1a; }
::-webkit-scrollbar-thumb { background: #2a6fff40; border-radius: 3px; }

/* ── Noise overlay ──────────────────────── */
body::before {
    content: '';
    position: fixed; inset: 0; z-index: 0;
    background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.9' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.04'/%3E%3C/svg%3E");
    pointer-events: none; opacity: .45;
}

/* ── Ambient glow blobs ─────────────────── */
.blob-container {
    position: fixed; inset: 0; z-index: 0; pointer-events: none; overflow: hidden;
}
.blob {
    position: absolute; border-radius: 50%;
    filter: blur(90px); opacity: .18;
    animation: drift 14s ease-in-out infinite alternate;
}
.blob-1 { width:500px; height:500px; background:#1a4fff; top:-120px; left:-100px; animation-delay:0s; }
.blob-2 { width:400px; height:400px; background:#7c3aed; bottom:-80px; right:-80px; animation-delay:-5s; }
.blob-3 { width:300px; height:300px; background:#0ea5e9; top:40%; left:55%; animation-delay:-9s; }

@keyframes drift {
    0%   { transform: translate(0,0) scale(1); }
    100% { transform: translate(40px,30px) scale(1.12); }
}

/* ── Layout wrapper ─────────────────────── */
.app-shell {
    position: relative; z-index: 1;
    max-width: 960px; margin: 0 auto;
    padding: 2.5rem 2rem 4rem;
    min-height: 100vh;
}

/* ── Header ─────────────────────────────── */
.header {
    text-align: center;
    margin-bottom: 3rem;
    animation: fadeSlideDown .8s ease both;
}
.header-badge {
    display: inline-block;
    font-family: 'Syne', sans-serif;
    font-size: .7rem; font-weight: 600; letter-spacing: .18em;
    text-transform: uppercase; color: #4d8aff;
    background: #4d8aff14; border: 1px solid #4d8aff30;
    padding: .28rem .9rem; border-radius: 99px;
    margin-bottom: 1rem;
}
.header-title {
    font-family: 'Syne', sans-serif;
    font-size: clamp(2.4rem, 6vw, 4rem);
    font-weight: 800; letter-spacing: -.03em;
    line-height: 1.05;
    background: linear-gradient(135deg, #e8eaf0 0%, #7eb3ff 50%, #a78bfa 100%);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
}
.header-sub {
    color: #6b7a99; font-size: 1rem; font-weight: 300;
    margin-top: .6rem; letter-spacing: .02em;
}

/* ── Glass card ─────────────────────────── */
.glass-card {
    background: rgba(255,255,255,.035);
    border: 1px solid rgba(255,255,255,.08);
    border-radius: 20px;
    padding: 1.8rem 2rem;
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    box-shadow: 0 4px 40px rgba(0,0,0,.35), inset 0 1px 0 rgba(255,255,255,.06);
    animation: fadeSlideUp .7s ease both;
}
.glass-card + .glass-card { margin-top: 1.5rem; }

/* ── Section label ──────────────────────── */
.section-label {
    font-family: 'Syne', sans-serif;
    font-size: .72rem; font-weight: 700; letter-spacing: .16em;
    text-transform: uppercase; color: #4d8aff;
    margin-bottom: 1rem;
    display: flex; align-items: center; gap: .5rem;
}
.section-label::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, #4d8aff30, transparent);
}

/* ── Streamlit widget overrides ─────────── */
[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: rgba(255,255,255,.05) !important;
    border: 1px solid rgba(255,255,255,.1) !important;
    border-radius: 12px !important;
    color: #e8eaf0 !important;
}
[data-testid="stTextInput"] > div > div > input {
    background: rgba(255,255,255,.05) !important;
    border: 1px solid rgba(255,255,255,.1) !important;
    border-radius: 12px !important;
    color: #e8eaf0 !important;
    padding: .75rem 1rem !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: .95rem !important;
    transition: border-color .2s, box-shadow .2s !important;
}
[data-testid="stTextInput"] > div > div > input:focus {
    border-color: #4d8aff80 !important;
    box-shadow: 0 0 0 3px #4d8aff18 !important;
    outline: none !important;
}
[data-testid="stTextInput"] > div > div > input::placeholder { color: #3d4a6a !important; }

label, .stSelectbox label, .stMultiSelect label, .stTextInput label {
    color: #8899bb !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: .85rem !important;
    font-weight: 400 !important;
}

/* ── Buttons ─────────────────────────────── */
.stButton > button {
    width: 100%;
    background: linear-gradient(135deg, #2a5fff 0%, #1a3ecf 100%) !important;
    color: #fff !important;
    border: none !important;
    border-radius: 14px !important;
    padding: .8rem 1.5rem !important;
    font-family: 'Syne', sans-serif !important;
    font-size: .9rem !important;
    font-weight: 700 !important;
    letter-spacing: .06em !important;
    cursor: pointer !important;
    transition: transform .15s, box-shadow .15s, filter .15s !important;
    box-shadow: 0 4px 20px #2a5fff35 !important;
}
.stButton > button:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 28px #2a5fff55 !important;
    filter: brightness(1.08) !important;
}
.stButton > button:active { transform: translateY(0) !important; }

/* Voice button accent */
div[data-testid="column"]:last-child .stButton > button {
    background: linear-gradient(135deg, #7c3aed 0%, #5b21b6 100%) !important;
    box-shadow: 0 4px 20px #7c3aed40 !important;
}
div[data-testid="column"]:last-child .stButton > button:hover {
    box-shadow: 0 8px 28px #7c3aed60 !important;
}

/* ── Alert boxes ─────────────────────────── */
[data-testid="stAlert"] {
    border-radius: 14px !important;
    border: none !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stSuccess {
    background: #0d2d1e !important;
    border-left: 3px solid #22c55e !important;
}
.stInfo {
    background: #0a1829 !important;
    border-left: 3px solid #3b82f6 !important;
}
.stWarning {
    background: #1e1608 !important;
    border-left: 3px solid #f59e0b !important;
}
.stError {
    background: #1e0a0a !important;
    border-left: 3px solid #ef4444 !important;
}

/* ── Translation result cards ───────────── */
.trans-card {
    background: rgba(74,130,255,.06);
    border: 1px solid rgba(74,130,255,.18);
    border-radius: 14px; padding: 1rem 1.2rem;
    margin: .6rem 0;
    animation: fadeSlideUp .5s ease both;
}
.trans-lang {
    font-family: 'Syne', sans-serif;
    font-size: .7rem; font-weight: 700; letter-spacing: .12em;
    text-transform: uppercase; color: #4d8aff;
    margin-bottom: .3rem;
}
.trans-text { color: #c8d0e8; font-size: .95rem; line-height: 1.55; }

/* ── Listening pulse ────────────────────── */
.pulse-ring {
    display: inline-block; width: 12px; height: 12px;
    border-radius: 50%; background: #ef4444;
    animation: pulse-anim 1s ease-in-out infinite;
    margin-right: 6px; vertical-align: middle;
}
@keyframes pulse-anim {
    0%, 100% { transform: scale(1); opacity: 1; }
    50%       { transform: scale(1.5); opacity: .4; }
}

/* ── Divider ─────────────────────────────── */
.fancy-divider {
    display: flex; align-items: center; gap: 1rem;
    margin: 2rem 0; color: #2a3555;
    font-family: 'Syne', sans-serif; font-size: .7rem; letter-spacing: .15em;
    text-transform: uppercase;
}
.fancy-divider::before, .fancy-divider::after {
    content: ''; flex: 1; height: 1px;
    background: linear-gradient(90deg, transparent, #2a3555, transparent);
}

/* ── Language grid ──────────────────────── */
.lang-grid {
    display: grid; grid-template-columns: 1fr 1fr; gap: 1rem; margin-top: .5rem;
}

/* ── Audio player override ───────────────── */
audio {
    width: 100%; height: 36px; margin-top: .5rem;
    border-radius: 99px; accent-color: #4d8aff;
    filter: invert(0);
}

/* ── Stats row ──────────────────────────── */
.stats-row {
    display: flex; gap: 1rem; margin-top: 1.5rem;
    animation: fadeSlideUp .9s ease both;
}
.stat-pill {
    flex: 1; text-align: center;
    background: rgba(255,255,255,.03);
    border: 1px solid rgba(255,255,255,.07);
    border-radius: 12px; padding: .8rem .5rem;
}
.stat-val {
    font-family: 'Syne', sans-serif;
    font-size: 1.5rem; font-weight: 800;
    background: linear-gradient(135deg, #7eb3ff, #a78bfa);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text;
}
.stat-key { font-size: .7rem; color: #4d5e7a; margin-top: .15rem; letter-spacing: .05em; }

/* ── Keyframes ──────────────────────────── */
@keyframes fadeSlideDown {
    from { opacity: 0; transform: translateY(-24px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes fadeSlideUp {
    from { opacity: 0; transform: translateY(20px); }
    to   { opacity: 1; transform: translateY(0); }
}

/* ── Spinner override ───────────────────── */
[data-testid="stSpinner"] > div {
    border-top-color: #4d8aff !important;
}

/* ── Column spacing ─────────────────────── */
[data-testid="column"] { padding: 0 .4rem !important; }
</style>
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# CONFIGURE LLM  (key from original code)
# ─────────────────────────────────────────────
@st.cache_resource
def load_model():
    genai.configure(api_key="AIzaSyCpgYFCQxpy9GjEx8bkt__01iDjxQkcIQY")
    return genai.GenerativeModel("models/gemini-2.0-flash")

model = load_model()

# ─────────────────────────────────────────────
# SESSION STATE
# ─────────────────────────────────────────────
if "history" not in st.session_state:
    st.session_state.history = []   # list of {q, a, langs}
if "total_queries" not in st.session_state:
    st.session_state.total_queries = 0
if "voice_queries" not in st.session_state:
    st.session_state.voice_queries = 0

# ─────────────────────────────────────────────
# HELPERS
# ─────────────────────────────────────────────
LANGUAGES = {
    "🇬🇧 English": "en",
    "🇮🇳 Hindi":   "hi",
    "🇮🇳 Telugu":  "te",
    "🇮🇳 Tamil":   "ta",
    "🇫🇷 French":  "fr",
    "🇩🇪 German":  "de",
    "🇯🇵 Japanese":"ja",
    "🇪🇸 Spanish": "es",
}

def speech_to_text(lang_code: str) -> str | None:
    r = sr.Recognizer()
    r.energy_threshold = 3000
    r.dynamic_energy_threshold = True
    try:
        with sr.Microphone() as source:
            r.adjust_for_ambient_noise(source, duration=.5)
            audio = r.listen(source, timeout=8, phrase_time_limit=20)
        return r.recognize_google(audio, language=lang_code)
    except (sr.UnknownValueError, sr.WaitTimeoutError, sr.RequestError):
        return None

def generate_answer(question: str) -> str:
    try:
        resp = model.generate_content(question)
        return resp.text
    except Exception as e:
        return f"⚠️ Model error: {e}"

def translate_text(text: str, target_lang: str) -> str:
    try:
        return GoogleTranslator(source="auto", target=target_lang).translate(text)
    except Exception:
        return text

def speak(text: str, lang: str):
    try:
        tts = gTTS(text=text, lang=lang, slow=False)
        tmp = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
        tts.save(tmp.name)
        st.audio(tmp.name, format="audio/mp3")
    except Exception as e:
        st.caption(f"TTS unavailable: {e}")

def process_query(question: str, output_lang_keys: list[str], is_voice: bool = False):
    if not question.strip():
        st.warning("Please enter or speak a question first.")
        return

    st.session_state.total_queries += 1
    if is_voice:
        st.session_state.voice_queries += 1

    with st.spinner("Thinking…"):
        answer = generate_answer(question)
    
    # Show answer
    st.markdown("#### 🤖 AI Response")
    st.success(answer)
    speak(answer, "en")

    if output_lang_keys:
        st.markdown("#### 🌍 Translations")
        for lang_key in output_lang_keys:
            code = LANGUAGES[lang_key]
            if code == "en":
                translated = answer
            else:
                with st.spinner(f"Translating to {lang_key}…"):
                    translated = translate_text(answer, code)
            
            st.markdown(f"""
            <div class="trans-card">
                <div class="trans-lang">{lang_key}</div>
                <div class="trans-text">{translated}</div>
            </div>
            """, unsafe_allow_html=True)
            speak(translated, code)

    # Save to history
    st.session_state.history.append({
        "q": question,
        "a": answer[:160] + ("…" if len(answer) > 160 else ""),
        "langs": [k for k in output_lang_keys],
    })

# ─────────────────────────────────────────────
# AMBIENT BLOBS + SHELL OPEN
# ─────────────────────────────────────────────
st.markdown("""
<div class="blob-container">
  <div class="blob blob-1"></div>
  <div class="blob blob-2"></div>
  <div class="blob blob-3"></div>
</div>
<div class="app-shell">
""", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# HEADER
# ─────────────────────────────────────────────
st.markdown("""
<div class="header">
  <div class="header-badge">Powered by Gemini 2.0</div>
  <div class="header-title">LINGUA</div>
  <div class="header-sub">Multilingual AI Voice Assistant · Ask anything, hear it everywhere</div>
</div>
""", unsafe_allow_html=True)

# Stats
st.markdown(f"""
<div class="stats-row">
  <div class="stat-pill">
    <div class="stat-val">{len(LANGUAGES)}</div>
    <div class="stat-key">Languages</div>
  </div>
  <div class="stat-pill">
    <div class="stat-val">{st.session_state.total_queries}</div>
    <div class="stat-key">Queries</div>
  </div>
  <div class="stat-pill">
    <div class="stat-val">{st.session_state.voice_queries}</div>
    <div class="stat-key">Voice Queries</div>
  </div>
  <div class="stat-pill">
    <div class="stat-val">{len(st.session_state.history)}</div>
    <div class="stat-key">In History</div>
  </div>
</div>
""", unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)

# ─────────────────────────────────────────────
# LANGUAGE SETTINGS CARD
# ─────────────────────────────────────────────
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.markdown('<div class="section-label">⚙️ Language Settings</div>', unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    input_lang_key  = st.selectbox("🎤 Voice Input Language", list(LANGUAGES.keys()), index=0)
    input_code      = LANGUAGES[input_lang_key]
with col2:
    output_lang_keys = st.multiselect(
        "🌍 Output / Translation Languages",
        list(LANGUAGES.keys()),
        default=["🇮🇳 Hindi", "🇮🇳 Telugu"],
    )

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# TEXT INPUT CARD
# ─────────────────────────────────────────────
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.markdown('<div class="section-label">📝 Text Query</div>', unsafe_allow_html=True)

question = st.text_input(
    "Ask anything",
    placeholder="e.g. What is quantum entanglement? / मुझे भारत के बारे में बताओ",
    key="text_question",
    label_visibility="collapsed",
)

if st.button("✦ Generate Answer", key="gen_btn"):
    process_query(question, output_lang_keys, is_voice=False)

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# VOICE INPUT CARD
# ─────────────────────────────────────────────
st.markdown('<div class="glass-card">', unsafe_allow_html=True)
st.markdown('<div class="section-label">🎙 Voice Query</div>', unsafe_allow_html=True)

st.markdown(f"""
<p style="color:#6b7a99;font-size:.88rem;margin-bottom:1rem;">
Speak in <strong style="color:#a5b4fc">{input_lang_key}</strong>. 
Make sure your microphone is connected and browser permission is granted.
</p>
""", unsafe_allow_html=True)

if st.button("🎤 Start Listening", key="voice_btn"):
    listen_placeholder = st.empty()
    listen_placeholder.markdown(
        '<p><span class="pulse-ring"></span> <strong>Listening…</strong> Speak now</p>',
        unsafe_allow_html=True,
    )
    spoken = speech_to_text(input_code)
    listen_placeholder.empty()

    if spoken:
        st.markdown(f"""
        <div class="trans-card">
          <div class="trans-lang">You said</div>
          <div class="trans-text">{spoken}</div>
        </div>
        """, unsafe_allow_html=True)
        process_query(spoken, output_lang_keys, is_voice=True)
    else:
        st.error("⚠️ Could not understand. Please check your microphone and try again.")

st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# HISTORY CARD
# ─────────────────────────────────────────────
if st.session_state.history:
    st.markdown('<div class="glass-card">', unsafe_allow_html=True)
    st.markdown('<div class="section-label">🕑 Session History</div>', unsafe_allow_html=True)

    for i, entry in enumerate(reversed(st.session_state.history[-6:]), 1):
        langs_str = ", ".join(entry["langs"]) if entry["langs"] else "—"
        st.markdown(f"""
        <div class="trans-card" style="margin-bottom:.5rem">
          <div class="trans-lang">Q {len(st.session_state.history) - i + 1} · {langs_str}</div>
          <div class="trans-text" style="color:#a0aac0;font-size:.82rem;margin-bottom:.3rem">❓ {entry['q']}</div>
          <div class="trans-text" style="font-size:.85rem">💬 {entry['a']}</div>
        </div>
        """, unsafe_allow_html=True)

    if st.button("🗑 Clear History", key="clear_btn"):
        st.session_state.history = []
        st.session_state.total_queries = 0
        st.session_state.voice_queries = 0
        st.rerun()

    st.markdown('</div>', unsafe_allow_html=True)

# ─────────────────────────────────────────────
# FOOTER
# ─────────────────────────────────────────────
st.markdown("""
<div style="text-align:center;margin-top:3rem;color:#2a3555;font-size:.78rem;letter-spacing:.05em">
  LINGUA · Built with Streamlit &amp; Gemini 2.0 · Speak the world
</div>
</div>
""", unsafe_allow_html=True)    