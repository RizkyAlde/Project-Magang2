import streamlit as st
import pandas as pd
import plotly.express as px

# ----------------- KONFIGURASI HALAMAN -----------------
st.set_page_config(
    page_title="Sales Dashboard",
    page_icon="📊",
    layout="wide"
)

# ----------------- CSS KUSTOM UNTUK TAMPILAN -----------------
st.markdown("""
<style>
    html, body, [class*="css"]  {
        font-family: 'Helvetica', 'Arial', sans-serif;
    }
    .css-1avcm0n { text-align: center; }
    .kpi-card {
        background-color: #f0f2f6; border-radius: 10px; padding: 20px;
        text-align: center; box-shadow: 0 4px 8px rgba(0,0,0,0.1);
        transition: all 0.3s ease-in-out;
    }
    .kpi-card:hover { transform: translateY(-5px); box-shadow: 0 6px 12px rgba(0,0,0,0.15); }
    .kpi-title { font-size: 18px; font-weight: bold; color: #555; }
    .kpi-value { font-size: 36px; font-weight: bold; color: #007bff; }
</style>
""", unsafe_allow_html=True)


# ----------------- FUNGSI UNTUK MEMUAT DATA DARI FILE LOKAL -----------------
@st.cache_data
def load_data():
    file_path = "superstore.csv" 
    try:
        # Menggunakan encoding 'latin1' yang umum untuk file CSV ini
        df = pd.read_csv(file_path, encoding='latin1')
    except FileNotFoundError:
        st.error(f"Error: File '{file_path}' tidak ditemukan. Pastikan file tersebut ada di folder yang sama dengan script Python Anda.")
        return None
    except Exception as e:
        st.error(f"Error memuat data: {e}")
        return None
        
    # --- PERBAIKAN DI SINI ---
    # 1. Menggunakan nama kolom 'order_date' (bukan 'Order Date')
    # 2. Menggunakan format tanggal '%Y-%m-%d' (bukan '%d/%m/%Y')
    df['order_date'] = pd.to_datetime(df['order_date'], format='%Y-%m-%d')
    return df

df = load_data()

# Lanjutan kode ini menggunakan nama kolom yang sudah diperbarui
if df is not None:
    # ----------------- SIDEBAR UNTUK FILTER -----------------
    st.sidebar.header("Filter Data:")
    # Menggunakan kolom 'region' dan 'category' yang sesuai dengan data Anda
    region = st.sidebar.multiselect("Pilih Wilayah (Region):", options=df['region'].unique(), default=df['region'].unique())
    category = st.sidebar.multiselect("Pilih Kategori:", options=df['category'].unique(), default=df['category'].unique())
    
    # Query juga disesuaikan dengan nama kolom huruf kecil
    df_selection = df.query("region == @region & category == @category")

    if df_selection.empty:
        st.warning("Tidak ada data yang tersedia untuk filter yang dipilih.")
    else:
        # ----------------- HALAMAN UTAMA -----------------
        st.title("📊 Dasbor Penjualan Superstore")
        st.markdown("---")

        total_sales = int(df_selection['sales'].sum())
        total_profit = int(df_selection['profit'].sum())
        total_orders = df_selection['order_id'].nunique()

        col1, col2, col3 = st.columns(3)
        with col1:
            st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Penjualan</div><div class="kpi-value">${total_sales:,}</div></div>', unsafe_allow_html=True)
        with col2:
            st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Keuntungan</div><div class="kpi-value">${total_profit:,}</div></div>', unsafe_allow_html=True)
        with col3:
            st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Pesanan</div><div class="kpi-value">{total_orders}</div></div>', unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            sales_by_subcategory = df_selection.groupby('sub_category')['sales'].sum().sort_values(ascending=False)
            fig_sales_subcategory = px.bar(sales_by_subcategory, x=sales_by_subcategory.values, y=sales_by_subcategory.index, orientation='h', title="<b>Penjualan per Sub-Kategori</b>", color_discrete_sequence=["#007bff"] * len(sales_by_subcategory), template="plotly_white", labels={'x': 'Total Penjualan', 'y': 'Sub-Kategori'})
            fig_sales_subcategory.update_layout(plot_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_sales_subcategory, use_container_width=True)
        with col2:
            profit_by_category = df_selection.groupby('category')['profit'].sum().sort_values(ascending=True)
            fig_profit_category = px.pie(profit_by_category, values=profit_by_category.values, names=profit_by_category.index, title="<b>Distribusi Keuntungan per Kategori</b>", hole=.3, color_discrete_sequence=px.colors.sequential.Blues_r)
            fig_profit_category.update_traces(textposition='inside', textinfo='percent+label')
            st.plotly_chart(fig_profit_category, use_container_width=True)

        df_selection['month_year'] = df_selection['order_date'].dt.to_period('M').astype(str)
        sales_over_time = df_selection.groupby('month_year')['sales'].sum().reset_index().sort_values('month_year')
        
        fig_sales_over_time = px.line(sales_over_time, x='month_year', y='sales', title="<b>Tren Penjualan Bulanan</b>", template="plotly_white", labels={'month_year': 'Bulan', 'sales': 'Total Penjualan'})
        fig_sales_over_time.update_traces(line=dict(color='#007bff', width=3))
        fig_sales_over_time.update_layout(plot_bgcolor="rgba(0,0,0,0)")
        st.plotly_chart(fig_sales_over_time, use_container_width=True)

        with st.expander("Lihat Detail Data Tabel"):
            st.dataframe(df_selection)