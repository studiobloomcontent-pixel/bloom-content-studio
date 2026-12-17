import streamlit as st
import pandas as pd
from supabase import create_client
from datetime import date
from uuid import uuid4

# =========================================================
# PAGE CONFIG & VISUAL THEME
# =========================================================
st.set_page_config(
    page_title="Bloom Content Studio",
    page_icon="B",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Playfair+Display:wght@600;700&display=swap');

:root {
    --bloom-lilac: #B9A6D1;
    --bloom-lilac-deep: #806A9A;
    --bloom-lilac-soft: #F1ECF6;
    --bloom-lilac-wash: #F7F5F9;
    --bloom-cream: #FAF9F6;
    --bloom-white: #FFFFFF;
    --bloom-plum: #39333F;
    --bloom-muted: #918A98;
    --bloom-line: #ECE7F0;
    --bloom-shadow: 0 4px 18px rgba(55, 40, 70, .045);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--bloom-plum);
}
.stApp { background: var(--bloom-cream); color: var(--bloom-plum); }
.block-container { max-width: 1480px; padding-top: 2.1rem; padding-bottom: 3.2rem; }
h1, h2, h3, h4 { color: var(--bloom-plum) !important; letter-spacing: -.025em; }
h1 { font-family: 'Playfair Display', Georgia, serif !important; font-size: 2.35rem !important; font-weight: 700 !important; line-height: 1.18 !important; }
h2 { font-size: 1.45rem !important; font-weight: 700 !important; }
h3, h4 { font-weight: 700 !important; }
p, label, .stMarkdown, .stCaption { color: var(--bloom-plum); }
.stCaption, [data-testid="stCaptionContainer"] { color: var(--bloom-muted) !important; }
hr, [data-testid="stDivider"] { border-color: var(--bloom-line) !important; }

/* Sidebar: clean white editorial layout */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--bloom-line);
}
[data-testid="stSidebar"] > div:first-child { padding-top: 1.45rem; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color: var(--bloom-plum); }
.brand-mark {
    color: var(--bloom-plum);
    font-family: 'Playfair Display', Georgia, serif;
    font-size: 2rem;
    font-weight: 700;
    letter-spacing: -.055em;
    line-height: 1.1;
    margin: 0;
}
.brand-sub {
    color: var(--bloom-lilac-deep);
    font-size: .66rem;
    font-weight: 700;
    letter-spacing: .2em;
    text-transform: uppercase;
    margin: .25rem 0 1.25rem;
}
.section-label {
    color: #93899B;
    font-size: .64rem;
    font-weight: 700;
    letter-spacing: .15em;
    text-transform: uppercase;
    margin: 1.15rem 0 .42rem;
    padding-left: .35rem;
}
.sidebar-workspace-label {
    color: var(--bloom-muted);
    font-size: .72rem;
    font-weight: 600;
    margin: .15rem 0 .35rem;
}
/* Flat menu rows; no pill or capsule shapes */
[data-testid="stSidebar"] .stButton { margin: 0; }
[data-testid="stSidebar"] .stButton > button {
    width: 100%;
    min-height: 2.42rem;
    text-align: left;
    justify-content: flex-start;
    padding: .48rem .72rem;
    margin: .04rem 0;
    border: 1px solid transparent;
    border-radius: 6px;
    background: transparent;
    color: #625A69;
    box-shadow: none;
    transform: none;
    font-size: .86rem;
    font-weight: 500;
}
[data-testid="stSidebar"] .stButton > button:hover {
    background: #F8F6FA;
    border-color: transparent;
    color: var(--bloom-lilac-deep);
    transform: none;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
    background: #F1ECF6;
    color: #72568D;
    border-color: transparent;
    border-left: 3px solid var(--bloom-lilac-deep);
    padding-left: calc(.72rem - 2px);
    font-weight: 700;
}
[data-testid="stSidebar"] [data-testid="stSelectbox"] label { color: var(--bloom-muted); }
[data-testid="stSidebar"] [data-testid="stSelectbox"] div[data-baseweb="select"] > div {
    background: #FAF9FC !important;
    border: 1px solid #E9E3EE !important;
    border-radius: 8px !important;
}
.small-note { color: var(--bloom-muted); font-size: .8rem; line-height: 1.55; }
.sidebar-footer { padding-top: .25rem; }

/* Page heading */
.page-eyebrow { color: var(--bloom-lilac-deep); font-size: .68rem; font-weight: 700; letter-spacing: .17em; text-transform: uppercase; margin-bottom: .35rem; }
.page-caption { color: var(--bloom-muted); font-size: .92rem; margin-top: -.55rem; margin-bottom: 1.65rem; }

/* Metric cards */
[data-testid="stMetric"] {
    background: var(--bloom-white);
    border: 1px solid var(--bloom-line);
    border-radius: 15px;
    padding: 1rem 1.05rem;
    box-shadow: var(--bloom-shadow);
    min-height: 112px;
}
[data-testid="stMetricLabel"] { color: var(--bloom-muted) !important; font-size: .78rem !important; font-weight: 600 !important; }
[data-testid="stMetricValue"] { color: var(--bloom-plum) !important; font-size: 1.65rem !important; font-weight: 700 !important; }
[data-testid="stMetricDelta"] { font-size: .76rem !important; }

/* Forms, inputs and selectors */
div[data-testid="stForm"] {
    background: var(--bloom-white);
    border: 1px solid var(--bloom-line);
    border-radius: 17px;
    padding: 1.25rem 1.35rem;
    box-shadow: var(--bloom-shadow);
}
[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTextArea"] textarea,
div[data-baseweb="select"] > div {
    background: var(--bloom-white) !important;
    border-color: #DDD5E5 !important;
    border-radius: 9px !important;
    color: var(--bloom-plum) !important;
}
[data-testid="stTextInput"] input:focus,
[data-testid="stNumberInput"] input:focus,
[data-testid="stTextArea"] textarea:focus {
    border-color: var(--bloom-lilac-deep) !important;
    box-shadow: 0 0 0 1px var(--bloom-lilac-deep) !important;
}
[data-testid="stWidgetLabel"] p, [data-testid="stWidgetLabel"] label { color: var(--bloom-plum) !important; font-weight: 600 !important; font-size: .86rem !important; }

/* Main buttons */
.stButton > button, .stFormSubmitButton > button {
    background: var(--bloom-lilac-deep);
    border: 1px solid var(--bloom-lilac-deep);
    border-radius: 10px;
    color: var(--bloom-white);
    font-weight: 600;
    min-height: 2.55rem;
    padding: .5rem 1rem;
    transition: background .15s ease, border-color .15s ease, transform .15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    background: #6F5A88;
    border-color: #6F5A88;
    color: var(--bloom-white);
    transform: translateY(-1px);
}
.stButton > button:focus, .stFormSubmitButton > button:focus { box-shadow: 0 0 0 2px var(--bloom-lilac-soft), 0 0 0 4px var(--bloom-lilac-deep); }
.stDownloadButton > button { background: var(--bloom-lilac-wash); border: 1px solid #DCD2E7; border-radius: 10px; color: var(--bloom-plum); font-weight: 600; }
.stDownloadButton > button:hover { background: var(--bloom-lilac-soft); border-color: var(--bloom-lilac); color: var(--bloom-plum); }

/* Data, charts and feedback */
[data-testid="stDataFrame"], [data-testid="stTable"] { border: 1px solid var(--bloom-line); border-radius: 12px; overflow: hidden; background: var(--bloom-white); }
[data-testid="stAlert"] { border-radius: 12px; border: 1px solid var(--bloom-line); }
[data-testid="stAlert"] p { color: var(--bloom-plum); }
[data-testid="stChart"] { background: var(--bloom-white); border: 1px solid var(--bloom-line); border-radius: 14px; padding: .55rem; }
[data-testid="stExpander"] { border: 1px solid var(--bloom-line); border-radius: 12px; background: var(--bloom-white); }

/* Login */
.login-wrap {
    max-width: 520px;
    margin: 7vh auto 0;
    background: var(--bloom-white);
    border: 1px solid var(--bloom-line);
    border-radius: 22px;
    padding: 2.2rem 2.4rem 1.7rem;
    box-shadow: 0 12px 35px rgba(65,53,78,.07);
}
.login-wrap h2 { font-family: 'Playfair Display', Georgia, serif !important; font-size: 1.8rem !important; margin-top: 1.35rem; }
.login-wrap p { color: var(--bloom-muted) !important; line-height: 1.6; }
.placeholder-card {
    background: #FFFFFF;
    border: 1px solid var(--bloom-line);
    border-radius: 16px;
    padding: 1.5rem;
    box-shadow: var(--bloom-shadow);
    margin-top: .8rem;
}
.placeholder-icon { font-size: 1.7rem; margin-bottom: .5rem; }
.placeholder-title { font-weight: 700; font-size: 1.05rem; color: var(--bloom-plum); margin-bottom: .35rem; }
.placeholder-copy { color: var(--bloom-muted); font-size: .9rem; line-height: 1.6; }

@media (max-width: 768px) {
    .block-container { padding-top: 1.25rem; }
    h1 { font-size: 1.9rem !important; }
    .login-wrap { margin: 3vh auto 0; padding: 1.6rem; }
}
</style>
""", unsafe_allow_html=True)


# =========================================================
# SUPABASE CONNECTION
# =========================================================
@st.cache_resource
def get_supabase():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)

try:
    supabase = get_supabase()
except Exception:
    st.error("Koneksi aplikasi belum siap. Periksa konfigurasi Secrets di Streamlit Cloud.")
    st.stop()


# =========================================================
# AUTHENTICATION
# =========================================================
if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.user:
    st.markdown("""
    <div class="login-wrap">
      <div class="brand-mark">bloom.</div>
      <div class="brand-sub">CONTENT STUDIO</div>
      <h2 style="margin-top:1.3rem;">Welcome back</h2>
      <p style="color:#81798A;">Masuk untuk mengelola ide, konten, dan performa media sosialmu.</p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary", use_container_width=True)

    if submitted:
        try:
            result = supabase.auth.sign_in_with_password({"email": email, "password": password})
            st.session_state.user = result.user
            st.rerun()
        except Exception:
            st.error("Login gagal. Periksa email dan password.")
    st.stop()


# =========================================================
# WORKSPACE
# =========================================================
try:
    workspace_result = (
        supabase.table("workspace")
        .select("id, name, business_type, description")
        .execute()
    )
    workspaces = workspace_result.data or []
    if not workspaces:
        st.error("Belum ada workspace.")
        st.stop()
    workspace_options = {item["name"]: item["id"] for item in workspaces}
except Exception as e:
    st.error(f"Gagal memuat workspace: {e}")
    st.stop()


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================
NAV_GROUPS = [
    ("OVERVIEW", [("Dashboard", "◫", "Dashboard")]),
    ("CONTENT WORKSPACE", [
        ("Content Ideas", "✧", "Content Ideas"),
        ("Content Planner", "▤", "Content Planner"),
        ("Content Calendar", "▦", "Content Calendar"),
        ("Tambah Konten", "+", "Tambah Konten"),
    ]),
    ("ANALYTICS", [
        ("Performance Analytics", "↗", "Performance Analytics"),
        ("AI Content Analyst", "✳", "Analisis AI"),
        ("Top Performing Content", "★", "Top Performing Content"),
    ]),
    ("MANAGEMENT", [
        ("Database Konten", "▣", "Database Konten"),
        ("Content Goals", "◎", "Content Goals"),
        ("Pengaturan", "⚙", "Pengaturan"),
    ]),
]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"


def navigate_to(page_name):
    st.session_state.active_page = page_name

with st.sidebar:
    st.markdown('<div class="brand-mark">bloom.</div>', unsafe_allow_html=True)
    st.markdown('<div class="brand-sub">CONTENT STUDIO</div>', unsafe_allow_html=True)

    st.markdown('<div class="sidebar-workspace-label">WORKSPACE</div>', unsafe_allow_html=True)
    selected_workspace_name = st.selectbox(
        "Pilih workspace",
        list(workspace_options.keys()),
        label_visibility="collapsed"
    )
    active_workspace_id = workspace_options[selected_workspace_name]

    for group_title, items in NAV_GROUPS:
        st.markdown(f'<div class="section-label">{group_title}</div>', unsafe_allow_html=True)
        for visible_label, icon, page_key in items:
            is_active = st.session_state.active_page == page_key
            st.button(
                f"{icon}   {visible_label}",
                key=f"nav_{page_key}",
                type="primary" if is_active else "secondary",
                use_container_width=True,
                on_click=navigate_to,
                args=(page_key,)
            )

    page = st.session_state.active_page
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("---")
    st.markdown(
        f"<div class='small-note sidebar-footer'>Workspace aktif<br><b>{selected_workspace_name}</b></div>",
        unsafe_allow_html=True
    )
    if st.button("↪  Logout", key="logout_button", use_container_width=True):
        try:
            supabase.auth.sign_out()
        finally:
            st.session_state.user = None
            st.rerun()


# =========================================================
# DATA OPERATIONS
# =========================================================
def load_data():
    result = (
        supabase.table("content")
        .select("*")
        .eq("workspace_id", active_workspace_id)
        .order("publish_date", desc=True)
        .execute()
    )
    return pd.DataFrame(result.data or [])


def add_content(values):
    values["content_id"] = str(uuid4())
    values["workspace_id"] = active_workspace_id
    supabase.table("content").insert(values).execute()


def delete_content(content_id):
    supabase.table("content").delete().eq("id", content_id).eq(
        "workspace_id", active_workspace_id
    ).execute()


# =========================================================
# GOOGLE SHEETS SYNC
# =========================================================
def sync_workspace_to_sheets(workspace_id):
    import requests

    sheets_url = st.secrets["google_sheets"]["url"]
    sheets_token = st.secrets["google_sheets"]["token"]

    response = (
        supabase.table("content")
        .select("*")
        .eq("workspace_id", workspace_id)
        .execute()
    )
    rows = response.data or []
    success = 0
    errors = []

    for row in rows:
        if not row.get("content_id"):
            errors.append(f"ID kosong: {row.get('title', 'Tanpa judul')}")
            continue

        payload = {
            "token": sheets_token,
            "action": "upsert",
            "content_id": row["content_id"],
            "workspace_id": row["workspace_id"],
            "date": str(row.get("publish_date") or ""),
            "title": row.get("title") or "",
            "platform": row.get("platform") or "",
            "pillar": row.get("pillar") or "",
            "objective": row.get("objective") or "",
            "format": row.get("format") or "",
            "description": row.get("description") or "",
            "views": row.get("views") or 0,
            "reach": row.get("reach") or 0,
            "likes": row.get("likes") or 0,
            "comments": row.get("comments") or 0,
            "shares": row.get("shares") or 0,
            "saves": row.get("saves") or 0,
            "avg_watch_seconds": row.get("avg_watch_seconds") or 0,
            "video_duration_seconds": row.get("video_duration_seconds") or 0,
            "profile_visits": row.get("profile_visits") or 0,
            "link_clicks": row.get("link_clicks") or 0,
            "inquiries": row.get("inquiries") or 0,
            "attributed_orders": row.get("attributed_orders") or 0,
            "attributed_revenue": row.get("attributed_revenue") or 0,
            "sales_evidence": row.get("sales_evidence") or "",
            "production_cost": row.get("production_cost") or 0,
        }

        try:
            result = requests.post(sheets_url, json=payload, timeout=30).json()
            if result.get("status") == "success":
                success += 1
            else:
                errors.append(f"{row.get('title')}: {result.get('message', 'Gagal')}")
        except Exception as error:
            errors.append(f"{row.get('title')}: {error}")

    return {"total": len(rows), "success": success, "errors": errors}


# =========================================================
# METRICS & RULE-BASED ANALYSIS
# =========================================================
def safe_divide(a, b):
    return (a / b * 100) if b and b > 0 else 0.0


def add_metrics(data):
    data = data.copy()
    numeric_cols = [
        "views", "reach", "likes", "comments", "shares", "saves",
        "avg_watch_seconds", "video_duration_seconds", "profile_visits",
        "link_clicks", "inquiries", "attributed_orders",
        "attributed_revenue", "production_cost"
    ]
    for col in numeric_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

    for col in ["likes", "comments", "shares", "saves"]:
        if col not in data.columns:
            data[col] = 0
    for col in ["reach", "views", "inquiries", "attributed_orders",
                "attributed_revenue", "avg_watch_seconds", "video_duration_seconds"]:
        if col not in data.columns:
            data[col] = 0

    data["interactions"] = data[["likes", "comments", "shares", "saves"]].sum(axis=1)
    data["er_by_reach"] = data.apply(lambda r: safe_divide(r["interactions"], r["reach"]), axis=1)
    data["save_rate"] = data.apply(lambda r: safe_divide(r["saves"], r["reach"]), axis=1)
    data["share_rate"] = data.apply(lambda r: safe_divide(r["shares"], r["reach"]), axis=1)
    data["inquiry_rate"] = data.apply(lambda r: safe_divide(r["inquiries"], r["reach"]), axis=1)
    data["watch_ratio"] = data.apply(lambda r: safe_divide(r["avg_watch_seconds"], r["video_duration_seconds"]), axis=1)
    return data


def sales_classification(row):
    objective = str(row.get("objective", "")).lower()
    inquiries = int(row.get("inquiries", 0) or 0)
    orders = int(row.get("attributed_orders", 0) or 0)
    evidence = str(row.get("sales_evidence", "") or "").strip()

    if orders > 0 and evidence:
        return "Ada indikasi penjualan teratribusi"
    if inquiries > 0 and evidence:
        return "Menghasilkan inquiry teratribusi"
    if objective == "conversion":
        return "Konten berorientasi sales; hasil belum terbukti"
    return "Bukan konten sales langsung / belum ada bukti"


def retention_recommendation(row, full_data):
    if int(row.get("reach", 0) or 0) == 0 and int(row.get("views", 0) or 0) == 0:
        return ("KUMPULKAN DATA", "Metrik reach dan views belum tersedia. Isi insight terlebih dahulu sebelum menilai performa konten.")

    try:
        published = pd.to_datetime(row.get("publish_date"), errors="coerce")
        if pd.notna(published) and (pd.Timestamp.today().normalize() - published.normalize()).days < 7:
            return ("TUNGGU DATA", "Konten masih baru. Kumpulkan data setidaknya 7 hari sebelum mengambil keputusan.")
    except Exception:
        pass

    peers = full_data[
        (full_data["platform"] == row.get("platform")) &
        (full_data["pillar"] == row.get("pillar")) &
        (full_data["objective"] == row.get("objective")) &
        (full_data["id"] != row.get("id"))
    ]
    peers = peers[(peers["reach"] > 0) | (peers["views"] > 0)]

    if len(peers) < 2:
        return ("UJI LAGI", "Belum ada minimal dua konten pembanding dengan platform, pilar, dan tujuan yang sama. Jangan hentikan konten hanya dari satu hasil.")

    peers = add_metrics(peers)
    current = add_metrics(pd.DataFrame([row])).iloc[0]
    peer_er = peers["er_by_reach"].median()
    peer_saves = peers["saves"].median()
    peer_shares = peers["shares"].median()
    peer_inquiries = peers["inquiries"].median()

    strong_signals = 0
    weak_signals = 0
    for current_value, peer_value in [
        (current["er_by_reach"], peer_er),
        (current["saves"], peer_saves),
        (current["shares"], peer_shares),
        (current["inquiries"], peer_inquiries)
    ]:
        if current_value >= peer_value:
            strong_signals += 1
        else:
            weak_signals += 1

    if strong_signals >= 3:
        return ("PERTAHANKAN / KEMBANGKAN", "Sebagian besar indikator berada setara atau di atas median konten pembanding. Pertahankan formatnya, lalu uji variasi angle atau hook.")
    if weak_signals >= 3:
        return ("UJI ULANG DENGAN PERBAIKAN", "Sebagian besar indikator berada di bawah median konten pembanding. Coba ubah hook, alur, durasi, atau CTA sebelum memutuskan menghentikan pilar ini.")
    return ("PERTAHANKAN SAMBIL DIUJI", "Hasilnya campuran. Pertahankan sementara dan lakukan satu eksperimen yang jelas pada konten berikutnya.")


# Load selected workspace data
try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal memuat data konten: {e}")
    st.stop()


# =========================================================
# PAGE HEADER
# =========================================================
PAGE_TITLES = {
    "Analisis AI": "AI Content Analyst",
}
page_title = PAGE_TITLES.get(page, page)
st.markdown('<div class="page-eyebrow">BLOOM CONTENT STUDIO</div>', unsafe_allow_html=True)
st.title(page_title)
st.markdown(
    f'<div class="page-caption">Workspace: <b>{selected_workspace_name}</b> · Kelola konten dan pahami performanya.</div>',
    unsafe_allow_html=True
)


# =========================================================
# DASHBOARD
# =========================================================
if page == "Dashboard":
    st.subheader("Ringkasan performa")

    if df.empty:
        st.info("Belum ada data konten. Buka menu **Tambah Konten** untuk memasukkan postingan pertamamu.")
    else:
        data = add_metrics(df.copy())
        total_posts = len(data)
        total_reach = int(data["reach"].sum())
        total_views = int(data["views"].sum())
        total_interactions = int(data["interactions"].sum())
        avg_er = safe_divide(total_interactions, total_reach)
        total_inquiries = int(data["inquiries"].sum())
        total_orders = int(data["attributed_orders"].sum())
        total_revenue = float(data["attributed_revenue"].sum())

        st.markdown("**Aktivitas konten**")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jumlah konten", f"{total_posts:,}")
        c2.metric("Total reach", f"{total_reach:,}")
        c3.metric("Total views", f"{total_views:,}")
        c4.metric("Engagement rate", f"{avg_er:.2f}%")

        st.markdown("**Respons audiens & hasil bisnis**")
        c5, c6, c7, c8 = st.columns(4)
        c5.metric("Total interaksi", f"{total_interactions:,}")
        c6.metric("Inquiry", f"{total_inquiries:,}")
        c7.metric("Pesanan teratribusi", f"{total_orders:,}")
        c8.metric("Omzet teratribusi", f"Rp{total_revenue:,.0f}")

        st.divider()
        left, right = st.columns([1.25, 1])
        with left:
            st.markdown("**Reach dan views per konten**")
            chart_df = data[["title", "reach", "views"]].copy()
            chart_df["title"] = chart_df["title"].fillna("Tanpa judul")
            chart_df = chart_df.set_index("title")
            st.bar_chart(chart_df)
        with right:
            st.markdown("**Performa berdasarkan pilar**")
            pillar_df = data.copy()
            pillar_df["pillar"] = pillar_df["pillar"].fillna("Other")
            pillar_summary = pillar_df.groupby("pillar", as_index=False).agg(
                jumlah_konten=("id", "count"),
                total_interaksi=("interactions", "sum"),
                inquiry=("inquiries", "sum"),
                pesanan=("attributed_orders", "sum")
            )
            st.dataframe(pillar_summary, use_container_width=True, hide_index=True)

        st.markdown("**Cara membaca dashboard**")
        st.info("Reach, views, dan engagement menunjukkan respons audiens. Inquiry dan pesanan teratribusi lebih dekat dengan hasil bisnis. Engagement tinggi tidak otomatis berarti penjualan.")


# =========================================================
# ADD CONTENT
# =========================================================
elif page == "Tambah Konten":
    st.subheader("Catat konten yang sudah dipublikasikan")
    st.caption("Masukkan informasi konten dan insight performanya. Metrik dapat diisi 0 jika belum tersedia.")

    with st.form("content_form", clear_on_submit=True):
        st.markdown("#### Informasi konten")
        title = st.text_input("Judul konten *")
        publish_date = st.date_input("Tanggal posting", value=date.today())
        platform = st.selectbox("Platform", ["Instagram", "TikTok", "Instagram & TikTok"])
        pillar = st.selectbox("Pilar konten", ["DIY", "POV", "BTS", "Product", "Education", "Other"])
        objective = st.selectbox("Tujuan", ["Awareness", "Engagement", "Education", "Consideration", "Conversion", "Community Building", "Brand Personality"])
        content_format = st.selectbox("Format", ["Reels", "TikTok Video", "Carousel", "Story", "Photo", "Other"])
        description = st.text_area("Deskripsi / angle konten")
        production_cost = st.number_input("Biaya produksi (Rp)", min_value=0.0, step=1000.0)

        st.divider()
        st.markdown("#### Metrik performa")
        m1, m2, m3 = st.columns(3)
        views = m1.number_input("Views", min_value=0)
        reach = m2.number_input("Reach", min_value=0)
        likes = m3.number_input("Likes", min_value=0)
        m4, m5, m6 = st.columns(3)
        comments = m4.number_input("Comments", min_value=0)
        shares = m5.number_input("Shares", min_value=0)
        saves = m6.number_input("Saves", min_value=0)
        m7, m8 = st.columns(2)
        avg_watch_seconds = m7.number_input("Average watch time (detik)", min_value=0.0, step=0.5)
        video_duration_seconds = m8.number_input("Durasi video (detik)", min_value=0.0, step=1.0)
        m9, m10 = st.columns(2)
        profile_visits = m9.number_input("Kunjungan profil", min_value=0)
        link_clicks = m10.number_input("Klik link", min_value=0)

        st.divider()
        st.markdown("#### Hasil bisnis")
        b1, b2 = st.columns(2)
        inquiries = b1.number_input("Inquiry", min_value=0)
        attributed_orders = b2.number_input("Pesanan teratribusi", min_value=0)
        attributed_revenue = st.number_input("Omzet teratribusi (Rp)", min_value=0.0, step=1000.0)
        sales_evidence = st.text_area("Bukti penjualan / sumber atribusi", placeholder="Contoh: pelanggan menyebut melihat produk dari konten ini.")
        submitted = st.form_submit_button("Simpan konten", type="primary", use_container_width=True)

    if submitted:
        if not title.strip():
            st.error("Judul konten wajib diisi.")
        else:
            try:
                values = {
                    "title": title.strip(),
                    "publish_date": publish_date.isoformat(),
                    "platform": platform,
                    "pillar": pillar,
                    "objective": objective,
                    "format": content_format,
                    "description": description.strip(),
                    "production_cost": float(production_cost),
                    "views": int(views),
                    "reach": int(reach),
                    "likes": int(likes),
                    "comments": int(comments),
                    "shares": int(shares),
                    "saves": int(saves),
                    "avg_watch_seconds": float(avg_watch_seconds),
                    "video_duration_seconds": float(video_duration_seconds),
                    "profile_visits": int(profile_visits),
                    "link_clicks": int(link_clicks),
                    "inquiries": int(inquiries),
                    "attributed_orders": int(attributed_orders),
                    "attributed_revenue": float(attributed_revenue),
                    "sales_evidence": sales_evidence.strip()
                }
                add_content(values)
                st.success("Konten berhasil disimpan!")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal menyimpan konten: {e}")


# =========================================================
# CONTENT ANALYSIS (RULE-BASED, NOT GENERATIVE AI)
# =========================================================
elif page == "Analisis AI":
    st.subheader("Analisis performa konten")
    if df.empty:
        st.info("Belum ada data konten untuk dianalisis.")
    else:
        data = add_metrics(df)
        content_options = {
            f"#{row['id']} — {row.get('title', 'Tanpa judul')} ({row.get('platform', '-')})": row["id"]
            for _, row in df.iterrows()
        }
        selected_label = st.selectbox("Pilih konten yang ingin dianalisis", list(content_options.keys()))
        selected_id = content_options[selected_label]
        row = df[df["id"] == selected_id].iloc[0]
        sales_status = sales_classification(row)
        decision, reason = retention_recommendation(row, data)
        current_metrics = add_metrics(pd.DataFrame([row])).iloc[0]

        st.markdown("#### Klasifikasi penjualan")
        st.info(sales_status)
        st.markdown("#### Rekomendasi performa")
        st.subheader(decision)
        st.write(reason)

        st.markdown("#### Metrik konten")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Reach", f"{int(row.get('reach', 0) or 0):,}")
        c2.metric("Views", f"{int(row.get('views', 0) or 0):,}")
        c3.metric("ER by Reach", f"{current_metrics['er_by_reach']:.2f}%")
        c4.metric("Inquiry", f"{int(row.get('inquiries', 0) or 0):,}")
        c5, c6 = st.columns(2)
        c5.metric("Pesanan teratribusi", f"{int(row.get('attributed_orders', 0) or 0):,}")
        c6.metric("Omzet teratribusi", f"Rp {float(row.get('attributed_revenue', 0) or 0):,.0f}")

        st.caption("Catatan: rekomendasi ini menggunakan aturan dan perbandingan dengan konten sejenis, bukan analisis AI generatif. Hasilnya merupakan indikator awal, bukan keputusan mutlak.")


# =========================================================
# CONTENT DATABASE
# =========================================================
elif page == "Database Konten":
    st.subheader("Database konten")
    st.caption("Lihat, backup, sinkronkan, atau hapus data dari workspace aktif.")

    if st.button("Sinkronkan ke Google Sheets", type="primary"):
        with st.spinner("Sedang menyinkronkan data..."):
            try:
                sync_result = sync_workspace_to_sheets(active_workspace_id)
                st.success(f"Berhasil menyinkronkan {sync_result['success']} dari {sync_result['total']} konten.")
                if sync_result["errors"]:
                    st.warning("Beberapa data gagal disinkronkan:")
                    for error in sync_result["errors"]:
                        st.write(f"- {error}")
            except Exception as error:
                st.error(f"Sinkronisasi gagal: {error}")

    st.divider()
    if df.empty:
        st.info("Belum ada konten tersimpan.")
    else:
        data = add_metrics(df.copy())
        display_cols = [
            "id", "title", "publish_date", "platform", "pillar",
            "objective", "views", "reach", "interactions",
            "er_by_reach", "profile_visits", "link_clicks",
            "inquiries", "attributed_orders", "attributed_revenue"
        ]
        display_cols = [col for col in display_cols if col in data.columns]
        view = data[display_cols].copy()
        if "er_by_reach" in view.columns:
            view["er_by_reach"] = view["er_by_reach"].round(2).astype(str) + "%"
        st.dataframe(view, use_container_width=True, hide_index=True)

        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "Download backup CSV",
            data=csv,
            file_name="bloom_content_studio_backup.csv",
            mime="text/csv",
            use_container_width=True
        )

        st.divider()
        st.markdown("**Hapus data konten**")
        delete_options = {
            f"#{int(row['id'])} — {row.get('title', 'Tanpa judul')}": row["id"]
            for _, row in df.iterrows()
        }
        selected_delete = st.selectbox("Pilih konten untuk dihapus", list(delete_options.keys()))
        confirm_delete = st.checkbox("Saya yakin ingin menghapus konten ini.")
        if st.button("Hapus konten terpilih", disabled=not confirm_delete):
            try:
                delete_content(delete_options[selected_delete])
                st.success("Konten berhasil dihapus.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal menghapus konten: {e}")


# =========================================================
# PLACEHOLDER PAGES (NOT IMPLEMENTED YET)
# =================================================n
elif page in [
    "Content Ideas", "Content Planner", "Content Calendar",
    "Performance Analytics", "Top Performing Content",
    "Content Goals", "Pengaturan"
]:
    placeholder_details = {
        "Content Ideas": ("✧", "Tempat mengumpulkan dan mengembangkan ide konten.", "Halaman ini nantinya dapat digunakan untuk menyimpan ide, angle, hook, dan konsep konten sebelum masuk ke tahap perencanaan."),
        "Content Planner": ("▤", "Ruang untuk menyusun rencana produksi konten.", "Halaman ini disiapkan untuk mengatur brief, kebutuhan produksi, penanggung jawab, dan status pengerjaan konten."),
        "Content Calendar": ("▦", "Kalender untuk melihat jadwal publikasi konten.", "Halaman kalender belum terhubung ke data penjadwalan. Untuk saat ini, kamu tetap bisa mencatat konten yang sudah dipublikasikan melalui menu Tambah Konten."),
        "Performance Analytics": ("↗", "Ringkasan analitik yang lebih mendalam.", "Halaman ini direncanakan untuk membandingkan performa berdasarkan periode, platform, pilar konten, dan tujuan."),
        "Top Performing Content": ("★", "Temukan konten dengan performa terbaik.", "Halaman ini nantinya akan menampilkan konten unggulan berdasarkan metrik yang dipilih, seperti reach, engagement, saves, atau inquiry."),
        "Content Goals": ("◎", "Catat target dan perkembangan konten.", "Halaman ini disiapkan untuk membantu menetapkan target publikasi dan target performa secara berkala."),
        "Pengaturan": ("⚙", "Pengaturan workspace dan preferensi aplikasi.", "Pengaturan tambahan belum tersedia. Pemilihan workspace saat ini tetap dapat dilakukan dari bagian atas sidebar.")
    }
    icon, subtitle, description = placeholder_details[page]
    st.markdown(
        f'<div class="placeholder-card"><div class="placeholder-icon">{icon}</div>'
        f'<div class="placeholder-title">{subtitle}</div>'
        f'<div class="placeholder-copy">{description}</div></div>',
        unsafe_allow_html=True
    )
    st.caption("Halaman ini belum aktif dan tidak mengubah atau menyimpan data apa pun.")
