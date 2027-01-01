import re
import time
import streamlit as st
from agents import build_reader_agent, build_search_agent, writer_chain, critic_chain

st.set_page_config(page_title="Research Studio", page_icon="🚀", layout="wide")

BASE = "https://raw.githubusercontent.com/microsoft/fluentui-emoji/main/assets/"


def emoji(path, size=64, cls=""):
    return f'<img class="{cls}" src="{BASE}{path}.png" width="{size}" height="{size}" alt="">'


ROCKET = "Rocket/3D/rocket_3d"
ROBOT = "Robot/3D/robot_3d"
BULB = "Light%20bulb/3D/light_bulb_3d"
TROPHY = "Trophy/3D/trophy_3d"

AGENTS = [
    ("Magnifying%20glass%20tilted%20left/3D/magnifying_glass_tilted_left_3d", "Scout", "Searches the web", "#5b8cff"),
    ("Open%20book/3D/open_book_3d", "Reader", "Reads the best source", "#14b89a"),
    ("Memo/3D/memo_3d", "Writer", "Drafts the report", "#f59e0b"),
    ("Balance%20scale/3D/balance_scale_3d", "Critic", "Scores the work", "#ec4899"),
]

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@400;600;800&display=swap');

.stApp {
    background:
        radial-gradient(600px 420px at 8% 5%, #d9ccff 0%, transparent 70%),
        radial-gradient(600px 420px at 95% 12%, #bff0ff 0%, transparent 70%),
        radial-gradient(700px 500px at 50% 100%, #ffd6e7 0%, transparent 70%),
        #f7f8ff;
    color: #1c1b3a;
}
.stApp, .stApp p, .stApp li, .stApp input, .stApp button, .stApp h1 { font-family: 'Outfit', sans-serif; }
header[data-testid="stHeader"] { background: transparent; }
.block-container { max-width: 1060px; padding-top: 3rem; }

.hero { text-align: center; margin-bottom: 1.5rem; }
.hero h1 { font-size: clamp(2.5rem, 7vw, 4.6rem); font-weight: 800; color: #1c1b3a; line-height: 1.05; }
.hero p { color: #63618a; font-size: 1.15rem; }
.float { animation: float 3.5s ease-in-out infinite; filter: drop-shadow(0 18px 16px rgba(70,50,160,.28)); }
@keyframes float { 50% { transform: translateY(-12px) rotate(6deg); } }

.stTextInput input { background: #fff; color: #1c1b3a; font-size: 1.1rem; padding: 1rem 1.2rem; }
.stButton button, .stDownloadButton button {
    width: 100%; border-radius: 999px; background: #fff; color: #1c1b3a;
    border: 1px solid #e3e0fb; box-shadow: 0 6px 16px rgba(70,50,160,.08); transition: transform .2s, box-shadow .2s;
}
.stButton button:hover, .stDownloadButton button:hover {
    transform: translateY(-3px); box-shadow: 0 12px 26px rgba(109,77,255,.22); color: #6d4dff; border-color: #6d4dff;
}
.stButton button[kind="primary"] {
    background: linear-gradient(100deg, #6d4dff, #ec4899); border: 0; color: #fff; padding: .8rem;
}
.stButton button[kind="primary"]:hover { color: #fff; }
.stButton button[kind="primary"] p { font-weight: 800; font-size: 1.1rem; }

.team { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 2rem 0; }
.card {
    text-align: center; padding: 1.4rem .7rem; border-radius: 26px;
    background: rgba(255,255,255,.75); backdrop-filter: blur(14px);
    border: 2px solid #fff; box-shadow: 0 14px 34px rgba(70,50,160,.10);
    transition: transform .25s, box-shadow .25s;
}
.card:hover { transform: translateY(-8px) rotate(-1deg); box-shadow: 0 24px 44px rgba(70,50,160,.18); }
.card img { filter: drop-shadow(0 12px 10px rgba(40,30,100,.22)); transition: transform .25s; }
.card:hover img { transform: scale(1.18) rotate(-7deg); }
.card b { display: block; font-size: 1.2rem; margin-top: .6rem; color: #1c1b3a; }
.card small { color: #63618a; }
.card.active { border-color: var(--c); box-shadow: 0 0 0 6px color-mix(in srgb, var(--c) 22%, transparent); }
.card.active img { animation: float 1.2s ease-in-out infinite; }
.card.done { border-color: var(--c); background: color-mix(in srgb, var(--c) 13%, white); }
.card.failed { border-color: #e5484d; background: #fff0f0; }

.verdict {
    display: flex; align-items: center; justify-content: center; gap: 2rem; flex-wrap: wrap;
    background: #fff; border-radius: 30px; padding: 1.6rem; margin: 1rem 0 1.5rem;
    box-shadow: 0 18px 44px rgba(70,50,160,.14);
}
.ring {
    width: 130px; height: 130px; border-radius: 50%; display: grid; place-items: center;
    background: radial-gradient(closest-side, #fff 76%, transparent 78%),
                conic-gradient(#6d4dff, #ec4899 var(--p), #eceafb var(--p));
    font-size: 2rem; font-weight: 800;
}
.stTabs [data-baseweb="tab"] { padding: .6rem 1.2rem; }

@media (max-width: 700px) { .team { grid-template-columns: repeat(2, 1fr); } }
@media (prefers-reduced-motion: reduce) { .float, .card.active img { animation: none; } }
</style>
""", unsafe_allow_html=True)


def draw_team(slot, done=0, active=None, failed=None):
    cards = ""
    for i, (path, name, job, color) in enumerate(AGENTS):
        cls, status = "", job
        if i < done:
            cls, status = "done", "Finished"
        elif i == active:
            cls, status = "active", "Working now..."
        elif i == failed:
            cls, status = "failed", "Stopped here"
        cards += (f'<div class="card {cls}" style="--c:{color}">{emoji(path, 76)}'
                  f'<b>{name}</b><small>{status}</small></div>')
    slot.markdown(f'<div class="team">{cards}</div>', unsafe_allow_html=True)


def run_research(topic, team, progress):
    state, step, start = {}, 0, time.time()

    def move(i, text):
        nonlocal step
        step = i
        draw_team(team, done=i, active=i)
        progress.progress(i * 25 + 5, text=text)

    try:
        move(0, "Scout is exploring the web")
        out = build_search_agent().invoke({"messages": [
            ("user", f"Find recent, reliable and detailed information about: {topic}")]})
        state["search"] = out["messages"][-1].content

        move(1, "Reader is studying the best source")
        out = build_reader_agent().invoke({"messages": [
            ("user", f"Based on the following search results about '{topic}', "
                     f"pick the most relevant URL and scrape it for deeper content.\n\n"
                     f"Search Results:\n{state['search'][:2000]}")]})
        state["scraped"] = out["messages"][-1].content

        move(2, "Writer is drafting your report")
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": f"SEARCH RESULTS:\n{state['search']}\n\nSCRAPED CONTENT:\n{state['scraped']}"})

        move(3, "Critic is reviewing every detail")
        state["feedback"] = critic_chain.invoke({"report": state["report"]})

        draw_team(team, done=4)
        progress.progress(100, text=f"Done in {time.time() - start:.0f} seconds")
        return state
    except Exception as e:
        draw_team(team, done=step, failed=step)
        progress.empty()
        st.error(f"{AGENTS[step][1]} could not finish. Check your API keys or rate limit. Details: {e}")
        return None


def pick(text):
    st.session_state["topic"] = text


st.markdown(f"""
<div class="hero">
    {emoji(ROCKET, 110, "float")}
    <h1>Research Studio</h1>
    <p>Your own team of four AI researchers. Give them a topic and watch them work.</p>
</div>
""", unsafe_allow_html=True)

topic = st.text_input("Topic", key="topic", placeholder="What do you want to explore today?",
                      label_visibility="collapsed")

examples = ["AI agents in healthcare", "Future of solar energy", "Quantum computing basics"]
for col, example in zip(st.columns(3), examples):
    col.button(example, on_click=pick, args=(example,))

go = st.button("Start research", type="primary")

team = st.empty()
progress = st.empty()

if go and topic.strip():
    st.session_state.pop("result", None)
    result = run_research(topic.strip(), team, progress)
    if result:
        st.session_state["result"] = result
        st.session_state["celebrate"] = True
else:
    if go:
        st.warning("Type a topic or pick an example first.")
    draw_team(team, done=4 if "result" in st.session_state else 0)

if "result" in st.session_state:
    r = st.session_state["result"]
    found = re.search(r"Score\W*(\d+(?:\.\d+)?)\s*/\s*10", r["feedback"])
    call = re.search(r"Final Recommendation\W*(APPROVE|REVISE|REJECT)", r["feedback"], re.I)
    score = float(found.group(1)) if found else 0
    verdict = call.group(1).title() if call else "See review"
    icon = TROPHY if verdict == "Approve" else BULB

    st.markdown(
        f'<div class="verdict"><div class="ring" style="--p:{score * 10}%">'
        f'{f"{score:g}" if found else "?"}</div>{emoji(icon, 90, "float")}'
        f'<div><h3>Critic says: {verdict}</h3>Score out of 10. Open the Review tab for details.</div></div>',
        unsafe_allow_html=True)

    if st.session_state.pop("celebrate", False) and verdict == "Approve":
        st.balloons()

    report, review, search, scraped = st.tabs(["📄 Report", "⚖️ Review", "🔎 Search notes", "📖 Source text"])
    with report:
        st.markdown(r["report"])
        st.download_button("Download report", r["report"], "research_report.md", "text/markdown")
    with review:
        st.markdown(r["feedback"])
    with search:
        st.markdown(r["search"])
    with scraped:
        st.text_area("Source text", r["scraped"], height=400, label_visibility="collapsed")