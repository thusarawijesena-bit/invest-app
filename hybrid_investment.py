import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from fpdf import FPDF
import datetime

# --- App Styling ---
st.set_page_config(page_title="Thusara's Wealth Dashboard", layout="wide", page_icon="🏛️")

# ඇහැට අමාරු නැති සරල CSS එකක් විතරක් දාමු
st.markdown("""
    <style>
    .stMetric { 
        background-color: #f0f2f6; 
        padding: 15px; 
        border-radius: 10px; 
        border-left: 5px solid #00d4ff; 
    }
    /* Dark mode එකේදී metrics පේන්න මෙන්න මේක ඕනේ */
    @media (prefers-color-scheme: dark) {
        .stMetric { background-color: #262730; }
    }
    </style>
    """, unsafe_allow_html=True)

# --- Headers ---
st.title("🏛️ Strategic Investment Dashboard (SL 2026)")
st.subheader(f"Developed By: Thusara Wijesena")

# --- Sidebar Inputs ---
with st.sidebar:
    st.header("📊 Configuration")
    initial_cash = st.number_input("අතේ ඇති මුදල (LKR)", value=50000000, step=1000000)
    years = st.slider("කාල සීමාව (අවුරුදු)", 1, 25, 10)
    
    st.markdown("---")
    invest_rate = st.slider("ආයෝජන පොලී (%)", 5.0, 20.0, 10.0) / 100
    appreciation_rate = st.slider("දේපළ මිල වැඩිවීම (%)", 1.0, 15.0, 8.0) / 100
    inflation_rate = st.slider("වාර්ෂික උද්ධමනය (%)", 1.0, 20.0, 6.0) / 100
    invest_tax = st.slider("WHT Tax (%)", 0.0, 30.0, 10.0) / 100
    property_costs = st.slider("නඩත්තු/බදු (%)", 0.0, 5.0, 1.5) / 100
    
    st.markdown("---")
    st.header("🏠 Rent Details")
    monthly_rent = st.number_input("මාසික කුලිය (LKR)", value=90000)
    rent_inflation = st.slider("කුලී වැඩිවීම (%)", 1.0, 10.0, 5.0) / 100
    hybrid_prop_value = st.number_input("Hybrid - ඉඩමේ මිල (LKR)", value=30000000)

# --- Calculation Logic ---
data = []
rent_invest = initial_cash
buy_only = initial_cash
hybrid_prop = hybrid_prop_value
hybrid_cash = initial_cash - hybrid_prop_value
current_rent = monthly_rent

for y in range(1, years + 1):
    nominal_face_value = initial_cash * (1 + invest_rate)**y
    
    for _ in range(12):
        net_gain = (rent_invest * (invest_rate / 12)) * (1 - invest_tax)
        rent_invest += net_gain
        rent_invest -= current_rent
    
    buy_only *= (1 + appreciation_rate - property_costs)
    hybrid_prop *= (1 + appreciation_rate - property_costs)
    for _ in range(12):
        h_net_gain = (hybrid_cash * (invest_rate / 12)) * (1 - invest_tax)
        hybrid_cash += h_net_gain
        hybrid_cash -= current_rent
    
    total_hybrid = hybrid_prop + hybrid_cash
    current_rent *= (1 + rent_inflation)
    inflation_factor = (1 + inflation_rate) ** y
    
    data.append({
        "Year": y,
        "Nominal": round(nominal_face_value),
        "Rent_Invest_Real": round(rent_invest / inflation_factor),
        "Buy_Only_Real": round(buy_only / inflation_factor),
        "Hybrid_Real": round(total_hybrid / inflation_factor)
    })

df = pd.DataFrame(data)
last_row = df.iloc[-1]

# --- Summary Metrics ---
m1, m2, m3 = st.columns(3)
m1.metric("Rent & Invest (Real)", f"Rs. {last_row['Rent_Invest_Real']:,.0f}")
m2.metric("Buy Only (Real)", f"Rs. {last_row['Buy_Only_Real']:,.0f}")
m3.metric("Hybrid (Real)", f"Rs. {last_row['Hybrid_Real']:,.0f}")

st.divider()

# --- Chart & Table ---
col_chart, col_table = st.columns([2, 1])

with col_chart:
    st.header("📈 Portfolio Growth Projection")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Nominal'], name='Nominal (Face Value)', line=dict(color='gray', width=2, dash='dash')))
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Rent_Invest_Real'], name='Rent & Invest', line=dict(color='#2ecc71', width=4)))
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Buy_Only_Real'], name='Buy Only', line=dict(color='#3498db', width=4)))
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Hybrid_Real'], name='Hybrid Strategy', line=dict(color='#f39c12', width=4)))
    
    fig.update_layout(height=500, margin=dict(l=0, r=0, t=0, b=0), legend=dict(orientation="h", y=1.1))
    st.plotly_chart(fig, use_container_width=True)

with col_table:
    st.header("📋 Data Summary")
    st.dataframe(df[['Year', 'Rent_Invest_Real', 'Buy_Only_Real', 'Hybrid_Real']].style.format("{:,}"), height=400)
    
    # PDF Logic
    def create_pdf(df_data):
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Helvetica", "B", 16)
        pdf.cell(0, 10, "Investment Analysis Report", ln=True, align='C')
        pdf.ln(10)
        pdf.set_font("Helvetica", "", 12)
        pdf.cell(0, 10, f"Date: {datetime.date.today()}", ln=True)
        pdf.cell(0, 10, f"Final Net Real Worth: LKR {df_data.iloc[-1]['Rent_Invest_Real']:,}", ln=True)
        return pdf.output()

    pdf_bytes = create_pdf(df)
    st.download_button(label="📥 Download PDF Report", data=bytes(pdf_bytes), file_name="Invest_Report.pdf", mime="application/pdf", use_container_width=True)