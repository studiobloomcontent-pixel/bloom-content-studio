import streamlit as st
import pandas as pd
from supabase import create_client
from datetime import date
from uuid import uuid4

# =========================================================
# PAGE CONFIG
# =========================================================
st.set_page_config(
    page_title="Bloom Content Studio",
    page_icon="B",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# BLOOM UI — SOFT EDITORIAL / BALANCED
# =========================================================
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

:root {
    --bg: #F1EEF6;
    --white: #FFFFFF;
    --ink: #0F0E0D;
    --text: #4E4C4E;
    --muted: #8E8992;
    --blue: #A6B8E3;
    --lavender: #CAB8DB;
    --purple: #6E41DB;
    --line: #EAE6EF;
    --soft-blue: #EDF1FA;
    --soft-purple: #F3EDF8;
    --shadow: 0 5px 22px rgba(48, 37, 70, .055);
}

html, body, [class*="css"] {
    font-family: 'DM Sans', sans-serif;
    color: var(--text);
}

.stApp {
    background:
        radial-gradient(circle at 80% 0%, rgba(202,184,219,.30), transparent 32%),
        radial-gradient(circle at 20% 15%, rgba(166,184,227,.22), transparent 28%),
        var(--bg);
}

.block-container {
    max-width: 1500px;
    padding-top: 2.1rem;
    padding-bottom: 3rem;
}

/* Typography */
h1, h2, h3, h4 {
    font-family: 'Manrope', sans-serif !important;
    color: var(--ink) !important;
    letter-spacing: -.035em;
}

h1 {
    font-size: 2.15rem !important;
    font-weight: 800 !important;
}

h2 {
    font-size: 1.45rem !important;
    font-weight: 750 !important;
}

h3, h4 {
    font-weight: 700 !important;
}

p, label, .stMarkdown {
    color: var(--text);
}

[data-testid="stCaptionContainer"] {
    color: var(--muted) !important;
}

hr {
    border-color: var(--line) !important;
}

/* Sidebar */
[data-testid="stSidebar"] {
    background: #FFFFFF;
    border-right: 1px solid var(--line);
}

[data-testid="stSidebar"] > div:first-child {
    padding-top: 1.5rem;
}

[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {
    color: var(--text);
}

.brand-mark {
    font-family: 'Manrope', sans-serif;
    font-size: 2rem;
    font-weight: 800;
    letter-spacing: -.09em;
    color: var(--ink);
    line-height: 1.1;
}

.brand-dot {
    color: var(--purple);
}

.brand-sub {
    font-size: .62rem;
    font-weight: 700;
    letter-spacing: .2em;
    color: var(--muted);
    margin-top: .25rem;
    margin-bottom: 1.8rem;
}

.section-label {
    color: #9B96A1;
    font-size: .65rem;
    font-weight: 800;
    letter-spacing: .15em;
    margin: 1.25rem 0 .5rem;
}

[data-testid="stSidebar"] [data-testid="stRadio"] > div {
    gap: .2rem;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label {
    padding: .48rem .65rem;
    border-radius: 10px;
    transition: .15s ease;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
    background: #F6F3FA;
}

[data-testid="stSidebar"] [data-testid="stRadio"] label:has(input:checked) {
    background: #F1ECF8;
    box-shadow: inset 3px 0 0 var(--purple);
}

[data-testid="stSidebar"] [data-testid="stSelectbox"] label {
    color: var(--muted);
}

.sidebar-workspace {
    background: linear-gradient(135deg, #F4F0F9, #EDF1FA);
    padding: .9rem;
    border-radius: 13px;
    margin-top: .6rem;
    border: 1px solid var(--line);
}

.small-note {
    color: var(--muted);
    font-size: .8rem;
    line-height: 1.5;
}

/* Page header */
.page-eyebrow {
    color: var(--purple);
    font-size: .68rem;
    font-weight: 800;
    letter-spacing: .17em;
    margin-bottom: .4rem;
}

.page-caption {
    color: var(--muted);
    font-size: .9rem;
    margin-top: -.45rem;
    margin-bottom: 1.5rem;
}

/* Metric cards */
[data-testid="stMetric"] {
    background: var(--white);
    border: 1px solid var(--line);
    border-radius: 16px;
    padding: 1.05rem;
    box-shadow: var(--shadow);
    min-height: 112px;
}

[data-testid="stMetricLabel"] {
    color: var(--muted) !important;
    font-size: .78rem !important;
    font-weight: 600 !important;
}

[data-testid="stMetricValue"] {
    color: var(--ink) !important;
    font-family: 'Manrope', sans-serif !important;
    font-size: 1.65rem !important;
    font-weight: 800 !important;
}

/* Forms */
div[data-testid="stForm"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 17px;
    padding: 1.3rem;
    box-shadow: var(--shadow);
}

[data-testid="stTextInput"] input,
[data-testid="stNumberInput"] input,
[data-testid="stDateInput"] input,
[data-testid="stTextArea"] textarea,
div[data-baseweb="select"] > div {
    background: white !important;
    border-color: #DED9E6 !important;
    border-radius: 10px !important;
    color: var(--ink) !important;
}

[data-testid="stWidgetLabel"] p,
[data-testid="stWidgetLabel"] label {
    color: var(--text) !important;
    font-weight: 600 !important;
    font-size: .85rem !important;
}

/* Buttons */
.stButton > button,
.stFormSubmitButton > button {
    background: var(--purple);
    color: white;
    border: 1px solid var(--purple);
    border-radius: 10px;
    min-height: 2.5rem;
    font-weight: 700;
    transition: .15s ease;
}

.stButton > button:hover,
.stFormSubmitButton > button:hover {
    background: #5831B8;
    border-color: #5831B8;
    color: white;
    transform: translateY(-1px);
}

.stDownloadButton > button {
    background: #F3EFF8;
    color: var(--purple);
    border: 1px solid #E3D8F0;
    border-radius: 10px;
    font-weight: 700;
}

/* Tables and charts */
[data-testid="stDataFrame"],
[data-testid="stTable"] {
    border: 1px solid var(--line);
    border-radius: 13px;
    overflow: hidden;
    background: white;
}

[data-testid="stChart"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 15px;
    padding: .6rem;
}

[data-testid="stAlert"] {
    border-radius: 12px;
    border: 1px solid var(--line);
}

/* Expander */
[data-testid="stExpander"] {
    background: white;
    border: 1px solid var(--line);
    border-radius: 12px;
}

/* Login */
.login-wrap {
    max-width: 520px;
    margin: 7vh auto 0;
    background: white;
    border: 1px solid var(--line);
    border-radius: 22px;
    padding: 2.3rem;
    box-shadow: var(--shadow);
}

.login-wrap h2 {
    margin-top: 1.3rem;
}

/* Coming soon */
.coming-soon {
    background: white;
    border: 1px solid var(--line);
    border-radius: 18px;
    padding: 2rem;
    box-shadow: var(--shadow);
    margin-top: 1rem;
}

@media (max-width: 768px) {
    .block-container {
        padding-top: 1.2rem;
    }

    h1 {
        font-size: 1.8rem !important;
    }

    .login-wrap {
        margin: 3vh auto 0;
        padding: 1.5rem;
    }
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
        <div class="brand-mark">bloom<span class="brand-dot">.</span></div>
        <div class="brand-sub">CONTENT STUDIO</div>
        <h2>Welcome back</h2>
        <p style="color:#8E8992;">
            Masuk untuk mengelola ide, konten, dan performa media sosialmu.
        </p>
    </div>
    """, unsafe_allow_html=True)

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button(
            "Login",
            type="primary",
            use_container_width=True
        )

    if submitted:
        try:
            result = supabase.auth.sign_in_with_password({
                "email": email,
                "password": password
            })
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

    workspace_options = {
        item["name"]: item["id"]
        for item in workspaces
    }

except Exception as e:
    st.error(f"Gagal memuat workspace: {e}")
    st.stop()


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================
page_options = [
    "Dashboard",
    "Content Ideas",
    "Content Planner",
    "Content Calendar",
    "Tambah Konten",
    "Performance Analytics",
    "AI Content Analyst",
    "Top Performing Content",
    "Database Konten",
    "Content Goals",
    "Pengaturan"
]

if "active_page" not in st.session_state:
    st.session_state.active_page = "Dashboard"

with st.sidebar:

    st.markdown("""
    <div class="brand-mark">bloom<span class="brand-dot">.</span></div>
    <div class="brand-sub">CONTENT STUDIO</div>
    """, unsafe_allow_html=True)

    st.markdown(
        '<div class="section-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    selected_workspace_name = st.selectbox(
        "Pilih workspace",
        list(workspace_options.keys()),
        label_visibility="collapsed"
    )

    active_workspace_id = workspace_options[selected_workspace_name]

    st.markdown(
        '<div class="section-label">OVERVIEW</div>',
        unsafe_allow_html=True
    )

    overview = st.radio(
        "Overview",
        ["Dashboard"],
        label_visibility="collapsed",
        key="nav_overview"
    )

    st.markdown(
        '<div class="section-label">CONTENT WORKSPACE</div>',
        unsafe_allow_html=True
    )

    content_menu = st.radio(
        "Content Workspace",
        [
            "Content Ideas",
            "Content Planner",
            "Content Calendar",
            "Tambah Konten"
        ],
        label_visibility="collapsed",
        key="nav_content"
    )

    st.markdown(
        '<div class="section-label">ANALYTICS</div>',
        unsafe_allow_html=True
    )

    analytics_menu = st.radio(
        "Analytics",
        [
            "Performance Analytics",
            "AI Content Analyst",
            "Top Performing Content"
        ],
        label_visibility="collapsed",
        key="nav_analytics"
    )

    st.markdown(
        '<div class="section-label">MANAGEMENT</div>',
        unsafe_allow_html=True
    )

    management_menu = st.radio(
        "Management",
        [
            "Database Konten",
            "Content Goals",
            "Pengaturan"
        ],
        label_visibility="collapsed",
        key="nav_management"
    )

    # Resolve selected page from the navigation controls
    page = st.session_state.active_page

    if overview == "Dashboard":
        page = "Dashboard"

    if content_menu == st.session_state.get("nav_content"):
        if content_menu:
            page = content_menu

    if analytics_menu:
        page = analytics_menu

    if management_menu:
        page = management_menu

    # Use the most recently changed navigation value
    for menu_key in ["nav_overview", "nav_content", "nav_analytics", "nav_management"]:
        current_value = st.session_state.get(menu_key)
        if current_value and current_value != st.session_state.get("last_nav_value"):
            page = current_value
            st.session_state.last_nav_value = current_value

    st.session_state.active_page = page

    st.markdown("---")

    st.markdown(
        f"""
        <div class="sidebar-workspace">
            <div class="small-note">WORKSPACE AKTIF</div>
            <b>{selected_workspace_name}</b>
        </div>
        """,
        unsafe_allow_html=True
    )

    if st.button("Logout", use_container_width=True):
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
    supabase.table("content").delete().eq(
        "id", content_id
    ).eq(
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
            result = requests.post(
                sheets_url,
                json=payload,
                timeout=30
            ).json()

            if result.get("status") == "success":
                success += 1
            else:
                errors.append(
                    f"{row.get('title')}: {result.get('message', 'Gagal')}"
                )

        except Exception as error:
            errors.append(f"{row.get('title')}: {error}")

    return {
        "total": len(rows),
        "success": success,
        "errors": errors
    }


# =========================================================
# METRICS & ANALYSIS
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
            data[col] = pd.to_numeric(
                data[col], errors="coerce"
            ).fillna(0)

    for col in [
        "likes", "comments", "shares", "saves",
        "reach", "views", "inquiries", "attributed_orders",
        "attributed_revenue", "avg_watch_seconds",
        "video_duration_seconds"
    ]:
        if col not in data.columns:
            data[col] = 0

    data["interactions"] = data[
        ["likes", "comments", "shares", "saves"]
    ].sum(axis=1)

    data["er_by_reach"] = data.apply(
        lambda r: safe_divide(r["interactions"], r["reach"]),
        axis=1
    )

    data["save_rate"] = data.apply(
        lambda r: safe_divide(r["saves"], r["reach"]),
        axis=1
    )

    data["share_rate"] = data.apply(
        lambda r: safe_divide(r["shares"], r["reach"]),
        axis=1
    )

    data["inquiry_rate"] = data.apply(
        lambda r: safe_divide(r["inquiries"], r["reach"]),
        axis=1
    )

    data["watch_ratio"] = data.apply(
        lambda r: safe_divide(
            r["avg_watch_seconds"],
            r["video_duration_seconds"]
        ),
        axis=1
    )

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
        return (
            "KUMPULKAN DATA",
            "Metrik reach dan views belum tersedia. Isi insight terlebih dahulu."
        )

    try:
        published = pd.to_datetime(
            row.get("publish_date"),
            errors="coerce"
        )

        if pd.notna(published) and (
            pd.Timestamp.today().normalize() - published.normalize()
        ).days < 7:
            return (
                "TUNGGU DATA",
                "Konten masih baru. Kumpulkan data setidaknya 7 hari."
            )
    except Exception:
        pass

    peers = full_data[
        (full_data["platform"] == row.get("platform")) &
        (full_data["pillar"] == row.get("pillar")) &
        (full_data["objective"] == row.get("objective")) &
        (full_data["id"] != row.get("id"))
    ]

    peers = peers[
        (peers["reach"] > 0) | (peers["views"] > 0)
    ]

    if len(peers) < 2:
        return (
            "UJI LAGI",
            "Belum ada minimal dua konten pembanding dengan kategori yang sama."
        )

    peers = add_metrics(peers)
    current = add_metrics(pd.DataFrame([row])).iloc[0]

    peer_values = [
        peers["er_by_reach"].median(),
        peers["saves"].median(),
        peers["shares"].median(),
        peers["inquiries"].median()
    ]

    current_values = [
        current["er_by_reach"],
        current["saves"],
        current["shares"],
        current["inquiries"]
    ]

    strong = sum(
        a >= b for a, b in zip(current_values, peer_values)
    )

    weak = 4 - strong

    if strong >= 3:
        return (
            "PERTAHANKAN / KEMBANGKAN",
            "Sebagian besar indikator setara atau di atas median pembanding."
        )

    if weak >= 3:
        return (
            "UJI ULANG DENGAN PERBAIKAN",
            "Sebagian besar indikator di bawah median pembanding. Coba ubah hook, alur, durasi, atau CTA."
        )

    return (
        "PERTAHANKAN SAMBIL DIUJI",
        "Hasilnya campuran. Pertahankan sementara dan lakukan satu eksperimen."
    )


# =========================================================
# LOAD DATA
# =========================================================
try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal memuat data konten: {e}")
    st.stop()


# =========================================================
# PAGE HEADER
# =========================================================
st.markdown(
    '<div class="page-eyebrow">BLOOM CONTENT STUDIO</div>',
    unsafe_allow_html=True
)

st.title(page)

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
        st.info(
            "Belum ada data konten. Buka menu Tambah Konten untuk memasukkan postingan pertamamu."
        )

    else:
        data = add_metrics(df.copy())

        total_posts = len(data)
        total_reach = int(data["reach"].sum())
        total_views = int(data["views"].sum())
        total_interactions = int(data["interactions"].sum())

        avg_er = safe_divide(
            total_interactions,
            total_reach
        )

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

        left, right = st.columns([1.35, 1])

        with left:
            st.markdown("**Reach dan views per konten**")

            chart_df = data[
                ["title", "reach", "views"]
            ].copy()

            chart_df["title"] = chart_df["title"].fillna("Tanpa judul")
            chart_df = chart_df.set_index("title")

            st.bar_chart(chart_df)

        with right:
            st.markdown("**Performa berdasarkan pilar**")

            pillar_df = data.copy()
            pillar_df["pillar"] = pillar_df["pillar"].fillna("Other")

            pillar_summary = pillar_df.groupby(
                "pillar",
                as_index=False
            ).agg(
                jumlah_konten=("id", "count"),
                total_interaksi=("interactions", "sum"),
                inquiry=("inquiries", "sum"),
                pesanan=("attributed_orders", "sum")
            )

            st.dataframe(
                pillar_summary,
                use_container_width=True,
                hide_index=True
            )

        st.markdown("**Cara membaca dashboard**")

        st.info(
            "Reach, views, dan engagement menunjukkan respons audiens. "
            "Inquiry dan pesanan teratribusi lebih dekat dengan hasil bisnis. "
            "Engagement tinggi tidak otomatis berarti penjualan."
        )


# =========================================================
# ADD CONTENT
# =========================================================
elif page == "Tambah Konten":

    st.subheader("Catat konten yang sudah dipublikasikan")

    st.caption(
        "Masukkan informasi konten dan insight performanya. "
        "Metrik dapat diisi 0 jika belum tersedia."
    )

    with st.form("content_form", clear_on_submit=True):

        st.markdown("#### Informasi konten")

        title = st.text_input("Judul konten *")
        publish_date = st.date_input(
            "Tanggal posting",
            value=date.today()
        )

        platform = st.selectbox(
            "Platform",
            ["Instagram", "TikTok", "Instagram & TikTok"]
        )

        pillar = st.selectbox(
            "Pilar konten",
            ["DIY", "POV", "BTS", "Product", "Education", "Other"]
        )

        objective = st.selectbox(
            "Tujuan",
            [
                "Awareness",
                "Engagement",
                "Education",
                "Consideration",
                "Conversion",
                "Community Building",
                "Brand Personality"
            ]
        )

        content_format = st.selectbox(
            "Format",
            ["Reels", "TikTok Video", "Carousel", "Story", "Photo", "Other"]
        )

        description = st.text_area("Deskripsi / angle konten")

        production_cost = st.number_input(
            "Biaya produksi (Rp)",
            min_value=0.0,
            step=1000.0
        )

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

        avg_watch_seconds = m7.number_input(
            "Average watch time (detik)",
            min_value=0.0,
            step=0.5
        )

        video_duration_seconds = m8.number_input(
            "Durasi video (detik)",
            min_value=0.0,
            step=1.0
        )

        m9, m10 = st.columns(2)

        profile_visits = m9.number_input(
            "Kunjungan profil",
            min_value=0
        )

        link_clicks = m10.number_input(
            "Klik link",
            min_value=0
        )

        st.divider()
        st.markdown("#### Hasil bisnis")

        b1, b2 = st.columns(2)

        inquiries = b1.number_input("Inquiry", min_value=0)
        attributed_orders = b2.number_input(
            "Pesanan teratribusi",
            min_value=0
        )

        attributed_revenue = st.number_input(
            "Omzet teratribusi (Rp)",
            min_value=0.0,
            step=1000.0
        )

        sales_evidence = st.text_area(
            "Bukti penjualan / sumber atribusi",
            placeholder="Contoh: pelanggan menyebut melihat produk dari konten ini."
        )

        submitted = st.form_submit_button(
            "Simpan konten",
            type="primary",
            use_container_width=True
        )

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
# AI CONTENT ANALYST
# =========================================================
elif page == "AI Content Analyst":

    st.subheader("Analisis performa konten")

    st.caption(
        "Analisis menggunakan aturan dan perbandingan data konten sejenis."
    )

    if df.empty:
        st.info("Belum ada data konten untuk dianalisis.")

    else:
        data = add_metrics(df)

        content_options = {
            f"#{row['id']} — {row.get('title', 'Tanpa judul')} ({row.get('platform', '-')})": row["id"]
            for _, row in df.iterrows()
        }

        selected_label = st.selectbox(
            "Pilih konten yang ingin dianalisis",
            list(content_options.keys())
        )

        selected_id = content_options[selected_label]

        row = df[df["id"] == selected_id].iloc[0]

        sales_status = sales_classification(row)

        decision, reason = retention_recommendation(
            row,
            data
        )

        current_metrics = add_metrics(
            pd.DataFrame([row])
        ).iloc[0]

        st.markdown("#### Klasifikasi penjualan")
        st.info(sales_status)

        st.markdown("#### Rekomendasi performa")
        st.subheader(decision)
        st.write(reason)

        st.markdown("#### Metrik konten")

        c1, c2, c3, c4 = st.columns(4)

        c1.metric(
            "Reach",
            f"{int(row.get('reach', 0) or 0):,}"
        )

        c2.metric(
            "Views",
            f"{int(row.get('views', 0) or 0):,}"
        )

        c3.metric(
            "ER by Reach",
            f"{current_metrics['er_by_reach']:.2f}%"
        )

        c4.metric(
            "Inquiry",
            f"{int(row.get('inquiries', 0) or 0):,}"
        )

        c5, c6 = st.columns(2)

        c5.metric(
            "Pesanan teratribusi",
            f"{int(row.get('attributed_orders', 0) or 0):,}"
        )

        c6.metric(
            "Omzet teratribusi",
            f"Rp {float(row.get('attributed_revenue', 0) or 0):,.0f}"
        )

        st.caption(
            "Catatan: rekomendasi ini menggunakan aturan dan perbandingan "
            "dengan konten sejenis, bukan AI generatif. "
            "Hasilnya merupakan indikator awal, bukan keputusan mutlak."
        )


# =========================================================
# CONTENT DATABASE
# =========================================================
elif page == "Database Konten":

    st.subheader("Database konten")

    st.caption(
        "Lihat, backup, sinkronkan, atau hapus data dari workspace aktif."
    )

    if st.button(
        "Sinkronkan ke Google Sheets",
        type="primary"
    ):

        with st.spinner("Sedang menyinkronkan data..."):

            try:
                sync_result = sync_workspace_to_sheets(
                    active_workspace_id
                )

                st.success(
                    f"Berhasil menyinkronkan "
                    f"{sync_result['success']} dari "
                    f"{sync_result['total']} konten."
                )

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

        display_cols = [
            col for col in display_cols
            if col in data.columns
        ]

        view = data[display_cols].copy()

        if "er_by_reach" in view.columns:
            view["er_by_reach"] = (
                view["er_by_reach"].round(2).astype(str) + "%"
            )

        st.dataframe(
            view,
            use_container_width=True,
            hide_index=True
        )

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

        selected_delete = st.selectbox(
            "Pilih konten untuk dihapus",
            list(delete_options.keys())
        )

        confirm_delete = st.checkbox(
            "Saya yakin ingin menghapus konten ini."
        )

        if st.button(
            "Hapus konten terpilih",
            disabled=not confirm_delete
        ):

            try:
                delete_content(
                    delete_options[selected_delete]
                )

                st.success("Konten berhasil dihapus.")
                st.rerun()

            except Exception as e:
                st.error(f"Gagal menghapus konten: {e}")


# =========================================================
# FUTURE FEATURES — PLACEHOLDER
# =========================================================
elif page in [
    "Content Ideas",
    "Content Planner",
    "Content Calendar",
    "Performance Analytics",
    "Top Performing Content",
    "Content Goals",
    "Pengaturan"
]:

    st.markdown("""
    <div class="coming-soon">
        <div style="font-size:.7rem; color:#6E41DB; font-weight:800; letter-spacing:.15em;">
            BLOOM CONTENT STUDIO
        </div>
        <h2 style="margin-top:.6rem;">Coming soon</h2>
        <p style="color:#8E8992; line-height:1.6;">
            Fitur ini sedang dalam tahap pengembangan.
            Nantinya kamu bisa menggunakannya untuk mengelola
            proses pembuatan dan evaluasi konten dalam satu tempat.
        </p>
    </div>
    """, unsafe_allow_html=True)
