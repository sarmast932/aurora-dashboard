cat > dashboard.py << 'ENDOFFILE'
import streamlit as st
import requests
import pandas as pd
import os

API_URL = os.getenv("AURORA_API_URL", "http://localhost:8000")

@st.cache_data(ttl=60)
def load_data():
    resp = requests.get(f"{API_URL}/predictions", timeout=10)
    return resp.json()

st.set_page_config(page_title="AURORA Dashboard", layout="wide")
st.title("🏦 AURORA - پلتفرم تحلیل اختیار معامله")

data = load_data()
preds = data.get("predictions", [])
market_ts = data.get("market_trend_strength", 0)
S = data.get("underlying_price", 0)

col1, col2, col3 = st.columns(3)
col1.metric("قیمت پایه", f"{S:,.0f} ریال")
col2.metric("روند بازار", f"{market_ts:.4f}")
col3.metric("تعداد قراردادها", len(preds))

df = pd.DataFrame(preds)
df["Prob3D"] = df["Prob_3D"].apply(lambda x: f"{x:.2%}")
df["Mkt (T)"] = df["market_price"].apply(lambda x: f"{x/10:,.0f}")
df["Action"] = df["action"]
df["DTE"] = df["days_to_expiry"]
df["RProfit (T)"] = df["realistic_profit_toman"].apply(lambda x: f"{x/10:,.0f}")
df = df.sort_values("Final_Score", ascending=False)

st.dataframe(df[["contract_id", "Action", "DTE", "Mkt (T)", "RProfit (T)", "Prob3D"]], use_container_width=True)
ENDOFFILE