
import streamlit as st
import pandas as pd
from supabase import create_client
from datetime import date
from uuid import uuid4



# -----------------------------
# GOOGLE SHEETS SYNC
# -----------------------------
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

# -----------------------------
# GOOGLE SHEETS COLUMN MAPPING
# -----------------------------
SHEETS_TO_DB = {
    "Tanggal": "publish_date",
    "Judul Konten": "title",
    "Platform": "platform",
    "Pilar": "pillar",
    "Tujuan": "objective",
    "Format": "format",
    "Deskripsi / Angle": "description",
    "Views": "views",
    "Reach": "reach",
    "Likes": "likes",
    "Comments": "comments",
    "Shares": "shares",
    "Saves": "saves",
    "Average Watch Time": "avg_watch_seconds",
    "Durasi Video": "video_duration_seconds",
    "Kunjungan Profil": "profile_visits",
    "Klik Link": "link_clicks",
    "Inquiry": "inquiries",
    "Pesanan Teratribusi": "attributed_orders",
    "Omzet Teratribusi": "attributed_revenue",
    "Bukti Penjualan": "sales_evidence",
    "Biaya Produksi": "production_cost",
    "Content ID": "content_id",
    "Workspace ID": "workspace_id",
}

DB_TO_SHEETS = {
    db_column: sheet_column
    for sheet_column, db_column in SHEETS_TO_DB.items()
}


st.set_page_config(
    page_title="Bloom Content Studio",
    page_icon="🌷",
    layout="wide"
)

# -----------------------------
# SUPABASE CONNECTION
# -----------------------------
@st.cache_resource
def get_supabase():
    url = st.secrets["supabase"]["url"]
    key = st.secrets["supabase"]["key"]
    return create_client(url, key)

supabase = get_supabase()

# -----------------------------
# AUTHENTICATION
# -----------------------------
if "user" not in st.session_state:
    st.session_state.user = None

if not st.session_state.user:
    st.title("🌷 Bloom Content Studio")
    st.subheader("Login")

    with st.form("login_form"):
        email = st.text_input("Email")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Login", type="primary")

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

# -----------------------------
# WORKSPACE
# -----------------------------
st.sidebar.title("🌷 Bloom Content Studio")

try:
    workspace_result = (
        supabase.table("workspace")
        .select("id, name, business_type, description")
        .execute()
    )
    workspaces = workspace_result.data

    if not workspaces:
        st.error("Belum ada workspace.")
        st.stop()

    workspace_options = {
        item["name"]: item["id"] for item in workspaces
    }

    selected_workspace_name = st.sidebar.selectbox(
        "Pilih Workspace",
        list(workspace_options.keys())
    )

    active_workspace_id = workspace_options[selected_workspace_name]

except Exception as e:
    st.error(f"Gagal memuat workspace: {e}")
    st.stop()

if st.sidebar.button("Logout"):
    supabase.auth.sign_out()
    st.session_state.user = None
    st.rerun()

# -----------------------------
# LOAD CONTENT
# -----------------------------
def load_data():
    result = (
        supabase.table("content")
        .select("*")
        .eq("workspace_id", active_workspace_id)
        .order("publish_date", desc=True)
        .execute()
    )
    return pd.DataFrame(result.data)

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


# -----------------------------
# AUTOMATIC CONTENT ANALYSIS
# -----------------------------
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

    data["interactions"] = data[
        ["likes", "comments", "shares", "saves"]
    ].sum(axis=1)

    data["er_by_reach"] = data.apply(
        lambda r: safe_divide(r["interactions"], r["reach"]), axis=1
    )
    data["save_rate"] = data.apply(
        lambda r: safe_divide(r["saves"], r["reach"]), axis=1
    )
    data["share_rate"] = data.apply(
        lambda r: safe_divide(r["shares"], r["reach"]), axis=1
    )
    data["inquiry_rate"] = data.apply(
        lambda r: safe_divide(r["inquiries"], r["reach"]), axis=1
    )
    data["watch_ratio"] = data.apply(
        lambda r: safe_divide(
            r["avg_watch_seconds"], r["video_duration_seconds"]
        ), axis=1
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
    if int(row.get("reach", 0) or 0) == 0 and int(
        row.get("views", 0) or 0
    ) == 0:
        return (
            "KUMPULKAN DATA",
            "Metrik reach dan views belum tersedia. Isi insight "
            "terlebih dahulu sebelum menilai performa konten."
        )

    try:
        published = pd.to_datetime(
            row.get("publish_date"), errors="coerce"
        )

        if pd.notna(published) and (
            pd.Timestamp.today().normalize() - published.normalize()
        ).days < 7:
            return (
                "TUNGGU DATA",
                "Konten masih baru. Kumpulkan data setidaknya "
                "7 hari sebelum mengambil keputusan."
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
            "Belum ada minimal dua konten pembanding dengan "
            "platform, pilar, dan tujuan yang sama. Jangan "
            "hentikan konten hanya dari satu hasil."
        )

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
        return (
            "PERTAHANKAN / KEMBANGKAN",
            "Sebagian besar indikator berada setara atau di atas "
            "median konten pembanding. Pertahankan formatnya, "
            "lalu uji variasi angle atau hook."
        )

    if weak_signals >= 3:
        return (
            "UJI ULANG DENGAN PERBAIKAN",
            "Sebagian besar indikator berada di bawah median "
            "konten pembanding. Coba ubah hook, alur, durasi, "
            "atau CTA sebelum memutuskan menghentikan pilar ini."
        )

    return (
        "PERTAHANKAN SAMBIL DIUJI",
        "Hasilnya campuran. Pertahankan sementara dan lakukan "
        "satu eksperimen yang jelas pada konten berikutnya."
    )


df = load_data()

# -----------------------------
# NAVIGATION
# -----------------------------
page = st.sidebar.radio(
    "NAVIGASI",
    [
        "Dashboard",
        "Tambah Konten",
        "Analisis AI",
        "Database Konten"
    ]
)

st.title("Bloom Content Studio")
st.caption(f"Workspace aktif: {selected_workspace_name}")

# -----------------------------
# DASHBOARD
# -----------------------------
if page == "Dashboard":
    st.subheader("Ringkasan performa")

    if df.empty:
        st.info(
            "Belum ada data konten. "
            "Buka menu **Tambah Konten** untuk memasukkan postingan pertamamu."
        )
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

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Jumlah konten", f"{total_posts:,}")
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
            chart_df = data[["title", "reach", "views"]].copy()
            chart_df["title"] = chart_df["title"].fillna("Tanpa judul")
            chart_df = chart_df.set_index("title")
            st.bar_chart(chart_df)

        with right:
            st.markdown("**Performa berdasarkan pilar**")
            pillar_df = data.copy()
            pillar_df["pillar"] = pillar_df["pillar"].fillna("Other")

            pillar_summary = pillar_df.groupby(
                "pillar", as_index=False
            ).agg(
                jumlah_konten=("id", "count"),
                total_interaksi=("interactions", "sum"),
                inquiry=("inquiries", "sum"),
                pesanan=("attributed_orders", "sum"),
            )

            st.dataframe(
                pillar_summary,
                use_container_width=True,
                hide_index=True
            )

        st.markdown("**Catatan pembacaan data**")
        st.info(
            "Reach, views, dan engagement menunjukkan respons audiens. "
            "Inquiry dan pesanan teratribusi lebih dekat dengan hasil bisnis. "
            "Jangan menyamakan engagement tinggi dengan penjualan."
        )

# -----------------------------
# ADD CONTENT
# -----------------------------
elif page == "Tambah Konten":
    st.subheader("Catat konten")

    with st.form("content_form", clear_on_submit=True):
        st.markdown("#### Informasi konten")

        title = st.text_input("Judul konten *")
        publish_date = st.date_input(
            "Tanggal posting", value=date.today()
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
                "Awareness", "Engagement", "Education",
                "Consideration", "Conversion",
                "Community Building", "Brand Personality"
            ]
        )

        content_format = st.selectbox(
            "Format",
            ["Reels", "TikTok Video", "Carousel", "Story", "Photo", "Other"]
        )

        description = st.text_area("Deskripsi / angle konten")
        production_cost = st.number_input(
            "Biaya produksi (Rp)", min_value=0.0, step=1000.0
        )

        st.markdown("#### Metrik performa")

        views = st.number_input("Views", min_value=0)
        reach = st.number_input("Reach", min_value=0)
        likes = st.number_input("Likes", min_value=0)
        comments = st.number_input("Comments", min_value=0)
        shares = st.number_input("Shares", min_value=0)
        saves = st.number_input("Saves", min_value=0)

        avg_watch_seconds = st.number_input(
            "Average watch time (detik)", min_value=0.0, step=0.5
        )
        video_duration_seconds = st.number_input(
            "Durasi video (detik)", min_value=0.0, step=1.0
        )
        profile_visits = st.number_input(
            "Kunjungan profil", min_value=0
        )
        link_clicks = st.number_input(
            "Klik link", min_value=0
        )

        st.markdown("#### Hasil bisnis")

        inquiries = st.number_input("Inquiry", min_value=0)
        attributed_orders = st.number_input(
            "Pesanan teratribusi", min_value=0
        )
        attributed_revenue = st.number_input(
            "Omzet teratribusi (Rp)", min_value=0.0, step=1000.0
        )
        sales_evidence = st.text_area(
            "Bukti penjualan / sumber atribusi",
            placeholder="Contoh: pelanggan menyebut melihat produk dari konten ini."
        )

        submitted = st.form_submit_button(
            "Simpan konten", type="primary"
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
                    "sales_evidence": sales_evidence.strip(),
                }

                add_content(values)
                st.success("Konten berhasil disimpan!")
                st.rerun()

            except Exception as e:
                st.error(f"Gagal menyimpan konten: {e}")

# -----------------------------
# AI ANALYSIS
# -----------------------------
elif page == "Analisis AI":
    st.subheader("Analisis performa konten")

    if df.empty:
        st.info("Belum ada data konten untuk dianalisis.")
    else:
        data = add_metrics(df)

        content_options = {
            f"#{row['id']} — {row['title']} ({row.get('platform', '-')})":
            row["id"]
            for _, row in df.iterrows()
        }

        selected_label = st.selectbox(
            "Pilih konten yang ingin dianalisis",
            list(content_options.keys())
        )

        selected_id = content_options[selected_label]
        row = df[df["id"] == selected_id].iloc[0]

        sales_status = sales_classification(row)
        decision, reason = retention_recommendation(row, data)
        current_metrics = add_metrics(
            pd.DataFrame([row])
        ).iloc[0]

        st.markdown("### Hasil analisis otomatis")

        st.markdown("**Klasifikasi penjualan**")
        st.info(sales_status)

        st.markdown("**Rekomendasi performa**")
        st.subheader(decision)
        st.write(reason)

        st.markdown("### Metrik konten")

        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Reach", f"{int(row.get('reach', 0) or 0):,}")
        c2.metric("Views", f"{int(row.get('views', 0) or 0):,}")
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
            "Catatan: rekomendasi ini menggunakan aturan dan "
            "perbandingan dengan konten sejenis, bukan analisis "
            "AI generatif. Hasilnya merupakan indikator awal, "
            "bukan keputusan mutlak."
        )

# -----------------------------
# CONTENT DATABASE
# -----------------------------

elif page == "Database Konten":
    st.subheader("Sinkronisasi Google Sheets")

    if st.button("Sinkronkan ke Google Sheets", type="primary"):
        with st.spinner("Sedang menyinkronkan data..."):
            try:
                sync_result = sync_workspace_to_sheets(active_workspace_id)

                st.success(
                    f"Berhasil menyinkronkan "
                    f"{sync_result['success']} dari "
                    f"{sync_result['total']} konten."
                )

                if sync_result["errors"]:
                    st.warning("Beberapa data gagal disinkronkan:")
                    for error in sync_result["errors"]:
                        st.write("- " + error)

            except Exception as error:
                st.error(f"Sinkronisasi gagal: {error}")


    st.subheader("Database konten")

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
            col for col in display_cols if col in data.columns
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
            "⬇️ Download backup CSV",
            data=csv,
            file_name="bloom_content_studio_backup.csv",
            mime="text/csv",
            use_container_width=True, key="download_button_1"
        )

        st.divider()
        st.markdown("**Hapus data konten**")

        delete_options = {
            f"#{int(row['id'])} — {row['title']}": row["id"]
            for _, row in df.iterrows()
        }

        selected = st.selectbox(
            "Pilih konten untuk dihapus",
            list(delete_options.keys()),
            key="delete_content_select"
        )

        if st.button("Hapus konten terpilih", key="delete_content_button"):
            try:
                delete_content(delete_options[selected])
                st.success("Konten berhasil dihapus.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal menghapus konten: {e}")

    st.subheader("Database konten")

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
            col for col in display_cols if col in data.columns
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
            "⬇️ Download backup CSV",
            data=csv,
            file_name="bloom_content_studio_backup.csv",
            mime="text/csv",
            use_container_width=True, key="download_button_2"
        )

        st.divider()
        st.markdown("**Hapus data konten**")

        delete_options = {
            f"#{int(row['id'])} — {row['title']}": row["id"]
            for _, row in df.iterrows()
        }

        selected = st.selectbox(
            "Pilih konten untuk dihapus",
            list(delete_options.keys()),
            key="delete_content_select_2"
        )

        if st.button("Hapus konten terpilih", key="delete_content_button_2"):
            try:
                delete_content(delete_options[selected])
                st.success("Konten berhasil dihapus.")
                st.rerun()
            except Exception as e:
                st.error(f"Gagal menghapus konten: {e}")
