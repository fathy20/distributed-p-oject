import streamlit as st
import socket
import csv
import io
import os
from datetime import datetime

HOST = "127.0.0.1"
PORT = 5000

# ── Config ──────────────────────────────────────────────
ADMIN_USER     = os.environ.get("ATTEND_ADMIN_USER", "admin")
ADMIN_PASS     = os.environ.get("ATTEND_ADMIN_PASS", "1234")
CAPACITY       = int(os.environ.get("ATTEND_CAPACITY", "40"))

# ── Helpers ─────────────────────────────────────────────
def sanitize(text: str) -> str:
    return text.replace(":", "").replace("\n", "").replace("\r", "").strip()

def send(cmd: str) -> str:
    try:
        s = socket.socket()
        s.settimeout(3)
        s.connect((HOST, PORT))
        s.send((cmd + "\n").encode())
        res = s.recv(4096).decode()
        s.close()
        return res
    except Exception as e:
        return str(e)

def make_csv(names, group, page, ids=None):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["#", "ID", "Name", "Group", "Section", "Date", "Status"])
    date_str = datetime.now().strftime("%Y-%m-%d")
    for i, name in enumerate(names, 1):
        sid = ids[i-1] if ids and i-1 < len(ids) else ""
        w.writerow([i, sid, name, group, page, date_str, "Present"])
    return buf.getvalue().encode()


st.set_page_config(page_title="Attendance System", layout="centered", page_icon="📋")

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Manrope:wght@400;500;600;700;800&display=swap');
html, body, [class*="css"], p, span, div, input, button, label {
    font-family: 'Manrope', sans-serif !important; font-stretch: normal !important;
    -webkit-font-smoothing: antialiased;
}
.stApp {
    background:
        radial-gradient(ellipse 80% 50% at 20% 0%, rgba(6,148,162,0.18) 0%, transparent 60%),
        radial-gradient(ellipse 60% 40% at 85% 10%, rgba(99,102,241,0.14) 0%, transparent 55%),
        radial-gradient(ellipse 50% 60% at 10% 80%, rgba(20,184,166,0.10) 0%, transparent 55%),
        radial-gradient(ellipse 70% 50% at 90% 90%, rgba(139,92,246,0.10) 0%, transparent 55%),
        #080e1a;
    color: #d4dff0; min-height: 100vh;
}
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stSidebar"] { display: none; }
.block-container { padding-top: 2.2rem; padding-bottom: 5rem; max-width: 660px; }

.top-bar { display: flex; align-items: center; justify-content: space-between; margin-bottom: 2rem; }
.logo-text {
    font-size: 1.15rem; font-weight: 800;
    background: linear-gradient(90deg, #2dd4bf, #818cf8);
    -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    background-clip: text; letter-spacing: -0.03em;
}
.live-pill {
    display: flex; align-items: center; gap: 0.4rem;
    background: rgba(52,211,153,0.1); border: 1px solid rgba(52,211,153,0.25);
    border-radius: 20px; padding: 0.22rem 0.7rem;
    font-size: 0.68rem; color: #34d399; font-weight: 700;
    letter-spacing: 0.08em; text-transform: uppercase;
}
.live-pill-dot {
    width: 6px; height: 6px; background: #34d399; border-radius: 50%;
    box-shadow: 0 0 6px #34d399; animation: blink 1.8s ease-in-out infinite;
}
@keyframes blink { 0%,100%{opacity:1;} 50%{opacity:0.3;} }

.hero {
    background: linear-gradient(135deg, #0d2137 0%, #0c1a30 45%, #110c2a 100%);
    border: 1px solid rgba(45,212,191,0.15); border-radius: 18px;
    padding: 1.8rem 2.2rem; margin-bottom: 1.6rem;
    position: relative; overflow: hidden;
}
.hero::before {
    content:''; position:absolute; top:-70px; right:-50px;
    width:220px; height:220px;
    background: radial-gradient(circle,rgba(45,212,191,0.13) 0%,transparent 65%);
    border-radius:50%; pointer-events:none;
}
.hero::after {
    content:''; position:absolute; bottom:-50px; left:-20px;
    width:160px; height:160px;
    background: radial-gradient(circle,rgba(129,140,248,0.1) 0%,transparent 65%);
    border-radius:50%; pointer-events:none;
}
.hero-top { display:flex; justify-content:space-between; align-items:flex-start; }
.hero-eyebrow {
    font-size:0.68rem; font-weight:700; letter-spacing:0.15em;
    text-transform:uppercase; color:#2dd4bf; margin-bottom:0.5rem;
}
.hero-title {
    font-size:1.85rem; font-weight:800; color:#f0f6ff;
    margin:0 0 0.3rem; letter-spacing:-0.04em; line-height:1.2; position:relative; z-index:1;
}
.hero-sub { color:#4a6a85; font-size:0.83rem; font-weight:500; position:relative; z-index:1; line-height:1.5; }
.hero-date {
    background: rgba(45,212,191,0.08); border:1px solid rgba(45,212,191,0.2);
    border-radius:8px; padding:0.35rem 0.75rem;
    font-size:0.72rem; color:#2dd4bf; font-weight:600;
    white-space:nowrap; position:relative; z-index:1;
}

div[data-testid="stButton"] > button {
    background: rgba(13,25,48,0.7) !important; color: #7a9abf !important;
    border: 1px solid #1a2d45 !important; border-radius: 10px !important;
    font-family: 'Manrope', sans-serif !important; font-size: 0.875rem !important;
    font-weight: 600 !important; letter-spacing: -0.01em !important;
    width: 100% !important; padding: 0.62rem 1rem !important;
    transition: all 0.2s ease !important; white-space: nowrap !important;
    display: flex !important; align-items: center !important; justify-content: center !important;
}
div[data-testid="stButton"] > button:hover {
    background: rgba(45,212,191,0.08) !important;
    border-color: rgba(45,212,191,0.35) !important;
    color: #2dd4bf !important; transform: translateY(-1px) !important;
}
div[data-testid="stButton"] > button:active { transform: translateY(0) !important; }

.cta-btn > div[data-testid="stButton"] > button {
    background: linear-gradient(135deg, #0891b2, #6366f1) !important;
    color: #fff !important; border: none !important;
    font-size: 0.88rem !important; font-weight: 700 !important; letter-spacing: 0 !important;
    box-shadow: 0 4px 20px rgba(8,145,178,0.3) !important;
}
.cta-btn > div[data-testid="stButton"] > button:hover {
    opacity:0.9 !important; color:#fff !important;
    box-shadow: 0 6px 26px rgba(8,145,178,0.45) !important;
    transform: translateY(-2px) !important;
}

div[data-testid="stDownloadButton"] > button {
    background: rgba(45,212,191,0.08) !important; color: #2dd4bf !important;
    border: 1px solid rgba(45,212,191,0.3) !important; border-radius: 9px !important;
    font-family: 'Manrope', sans-serif !important; font-size: 0.82rem !important;
    font-weight: 600 !important; padding: 0.5rem 1.1rem !important;
    transition: all 0.2s !important; white-space: nowrap !important;
}
div[data-testid="stDownloadButton"] > button:hover {
    background: rgba(45,212,191,0.15) !important; border-color: #2dd4bf !important;
    box-shadow: 0 0 14px rgba(45,212,191,0.2) !important; transform: translateY(-1px) !important;
}

div[data-testid="stRadio"] > label {
    color:#2a4060 !important; font-size:0.68rem !important;
    font-weight:700 !important; letter-spacing:0.12em !important; text-transform:uppercase !important;
}
div[data-testid="stRadio"] div[role="radiogroup"] { display:flex !important; gap:0.5rem !important; flex-direction:row !important; }
div[data-testid="stRadio"] label[data-baseweb="radio"] {
    background:rgba(10,20,38,0.6); border:1px solid #1a2d45;
    border-radius:8px; padding:0.45rem 1.1rem; cursor:pointer; transition:all 0.18s;
}
div[data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {
    background:rgba(99,102,241,0.12); border-color:rgba(129,140,248,0.5);
}
div[data-testid="stRadio"] label[data-baseweb="radio"] p {
    font-size:0.83rem !important; font-weight:600 !important; color:#c0cfe8; font-stretch:normal !important;
}

div[data-testid="stSelectbox"] > label {
    color:#2a4060 !important; font-size:0.68rem !important;
    font-weight:700 !important; letter-spacing:0.12em !important; text-transform:uppercase !important;
}
div[data-testid="stSelectbox"] > div > div {
    background:rgba(10,20,38,0.7) !important; border:1px solid #1a2d45 !important;
    border-radius:9px !important; color:#c0cfe8 !important; font-size:0.88rem !important;
}
div[data-testid="stSelectbox"] > div > div:focus-within {
    border-color:#2dd4bf !important; box-shadow:0 0 0 2px rgba(45,212,191,0.12) !important;
}

div[data-testid="stTextInput"] > label {
    color:#2a4060 !important; font-size:0.68rem !important;
    font-weight:700 !important; letter-spacing:0.12em !important; text-transform:uppercase !important;
}
div[data-testid="stTextInput"] input {
    background:rgba(6,12,24,0.8) !important; border:1px solid #1a2d45 !important;
    border-radius:9px !important; color:#d4dff0 !important;
    font-family:'Manrope',sans-serif !important; font-size:0.9rem !important;
    font-weight:500 !important; padding:0.65rem 1rem !important; font-stretch:normal !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color:#2dd4bf !important; box-shadow:0 0 0 3px rgba(45,212,191,0.1) !important;
}
div[data-testid="stTextInput"] input::placeholder { color:#1e3550 !important; font-weight:400 !important; }

div[data-testid="stAlert"] {
    border-radius:9px !important; border-left-width:3px !important;
    font-size:0.84rem !important; font-weight:500 !important;
    background:rgba(10,20,38,0.6) !important;
}

.stat-card {
    background: linear-gradient(135deg,rgba(10,25,48,0.9),rgba(12,20,42,0.9));
    border:1px solid rgba(45,212,191,0.18); border-radius:14px;
    padding:1.2rem 1.5rem; display:flex; align-items:center; gap:1.1rem;
    margin-top:1rem; position:relative; overflow:hidden;
}
.stat-card::before {
    content:''; position:absolute; top:-25px; right:-25px; width:90px; height:90px;
    background:radial-gradient(circle,rgba(45,212,191,0.18) 0%,transparent 65%);
    border-radius:50%; pointer-events:none;
}
.stat-icon { font-size:1.6rem; line-height:1; }
.stat-number {
    font-size:2.2rem; font-weight:800; letter-spacing:-0.04em; line-height:1;
    background:linear-gradient(90deg,#2dd4bf,#818cf8);
    -webkit-background-clip:text; -webkit-text-fill-color:transparent; background-clip:text;
}
.stat-label { color:#2a4a60; font-size:0.7rem; font-weight:700; letter-spacing:0.1em; text-transform:uppercase; margin-top:0.18rem; }
.stat-sub { color:#1a3045; font-size:0.72rem; margin-top:0.12rem; font-weight:500; }

.cap-bar-wrap {
    margin-top:0.9rem; background:rgba(10,20,38,0.8); border:1px solid #162030;
    border-radius:12px; padding:0.9rem 1.2rem;
}
.cap-bar-label {
    display:flex; justify-content:space-between; align-items:center;
    font-size:0.7rem; font-weight:700; color:#2a4060;
    letter-spacing:0.08em; text-transform:uppercase; margin-bottom:0.5rem;
}
.cap-bar-track { height:6px; background:#0d1c30; border-radius:3px; overflow:hidden; }
.cap-bar-fill { height:100%; border-radius:3px; transition: width 0.4s ease; }

.search-wrap div[data-testid="stTextInput"] > label { display:none !important; }
.search-wrap div[data-testid="stTextInput"] input {
    border-color: rgba(45,212,191,0.2) !important; font-size:0.85rem !important;
}

.list-header {
    font-size:0.88rem; font-weight:700; color:#c0cfe8;
    letter-spacing:-0.02em; margin:1.5rem 0 0.7rem;
    display:flex; align-items:center; justify-content:space-between;
}
.attendee-item {
    background:rgba(10,20,38,0.55); border:1px solid #162030;
    border-left:3px solid #0891b2; border-radius:9px;
    padding:0.62rem 1rem; margin-bottom:0.38rem;
    display:flex; align-items:center; gap:0.7rem;
    font-size:0.86rem; color:#90aac8; font-weight:500; transition:background 0.15s;
}
.attendee-item:nth-child(3n+1) { border-left-color:#0891b2; }
.attendee-item:nth-child(3n+2) { border-left-color:#818cf8; }
.attendee-item:nth-child(3n+3) { border-left-color:#2dd4bf; }
.attendee-item:hover { background:rgba(13,28,52,0.8); }
.attendee-num { font-size:0.68rem; font-weight:700; color:#1e3550; min-width:16px; text-align:right; }
.attendee-id {
    font-size:0.68rem; font-weight:600; color:#4a6a85;
    background:rgba(10,20,38,0.8); border:1px solid #1a2d45;
    border-radius:4px; padding:0.1rem 0.4rem;
    font-family:'Manrope',monospace;
}

.empty-state {
    color:#2a4060; font-size:0.83rem; text-align:center;
    padding:2.5rem; border:1px dashed #142030;
    border-radius:12px; margin-top:0.5rem; font-weight:500;
}
.empty-icon { font-size:2rem; margin-bottom:0.6rem; opacity:0.4; }

.divider { border:none; border-top:1px solid #0d1c30; margin:1.3rem 0; }

.date-filter-wrap {
    background:rgba(10,20,38,0.6); border:1px solid #1a2d45;
    border-radius:10px; padding:0.8rem 1rem; margin-top:0.8rem;
}
.date-filter-label {
    font-size:0.68rem; font-weight:700; color:#2a4060;
    letter-spacing:0.12em; text-transform:uppercase; margin-bottom:0.4rem;
}
</style>
""", unsafe_allow_html=True)


# ── Session state ────────────────────────────────────────
if "page" not in st.session_state:
    st.session_state.page = "Lectures"

# ── Top bar ─────────────────────────────────────────────
now     = datetime.now()
date_str = now.strftime("%a, %d %b %Y")
time_str = now.strftime("%H:%M")

st.markdown("""
<div class="top-bar">
    <div class="logo-text">AttendTrack</div>
    <div class="live-pill"><div class="live-pill-dot"></div>Live</div>
</div>
""", unsafe_allow_html=True)

st.markdown(f"""
<div class="hero">
    <div class="hero-top">
        <div>
            <div class="hero-eyebrow">📋 University Attendance</div>
            <div class="hero-title">Mark Your Attendance</div>
            <div class="hero-sub">Select your section, pick your group, and sign in below.</div>
        </div>
        <div class="hero-date">📅 {date_str}<br><span style="color:#4a6a85">🕐 {time_str}</span></div>
    </div>
</div>
""", unsafe_allow_html=True)

col_l, col_t = st.columns(2)
with col_l:
    if st.button("📖  Lectures", use_container_width=True):
        st.session_state.page = "Lectures"
        st.rerun()
with col_t:
    if st.button("🧑‍💻  Tutorials", use_container_width=True):
        st.session_state.page = "Tutorials"
        st.rerun()

lec_c = "#2dd4bf" if st.session_state.page == "Lectures" else "transparent"
tut_c = "#818cf8" if st.session_state.page == "Tutorials" else "transparent"
st.markdown(f"""
<div style="display:flex;gap:0.75rem;margin-top:-0.45rem;margin-bottom:1.5rem;">
    <div style="flex:1;height:2px;background:{lec_c};border-radius:2px;"></div>
    <div style="flex:1;height:2px;background:{tut_c};border-radius:2px;"></div>
</div>
""", unsafe_allow_html=True)

page = st.session_state.page

col1, col2 = st.columns([1.1, 1])
with col1:
    mode = st.radio("Mode", ["Student", "Admin"])
with col2:
    if page == "Lectures":
        group = st.selectbox("Group", ["L1", "L2"])
    else:
        group = st.selectbox("Group", ["T1-1", "T1-2", "T2-1", "T2-2"])

st.markdown("<hr class='divider'>", unsafe_allow_html=True)


# ════════════════════════════════════════════════════════
# STUDENT MODE
# ════════════════════════════════════════════════════════
if mode == "Student":
    col_id, col_name = st.columns([1, 2])
    with col_id:
        student_id = st.text_input("Student ID", placeholder="e.g. 2023001")
    with col_name:
        name_raw = st.text_input("Full Name", placeholder="e.g. Ahmed Samy")

    name = sanitize(name_raw)
    sid = sanitize(student_id)
    st.write("")

    st.markdown('<div class="cta-btn">', unsafe_allow_html=True)
    clicked = st.button("✅  Mark My Attendance", use_container_width=True)
    st.markdown('</div>', unsafe_allow_html=True)

    if clicked:
        if not sid:
            st.warning("⚠️  Please enter your Student ID first.")
        elif not name:
            st.warning("⚠️  Please enter your name first.")
        else:
            res = send(f"MARK:{group}:{sid}:{name}")
            if "SUCCESS" in res:
                st.success("🎉  Attendance recorded successfully!")
            elif "DUPLICATE" in res:
                st.warning("⚠️  Already marked for this session.")
            else:
                st.error("❌  Could not reach the server.")

    res = send(f"GET:{group}")
    if "SUCCESS" in res:
        count     = int(res.split(":")[1])
        pct       = min(count / CAPACITY * 100, 100)
        remaining = max(CAPACITY - count, 0)

        if pct >= 95:
            bar_color = "#ef4444"
            cap_msg   = "🔴 Almost full"
        elif pct >= 75:
            bar_color = "#f59e0b"
            cap_msg   = "🟡 Filling up"
        else:
            bar_color = "#2dd4bf"
            cap_msg   = f"🟢 {remaining} seats remaining"

        st.markdown(f"""
        <div class="stat-card">
            <div class="stat-icon">👥</div>
            <div style="flex:1">
                <div class="stat-number">{count}</div>
                <div class="stat-label">Total Attendees</div>
                <div class="stat-sub">{group} · Today</div>
            </div>
        </div>
        <div class="cap-bar-wrap">
            <div class="cap-bar-label">
                <span>Capacity</span>
                <span>{cap_msg} &nbsp;·&nbsp; {count}/{CAPACITY}</span>
            </div>
            <div class="cap-bar-track">
                <div class="cap-bar-fill" style="width:{pct:.1f}%;background:{bar_color};"></div>
            </div>
        </div>
        """, unsafe_allow_html=True)

        if pct >= 95:
            st.warning(f"⚠️  This group is almost at capacity ({count}/{CAPACITY}).")


# ════════════════════════════════════════════════════════
# ADMIN MODE
# ════════════════════════════════════════════════════════
if mode == "Admin":
    col_u, col_p = st.columns(2)
    with col_u:
        username = st.text_input("Username", placeholder="admin")
    with col_p:
        password = st.text_input("Password", type="password", placeholder="••••••")

    if username == ADMIN_USER and password == ADMIN_PASS:
        st.success("✅  Admin access granted.")
        st.markdown("<hr class='divider'>", unsafe_allow_html=True)

        # ── Date Filter with proper session state ──
        if "admin_date" not in st.session_state:
            st.session_state.admin_date = datetime.now().date()

        st.markdown('<div class="date-filter-wrap">', unsafe_allow_html=True)
        st.markdown('<div class="date-filter-label">📅 Filter by Date</div>', unsafe_allow_html=True)

        col_date, col_clear = st.columns([3, 1])
        with col_date:
            selected_date = st.date_input(
                "Select date", 
                value=st.session_state.admin_date,
                key="admin_date_picker",
                label_visibility="collapsed"
            )
        with col_clear:
            if st.button("🔄 Today", use_container_width=True, key="reset_date_btn"):
                st.session_state.admin_date = datetime.now().date()
                st.rerun()

        st.session_state.admin_date = selected_date
        st.markdown('</div>', unsafe_allow_html=True)

        date_str_filter = selected_date.strftime("%Y-%m-%d")

        res = send(f"ADMIN:{group}:{date_str_filter}")

        # Debug: show raw response (remove in production)
        # st.code(f"Raw response: {res}")

        if "LIST:" in res:
            data_part = res[5:]  # Remove "LIST:" prefix

            names = []
            ids = []

            if not data_part or data_part.strip() == "":
                names = []
                ids = []
            elif "|" in data_part:
                entries = [e.strip() for e in data_part.split(",") if e.strip()]
                for entry in entries:
                    if "|" in entry:
                        parts = entry.split("|", 1)
                        names.append(parts[0].strip())
                        ids.append(parts[1].strip())
                    else:
                        names.append(entry.strip())
                        ids.append("")
            else:
                names = [n.strip() for n in data_part.split(",") if n.strip()]
                ids = [""] * len(names)

            pct = min(len(names) / CAPACITY * 100, 100) if names else 0

            if pct >= 95:
                bar_color = "#ef4444"
            elif pct >= 75:
                bar_color = "#f59e0b"
            else:
                bar_color = "#2dd4bf"

            st.markdown(f"""
            <div class="stat-card">
                <div class="stat-icon">📊</div>
                <div style="flex:1">
                    <div class="stat-number">{len(names)}</div>
                    <div class="stat-label">Attendees on {date_str_filter}</div>
                    <div class="stat-sub">{group} · {page}</div>
                </div>
            </div>
            <div class="cap-bar-wrap">
                <div class="cap-bar-label">
                    <span>Capacity</span>
                    <span>{len(names)}/{CAPACITY}</span>
                </div>
                <div class="cap-bar-track">
                    <div class="cap-bar-fill" style="width:{pct:.1f}%;background:{bar_color};"></div>
                </div>
            </div>
            """, unsafe_allow_html=True)

            st.markdown("<div style='margin-top:0.9rem'>", unsafe_allow_html=True)
            csv_bytes = make_csv(names, group, page, ids)
            fname = f"attendance_{group}_{date_str_filter}.csv"
            st.download_button(
                label=f"⬇️  Export CSV — {group} ({date_str_filter})",
                data=csv_bytes,
                file_name=fname,
                mime="text/csv",
                use_container_width=True,
            )
            st.markdown("</div>", unsafe_allow_html=True)

            st.markdown("<div style='margin-top:1rem'>", unsafe_allow_html=True)
            st.markdown("<div class='search-wrap'>", unsafe_allow_html=True)
            search = st.text_input("search", placeholder="🔍  Search by name or ID…", label_visibility="collapsed")
            st.markdown("</div></div>", unsafe_allow_html=True)

            filtered_indices = []
            if search:
                search_lower = search.lower()
                for i, (n, sid) in enumerate(zip(names, ids)):
                    if search_lower in n.lower() or search_lower in sid.lower():
                        filtered_indices.append(i)
            else:
                filtered_indices = list(range(len(names)))

            count_label = f"{len(filtered_indices)} of {len(names)}" if search else str(len(names))
            st.markdown(
                f"<div class='list-header'>"
                f"Attendance List"
                f"<span style='color:#1e3550;font-size:0.75rem;font-weight:600'>{count_label} students</span>"
                f"</div>",
                unsafe_allow_html=True
            )

            if filtered_indices:
                items_html = ""
                for idx in filtered_indices:
                    n = names[idx]
                    sid = ids[idx] if idx < len(ids) else ""
                    id_tag = f'<span class="attendee-id">{sid}</span>' if sid else ""
                    items_html += (
                        f'<div class="attendee-item">'
                        f'<span class="attendee-num">{idx+1}</span>'
                        f'{id_tag}'
                        f'<span>{n}</span>'
                        f'</div>'
                    )
                st.markdown(items_html, unsafe_allow_html=True)

            elif search:
                st.markdown(
                    f"<div class='empty-state'>"
                    f"<div class='empty-icon'>🔍</div>"
                    f"No results for <strong>{search}</strong>"
                    f"</div>",
                    unsafe_allow_html=True
                )
            else:
                st.markdown(
                    "<div class='empty-state'>"
                    "<div class='empty-icon'>📭</div>"
                    f"No attendance recorded for {group} on {date_str_filter}."
                    "</div>",
                    unsafe_allow_html=True
                )
        elif "ERROR" in res:
            st.error("❌  Could not reach the server.")
        else:
            st.markdown(
                "<div class='empty-state'>"
                "<div class='empty-icon'>📭</div>"
                f"No attendance recorded for {group} on {date_str_filter}."
                "</div>",
                unsafe_allow_html=True
            )

    elif username or password:
        st.error("❌  Invalid credentials.")