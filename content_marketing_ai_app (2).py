# ============================================================
# CONTENT MARKETING & PERFORMANCE ANALYZER
# Web app sederhana untuk toko bunga: Streamlit + SQLite + OpenAI
# Jalankan: streamlit run content_marketing_ai_app.py
# ============================================================

import os
import sqlite3
from datetime import date

import pandas as pd
import streamlit as st

DB_PATH = "content_marketing.db"

st.set_page_config(
    page_title="Bloom Content Studio",
    page_icon="🌷",
    layout="wide",
    initial_sidebar_state="expanded",
)

# -----------------------------
# DATABASE
# -----------------------------
def get_connection():
    return sqlite3.connect(DB_PATH, check_same_thread=False)


def init_db():
    with get_connection() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS content (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                publish_date TEXT,
                platform TEXT,
                pillar TEXT,
                objective TEXT,
                format TEXT,
                description TEXT,
                views INTEGER DEFAULT 0,
                reach INTEGER DEFAULT 0,
                likes INTEGER DEFAULT 0,
                comments INTEGER DEFAULT 0,
                shares INTEGER DEFAULT 0,
                saves INTEGER DEFAULT 0,
                avg_watch_seconds REAL DEFAULT 0,
                video_duration_seconds REAL DEFAULT 0,
                profile_visits INTEGER DEFAULT 0,
                link_clicks INTEGER DEFAULT 0,
                inquiries INTEGER DEFAULT 0,
                attributed_orders INTEGER DEFAULT 0,
                attributed_revenue REAL DEFAULT 0,
                sales_evidence TEXT,
                production_cost REAL DEFAULT 0,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        existing = [row[1] for row in conn.execute("PRAGMA table_info(content)").fetchall()]
        if "link_clicks" not in existing:
            conn.execute("ALTER TABLE content ADD COLUMN link_clicks INTEGER DEFAULT 0")
        conn.commit()


def load_data():
    with get_connection() as conn:
        df = pd.read_sql_query("SELECT * FROM content ORDER BY publish_date DESC, id DESC", conn)
    return df


def add_content(values):
    columns = ", ".join(values.keys())
    placeholders = ", ".join(["?"] * len(values))
    with get_connection() as conn:
        conn.execute(
            f"INSERT INTO content ({columns}) VALUES ({placeholders})",
            list(values.values()),
        )
        conn.commit()


def delete_content(content_id):
    with get_connection() as conn:
        conn.execute("DELETE FROM content WHERE id = ?", (int(content_id),))
        conn.commit()


init_db()
df = load_data()

# -----------------------------
# METRICS & INTERPRETATION
# -----------------------------
def safe_divide(a, b):
    return (a / b * 100) if b and b > 0 else 0.0


def add_metrics(data):
    data = data.copy()
    numeric_cols = [
        "views", "reach", "likes", "comments", "shares", "saves",
        "avg_watch_seconds", "video_duration_seconds", "profile_visits", "link_clicks",
        "inquiries", "attributed_orders", "attributed_revenue", "production_cost"
    ]
    for col in numeric_cols:
        if col in data.columns:
            data[col] = pd.to_numeric(data[col], errors="coerce").fillna(0)

    data["interactions"] = data[["likes", "comments", "shares", "saves"]].sum(axis=1)
    data["er_by_reach"] = data.apply(lambda r: safe_divide(r["interactions"], r["reach"]), axis=1)
    data["save_rate"] = data.apply(lambda r: safe_divide(r["saves"], r["reach"]), axis=1)
    data["share_rate"] = data.apply(lambda r: safe_divide(r["shares"], r["reach"]), axis=1)
    data["inquiry_rate"] = data.apply(lambda r: safe_divide(r["inquiries"], r["reach"]), axis=1)
    data["watch_ratio"] = data.apply(
        lambda r: safe_divide(r["avg_watch_seconds"], r["video_duration_seconds"]), axis=1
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
    """Rule-based recommendation; uses peers only when enough comparable posts exist."""
    if int(row.get("reach", 0) or 0) == 0 and int(row.get("views", 0) or 0) == 0:
        return "KUMPULKAN DATA", "Metrik reach dan views belum tersedia. Isi insight terlebih dahulu sebelum menilai performa konten."
    try:
        published = pd.to_datetime(row.get("publish_date"), errors="coerce")
        if pd.notna(published) and (pd.Timestamp.today().normalize() - published.normalize()).days < 7:
            return "TUNGGU DATA", "Konten masih baru. Kumpulkan data setidaknya 7 hari sebelum mengambil keputusan."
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
        return "UJI LAGI", "Belum ada minimal dua konten pembanding dengan platform, pilar, dan tujuan yang sama. Jangan hentikan konten hanya dari satu hasil."

    peers = add_metrics(peers)
    current = add_metrics(pd.DataFrame([row])).iloc[0]
    peer_er = peers["er_by_reach"].median()
    peer_saves = peers["saves"].median()
    peer_shares = peers["shares"].median()
    peer_inquiries = peers["inquiries"].median()

    strong_signals = 0
    weak_signals = 0
    if current["er_by_reach"] >= peer_er:
        strong_signals += 1
    else:
        weak_signals += 1
    if current["saves"] >= peer_saves:
        strong_signals += 1
    else:
        weak_signals += 1
    if current["shares"] >= peer_shares:
        strong_signals += 1
    else:
        weak_signals += 1
    if current["inquiries"] >= peer_inquiries:
        strong_signals += 1
    else:
        weak_signals += 1

    if strong_signals >= 3:
        return "PERTAHANKAN / KEMBANGKAN", "Sebagian besar indikator berada setara atau di atas median konten pembanding. Pertahankan formatnya, lalu uji variasi angle atau hook."
    if weak_signals >= 3:
        return "UJI ULANG DENGAN PERBAIKAN", "Sebagian besar indikator berada di bawah median konten pembanding. Coba ubah hook, alur, durasi, atau CTA sebelum memutuskan menghentikan pilar ini."
    return "PERTAHANKAN SAMBIL DIUJI", "Hasilnya campuran. Pertahankan sementara dan lakukan satu eksperimen yang jelas pada konten berikutnya."


def make_ai_prompt(row, full_data):
    row_data = {k: row.get(k) for k in [
        "title", "publish_date", "platform", "pillar", "objective", "format", "description",
        "views", "reach", "likes", "comments", "shares", "saves", "interactions",
        "er_by_reach", "avg_watch_seconds", "video_duration_seconds", "watch_ratio",
        "profile_visits", "link_clicks", "inquiries", "attributed_orders", "attributed_revenue",
        "sales_evidence", "production_cost"
    ] if k in row.index}

    peers = full_data[
        (full_data["platform"] == row.get("platform")) &
        (full_data["pillar"] == row.get("pillar")) &
        (full_data["objective"] == row.get("objective")) &
        (full_data["id"] != row.get("id"))
    ]
    peer_summary = "Belum ada cukup konten pembanding."
    if len(peers) > 0:
        peers = add_metrics(peers)
        peer_summary = {
            "jumlah_konten_pembanding": int(len(peers)),
            "median_reach": float(peers["reach"].median()),
            "median_views": float(peers["views"].median()),
            "median_er_by_reach": float(peers["er_by_reach"].median()),
            "median_saves": float(peers["saves"].median()),
            "median_shares": float(peers["shares"].median()),
            "median_inquiries": float(peers["inquiries"].median()),
            "median_orders": float(peers["attributed_orders"].median()),
        }

    return f"""
Kamu adalah analis performa content marketing untuk bisnis toko bunga dan gift.
Analisis data berikut secara objektif dan gunakan Bahasa Indonesia yang natural.

DATA SATU KONTEN:
{row_data}

DATA PEMBANDING (platform, pilar, dan tujuan serupa):
{peer_summary}

ATURAN ANALISIS:
1. Pisahkan FAKTA/OBSERVASI dari HIPOTESIS. Jangan mengarang penyebab.
2. Jangan menyebut konten menghasilkan penjualan hanya karena views atau engagement tinggi.
3. Penjualan hanya boleh disebut teratribusi jika ada attributed_orders dan sales_evidence yang menjelaskan bukti sumber pelanggan.
4. Jika inquiry ada tetapi belum ada pesanan, sebut sebagai sinyal minat/inquiry, bukan penjualan.
5. Nilai konten sesuai tujuan. DIY/POV/BTS dapat berguna untuk awareness, engagement, edukasi, consideration, atau brand personality, meskipun tidak menghasilkan order langsung.
6. Jangan menyarankan menghentikan format berdasarkan satu postingan atau data pembanding yang terlalu sedikit.
7. Jika data tidak cukup, katakan secara jelas dan rekomendasikan pengujian lanjutan.
8. Berikan keputusan: PERTAHANKAN, KEMBANGKAN, UJI ULANG, atau HENTIKAN SEMENTARA. HENTIKAN SEMENTARA hanya jika ada beberapa konten pembanding yang cukup dan hasilnya konsisten lemah.

TULIS HASIL DENGAN BAGIAN:
- Kesimpulan singkat
- Apa yang berhasil (berdasarkan data)
- Apa yang belum berhasil (berdasarkan data)
- Apakah konten ini sales-oriented? Apakah ada bukti penjualan?
- Peran konten dalam marketing funnel
- Keputusan dan alasan
- 2 eksperimen konkret untuk konten berikutnya
- Data tambahan yang sebaiknya dikumpulkan
"""


# -----------------------------
# SIDEBAR & HEADER
# -----------------------------
st.markdown("""
<style>
    .main {background-color: #F7F8FA;}
    [data-testid="stSidebar"] {background-color: #F0F5F4;}
    .block-container {padding-top: 1.6rem;}
    div[data-testid="stMetric"] {background: white; padding: 14px; border: 1px solid #E6ECEB; border-radius: 12px;}
    .small-note {color: #667085; font-size: 0.88rem;}
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.title("🌷 Bloom Content Studio")
    st.caption("Content planning & performance analyzer")
    page = st.radio("NAVIGASI", ["Dashboard", "Tambah Konten", "Analisis AI", "Database Konten"])
    st.divider()
    st.subheader("Pengaturan AI")
    api_key = st.text_input("OpenAI API Key", type="password", help="Masukkan API key milikmu. Jangan bagikan atau unggah key ke publik.")
    model = st.text_input("Model API", value="gpt-4.1-mini", help="Model yang tersedia pada akun API-mu dapat berbeda.")
    st.caption("Penggunaan API dapat dikenakan biaya terpisah dari langganan ChatGPT.")

st.title("Bloom Content Studio")
st.write("Kelola ide, pantau performa, dan evaluasi kontribusi konten terhadap tujuan bisnis.")
st.caption("Versi awal untuk penggunaan pribadi. Data tersimpan pada database lokal di lingkungan tempat aplikasi dijalankan.")

# -----------------------------
# DASHBOARD
# -----------------------------
if page == "Dashboard":
    st.subheader("Ringkasan performa")
    if df.empty:
        st.info("Belum ada data konten. Buka menu **Tambah Konten** untuk memasukkan postingan pertamamu.")
    else:
        data = add_metrics(df)
        total_posts = len(data)
        total_reach = int(data["reach"].sum())
        total_views = int(data["views"].sum())
        total_interactions = int(data["interactions"].sum())
        avg_er = safe_divide(total_interactions, total_reach)
        total_inquiries = int(data["inquiries"].sum())
        total_orders = int(data["attributed_orders"].sum())
        total_revenue = float(data["attributed_revenue"].sum())

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jumlah konten", f"{total_posts}")
        c2.metric("Total reach", f"{total_reach:,}")
        c3.metric("Total views", f"{total_views:,}")
        c4.metric("ER berdasarkan reach", f"{avg_er:.2f}%")
        c5, c6, c7, c8 = st.columns(4)
        c5.metric("Total interaksi", f"{total_interactions:,}")
        c6.metric("Inquiry", f"{total_inquiries:,}")
        c7.metric("Pesanan teratribusi", f"{total_orders:,}")
        c8.metric("Omzet teratribusi", f"Rp{total_revenue:,.0f}")

        st.divider()
        left, right = st.columns(2)
        with left:
            st.markdown("**Reach dan views per konten**")
            chart_df = data[["title", "reach", "views"]].set_index("title")
            st.bar_chart(chart_df)
        with right:
            st.markdown("**Performa berdasarkan pilar**")
            pillar_df = data.groupby("pillar", as_index=False).agg(
                jumlah_konten=("id", "count"),
                total_interaksi=("interactions", "sum"),
                inquiry=("inquiries", "sum"),
                pesanan=("attributed_orders", "sum"),
            )
            st.dataframe(pillar_df, use_container_width=True, hide_index=True)

        st.markdown("**Catatan pembacaan data**")
        st.info("Reach, views, dan engagement menunjukkan respons audiens. Inquiry dan pesanan teratribusi lebih dekat dengan hasil bisnis. Jangan menyamakan engagement tinggi dengan penjualan.")

# -----------------------------
# ADD CONTENT
# -----------------------------
elif page == "Tambah Konten":
    st.subheader("Catat konten yang sudah dipublikasikan")
    st.write("Isi metrik sesuai insight Instagram/TikTok. Kalau belum tersedia, isi 0 dan perbarui nanti.")

    with st.form("content_form", clear_on_submit=True):
        title = st.text_input("Judul konten *", placeholder="Contoh: Mug bekas jadi vas bunga")
        col1, col2, col3 = st.columns(3)
        with col1:
            publish_date = st.date_input("Tanggal posting", value=date.today())
            platform = st.selectbox("Platform", ["Instagram", "TikTok", "Instagram & TikTok"])
        with col2:
            pillar = st.selectbox("Pilar konten", ["DIY", "POV", "BTS", "Product", "Education", "Other"])
            objective = st.selectbox("Tujuan utama", ["Awareness", "Engagement", "Education", "Consideration", "Conversion", "Community Building", "Brand Personality"])
        with col3:
            content_format = st.selectbox("Format", ["Reels", "TikTok Video", "Carousel", "Story", "Photo", "Other"])
            production_cost = st.number_input("Biaya produksi (Rp)", min_value=0.0, step=1000.0)

        description = st.text_area("Deskripsi / angle konten", placeholder="Masalah audiens, konsep, hook, atau ringkasan isi konten...")
        st.markdown("#### Metrik performa")
        m1, m2, m3, m4 = st.columns(4)
        with m1:
            views = st.number_input("Views", min_value=0, step=1)
            reach = st.number_input("Reach", min_value=0, step=1)
            likes = st.number_input("Likes", min_value=0, step=1)
        with m2:
            comments = st.number_input("Comments", min_value=0, step=1)
            shares = st.number_input("Shares", min_value=0, step=1)
            saves = st.number_input("Saves", min_value=0, step=1)
        with m3:
            avg_watch = st.number_input("Average watch time (detik)", min_value=0.0, step=0.5)
            duration = st.number_input("Durasi video (detik)", min_value=0.0, step=1.0)
            profile_visits = st.number_input("Profile visits", min_value=0, step=1)
            link_clicks = st.number_input("Link clicks", min_value=0, step=1)
        with m4:
            inquiries = st.number_input("Inquiry dari konten ini", min_value=0, step=1)
            attributed_orders = st.number_input("Pesanan teratribusi", min_value=0, step=1)
            attributed_revenue = st.number_input("Omzet teratribusi (Rp)", min_value=0.0, step=10000.0)

        sales_evidence = st.text_area(
            "Bukti atribusi penjualan (jika ada)",
            placeholder="Contoh: pelanggan mengirim DM dan menyebut melihat video ini / memakai kode promo khusus. Jika tidak ada bukti, kosongkan."
        )
        submitted = st.form_submit_button("Simpan konten", type="primary", use_container_width=True)

    if submitted:
        if not title.strip():
            st.error("Judul konten wajib diisi.")
        else:
            values = {
                "title": title.strip(),
                "publish_date": publish_date.isoformat(),
                "platform": platform,
                "pillar": pillar,
                "objective": objective,
                "format": content_format,
                "description": description.strip(),
                "views": int(views),
                "reach": int(reach),
                "likes": int(likes),
                "comments": int(comments),
                "shares": int(shares),
                "saves": int(saves),
                "avg_watch_seconds": float(avg_watch),
                "video_duration_seconds": float(duration),
                "profile_visits": int(profile_visits),
                "link_clicks": int(link_clicks),
                "inquiries": int(inquiries),
                "attributed_orders": int(attributed_orders),
                "attributed_revenue": float(attributed_revenue),
                "sales_evidence": sales_evidence.strip(),
                "production_cost": float(production_cost),
            }
            add_content(values)
            st.success("Konten berhasil disimpan!")
            st.rerun()

# -----------------------------
# AI ANALYSIS
# -----------------------------
elif page == "Analisis AI":
    st.subheader("AI Content Analyst")
    if df.empty:
        st.info("Tambahkan data konten terlebih dahulu agar AI bisa melakukan analisis.")
    else:
        data = add_metrics(df)
        options = {f"#{int(r.id)} — {r.title} ({r.platform})": int(r.id) for r in data.itertuples()}
        selected_label = st.selectbox("Pilih konten yang ingin dianalisis", list(options.keys()))
        selected_id = options[selected_label]
        row = data[data["id"] == selected_id].iloc[0]

        sales_status = sales_classification(row)
        decision, reason = retention_recommendation(row, data)

        a, b = st.columns(2)
        with a:
            st.markdown("**Klasifikasi sales**")
            st.info(sales_status)
        with b:
            st.markdown("**Rekomendasi awal berbasis data**")
            st.success(f"{decision}\n\n{reason}")

        st.markdown("#### Ringkasan metrik konten")
        k1, k2, k3, k4, k5 = st.columns(5)
        k1.metric("Reach", f"{int(row['reach']):,}")
        k2.metric("Views", f"{int(row['views']):,}")
        k3.metric("ER / reach", f"{row['er_by_reach']:.2f}%")
        k4.metric("Inquiry", f"{int(row['inquiries'])}")
        k5.metric("Pesanan", f"{int(row['attributed_orders'])}")

        st.warning("Rekomendasi awal adalah pembacaan indikator, bukan keputusan otomatis. Bandingkan konten dengan postingan yang tujuan dan formatnya sejenis.")

        if st.button("✨ Minta AI membuat analisis lengkap", type="primary", use_container_width=True):
            if not api_key.strip():
                st.error("Masukkan OpenAI API Key di sidebar terlebih dahulu. Tanpa API key, kamu tetap bisa melihat rekomendasi awal berbasis aturan.")
            else:
                try:
                    from openai import OpenAI
                    client = OpenAI(api_key=api_key.strip())
                    prompt = make_ai_prompt(row, data)
                    with st.spinner("AI sedang membaca data konten..."):
                        response = client.responses.create(
                            model=model.strip() or "gpt-4.1-mini",
                            input=prompt,
                        )
                    st.markdown("### Hasil analisis AI")
                    st.markdown(response.output_text)
                except Exception as e:
                    st.error(f"Analisis AI gagal dijalankan: {e}")
                    st.caption("Periksa koneksi internet, API key, nama model, dan saldo/akses API.")

# -----------------------------
# CONTENT DATABASE
# -----------------------------
elif page == "Database Konten":
    st.subheader("Database konten")
    if df.empty:
        st.info("Belum ada konten tersimpan.")
    else:
        data = add_metrics(df)
        display_cols = [
            "id", "title", "publish_date", "platform", "pillar", "objective",
            "views", "reach", "interactions", "er_by_reach", "profile_visits", "link_clicks", "inquiries",
            "attributed_orders", "attributed_revenue"
        ]
        view = data[display_cols].copy()
        view["er_by_reach"] = view["er_by_reach"].round(2).astype(str) + "%"
        st.dataframe(view, use_container_width=True, hide_index=True)

        csv = df.to_csv(index=False).encode("utf-8-sig")
        st.download_button(
            "⬇️ Download backup CSV",
            data=csv,
            file_name="content_marketing_backup.csv",
            mime="text/csv",
            use_container_width=True,
        )

        st.divider()
        st.markdown("**Hapus data konten**")
        delete_options = {f"#{int(r.id)} — {r.title}": int(r.id) for r in df.itertuples()}
        delete_label = st.selectbox("Pilih konten", list(delete_options.keys()), key="delete_content_select")
        if st.button("Hapus konten terpilih", type="secondary"):
            delete_content(delete_options[delete_label])
            st.success("Data konten dihapus.")
            st.rerun()

st.divider()
st.caption("Bloom Content Studio • Gunakan data insight asli. Keputusan akhir tetap mempertimbangkan tujuan konten, konteks bisnis, dan pola beberapa postingan.")
