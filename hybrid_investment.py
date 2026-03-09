import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from fpdf import FPDF
import datetime

# App Layout
st.set_page_config(page_title="Thusara's Investment Analysis", layout="wide")
st.title("🏠 Real Estate vs. Investment: The Ultimate Reality Check (2026) Devoloped by Thusara Wijesena")

# --- Sidebar Inputs ---
st.sidebar.header("📊 මුලික දත්ත (Inputs)")
initial_cash = st.sidebar.number_input("අතේ ඇති මුදල (LKR)", value=50000000, step=1000000)
years = st.sidebar.slider("කාල සීමාව (අවුරුදු)", 1, 25, 10)
invest_rate = st.sidebar.slider("ආයෝජන පොලී අනුපාතය (%)", 5.0, 20.0, 10.0) / 100
appreciation_rate = st.sidebar.slider("දේපළ මිල වැඩිවීම (%)", 1.0, 15.0, 8.0) / 100
inflation_rate = st.sidebar.slider("වාර්ෂික උද්ධමනය (%)", 1.0, 20.0, 6.0) / 100

st.sidebar.header("⚖️ Taxes & Fees")
invest_tax = st.sidebar.slider("ආයෝජන මත බද්ද (WHT %)", 0.0, 30.0, 10.0) / 100
property_costs = st.sidebar.slider("දේපළ බදු සහ නඩත්තු (%)", 0.0, 5.0, 1.5) / 100

st.sidebar.header("🏠 කුලී විස්තර")
monthly_rent = st.sidebar.number_input("මාසික කුලිය (LKR)", value=90000)
rent_inflation = st.sidebar.slider("කුලී වැඩිවීම (%)", 1.0, 10.0, 5.0) / 100
hybrid_prop_value = st.sidebar.number_input("Hybrid - ඉඩමේ මිල (LKR)", value=30000000)

# --- Calculation Logic ---
data = []
rent_invest = initial_cash
buy_only = initial_cash
hybrid_prop = hybrid_prop_value
hybrid_cash = initial_cash - hybrid_prop_value
current_rent = monthly_rent

for y in range(1, years + 1):
    nominal_face_value = initial_cash * (1 + invest_rate)**y
    
    # Rent & Invest
    for _ in range(12):
        net_gain = (rent_invest * (invest_rate / 12)) * (1 - invest_tax)
        rent_invest += net_gain
        rent_invest -= current_rent
    
    # Buy Only
    buy_only *= (1 + appreciation_rate - property_costs)
    
    # Hybrid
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

# --- PDF Generation Function ---
def create_pdf(df_data, initial, yr, i_rate, a_rate, inf_rate):
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.cell(0, 10, "Financial Analysis Report: Property vs Investment", ln=True, align='C')
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 10, f"Date: {datetime.date.today()}", ln=True, align='R')
    
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, "1. Input Summary", ln=True)
    pdf.set_font("Helvetica", "", 10)
    pdf.cell(0, 8, f"- Initial Cash: LKR {initial:,.2f}", ln=True)
    pdf.cell(0, 8, f"- Analysis Period: {yr} Years", ln=True)
    pdf.cell(0, 8, f"- Investment Rate: {i_rate*100}% | Inflation: {inf_rate*100}%", ln=True)
    pdf.cell(0, 8, f"- Property Appreciation: {a_rate*100}%", ln=True)
    
    pdf.ln(5)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 10, f"2. Final Net Real Worth (Year {yr})", ln=True)
    pdf.set_font("Helvetica", "", 10)
    last_row = df_data.iloc[-1]
    pdf.cell(0, 8, f"- Rent & Invest: LKR {last_row['Rent_Invest_Real']:,}", ln=True)
    pdf.cell(0, 8, f"- Buy Only: LKR {last_row['Buy_Only_Real']:,}", ln=True)
    pdf.cell(0, 8, f"- Hybrid Strategy: LKR {last_row['Hybrid_Real']:,}", ln=True)

    pdf.ln(10)
    pdf.set_font("Helvetica", "I", 8)
    pdf.multi_cell(0, 5, "Note: Real values represent today's purchasing power adjusted for inflation and taxes.")
    
    return pdf.output()

# --- Display Charts ---
col1, col2 = st.columns([2, 1])

with col1:
    st.subheader("📉 Real Purchasing Power Over Time")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Nominal'], name='Nominal Value', line=dict(color='gray', dash='dash')))
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Rent_Invest_Real'], name='Rent & Invest (Real)', line=dict(color='green', width=4)))
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Buy_Only_Real'], name='Buy Only (Real)', line=dict(color='blue', width=4)))
    fig.add_trace(go.Scatter(x=df['Year'], y=df['Hybrid_Real'], name='Hybrid (Real)', line=dict(color='orange', width=4)))
    fig.update_layout(template="plotly_dark", hovermode="x unified")
    st.plotly_chart(fig, use_container_width=True)

with col2:
    st.subheader("📋 Summary Table")
    st.dataframe(df[['Year', 'Rent_Invest_Real', 'Buy_Only_Real', 'Hybrid_Real']].style.format("{:,}"), height=400)
    
    # PDF Download Button
    pdf_bytes = create_pdf(df, initial_cash, years, invest_rate, appreciation_rate, inflation_rate)
    
    st.download_button(
        label="📥 Download PDF Report",
        data=bytes(pdf_bytes),  # 🔴 මෙන්න මේක bytes() වලට හරවන්න
        file_name="Investment_Report.pdf",
        mime="application/pdf",
    )

st.info("💡 **Tip:** Report එකේ තියෙන්නේ ඔක්කොම බදු සහ උද්ධමනය කැපුනාම ඔයාගේ අතට ඇත්තටම ඉතිරි වෙන මුදලයි.")