import streamlit as st
import pandas as pd
import plotly.express as px
from streamlit_option_menu import option_menu # Import library baru

# ----------------- KONFIGURASI HALAMAN -----------------
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# ----------------- FUNGSI UNTUK MEMUAT DATA -----------------
@st.cache_data
def load_data():
    file_path = "superstore.csv" 
    try:
        df = pd.read_csv(file_path, encoding='latin1')
    except FileNotFoundError:
        st.error(f"Error: File '{file_path}' tidak ditemukan.")
        return None
    
    # Mengonversi kolom tanggal
    df['order_date'] = pd.to_datetime(df['order_date'], format='%Y-%m-%d')
    return df

df = load_data()

# Jika data gagal dimuat, hentikan eksekusi
if df is None:
    st.stop()

# ----------------- MENU NAVIGASI DI SIDEBAR -----------------
with st.sidebar:
    selected = option_menu(
        menu_title="Main Menu",  # required
        options=["Dashboard", "Sales", "Trends", "Category", "Product", "Location", "Shipping"],  # required
        icons=["house", "bank", "graph-up", "grid", "basket", "pin-map", "truck"],  # optional
        menu_icon="cast",  # optional
        default_index=0,  # optional
    )

# ----------------- KONTEN HALAMAN: DASHBOARD -----------------
if selected == "Dashboard":
    st.title(f"📊 {selected} Penjualan Superstore")
    st.markdown("---")

    # --- MEMINDAHKAN FILTER KE HALAMAN UTAMA ---
    st.subheader("Filter Data:")
    col1, col2 = st.columns(2)
    with col1:
        region = st.multiselect(
            "Pilih Wilayah (Region):",
            options=df['region'].unique(),
            default=df['region'].unique()
        )
    with col2:
        category = st.multiselect(
            "Pilih Kategori:",
            options=df['category'].unique(),
            default=df['category'].unique()
        )
    
    st.markdown("---")


    # Melakukan filter pada dataframe berdasarkan input pengguna
    df_selection = df.query(
        "region == @region & category == @category"
    )

    if df_selection.empty:
        st.warning("Tidak ada data yang tersedia untuk filter yang dipilih.")
    else:
        # --- Menampilkan KPI (Key Performance Indicators) ---
        total_sales = int(df_selection['sales'].sum())
        total_profit = int(df_selection['profit'].sum())
        total_orders = df_selection['order_id'].nunique()

        kpi1, kpi2, kpi3 = st.columns(3)
        with kpi1:
            st.metric(label="Total Penjualan", value=f"${total_sales:,}")
        with kpi2:
            st.metric(label="Total Keuntungan", value=f"${total_profit:,}")
        with kpi3:
            st.metric(label="Total Pesanan", value=f"{total_orders}")

        st.markdown("---")

        # --- GRAFIK ---
        chart1, chart2 = st.columns(2)
        with chart1:
            sales_by_subcategory = df_selection.groupby('sub_category')['sales'].sum().sort_values(ascending=True)
            fig_sales_subcategory = px.bar(
                sales_by_subcategory,
                y=sales_by_subcategory.index,
                x=sales_by_subcategory.values,
                orientation='h',
                title="<b>Penjualan per Sub-Kategori</b>",
                template="plotly_white",
                labels={'x': 'Total Penjualan', 'y': 'Sub-Kategori'}
            )
            st.plotly_chart(fig_sales_subcategory, use_container_width=True)
        
        with chart2:
            profit_by_category = df_selection.groupby('category')['profit'].sum()
            fig_profit_category = px.pie(
                profit_by_category,
                values=profit_by_category.values,
                names=profit_by_category.index,
                title="<b>Distribusi Keuntungan per Kategori</b>",
                hole=.3,
            )
            st.plotly_chart(fig_profit_category, use_container_width=True)

        df_selection['month_year'] = df_selection['order_date'].dt.to_period('M').astype(str)
        sales_over_time = df_selection.groupby('month_year')['sales'].sum().reset_index().sort_values('month_year')
        
        fig_sales_over_time = px.line(
            sales_over_time, x='month_year', y='sales',
            title="<b>Tren Penjualan Bulanan</b>",
            template="plotly_white",
            labels={'month_year': 'Bulan', 'sales': 'Total Penjualan'}
        )
        st.plotly_chart(fig_sales_over_time, use_container_width=True)

# ----------------- KONTEN HALAMAN KOSONG LAINNYA -----------------
# Sesuai permintaan, halaman lain hanya berisi judul.

if selected == "Sales":
    st.title(f"Halaman {selected}")
    st.write("Konten untuk analisis penjualan akan ditampilkan di sini.")

if selected == "Trends":
    st.title(f"Halaman {selected}")
    st.write("Konten untuk analisis tren akan ditampilkan di sini.")

if selected == "Category":
    st.title(f"Halaman {selected}")
    st.write("Konten untuk analisis per kategori akan ditampilkan di sini.")

if selected == "Product":
    st.title(f"Halaman {selected}")
    st.write("Konten untuk analisis per produk akan ditampilkan di sini.")

if selected == "Location":
    st.title(f"Halaman {selected}")
    st.write("Konten untuk analisis per lokasi akan ditampilkan di sini.")

if selected == "Shipping":
    st.title(f"Halaman {selected}")
    st.write("Konten untuk analisis pengiriman akan ditampilkan di sini.")