import sys
from pathlib import Path

sys.path.append(str(Path(__file__).resolve().parent.parent))

import pandas as pd
import requests
import streamlit as st

from alerts.alert_manager import generate_alerts

API_URL = "http://127.0.0.1:8000/api"

st.set_page_config(page_title="AI Quality Monitor", page_icon="🤖", layout="wide")

st.markdown(
    """
    <style>
    html, body, [class*="css"] { font-size: 18px; }
    h1 { font-size: 3rem !important; }
    h2, h3 { font-size: 1.8rem !important; }
    [data-testid="stMetricValue"] { font-size: 2.2rem !important; }
    [data-testid="stMetricLabel"] p { font-size: 1.1rem !important; }
    [data-testid="stDataFrame"] { font-size: 16px; }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(ttl=10)
def fetch(endpoint: str):
    response = requests.get(f"{API_URL}/{endpoint}", timeout=20)
    response.raise_for_status()
    return response.json()


st.title("🤖 AI Quality Monitor")
st.markdown("Monitor AI application quality, performance, cost and reliability.")

if st.button("🔄 Refresh data"):
    st.cache_data.clear()
    st.rerun()

st.divider()

# ---------------- Load data ----------------
try:
    metrics = fetch("metrics")
    df = pd.DataFrame(fetch("requests")["data"])
except Exception as e:
    st.error(f"Unable to load data from FastAPI. Is the backend running? ({e})")
    st.stop()

if df.empty:
    st.warning("No data found. Run: python -m database.load_data")
    st.stop()

df["timestamp"] = pd.to_datetime(df["timestamp"])
ok_df = df[df["success"] == True]  # noqa: E712

# ---------------- KPIs ----------------
# ---------------- KPIs ----------------
r1c1, r1c2, r1c3 = st.columns(3)
r1c1.metric("Total Requests", metrics["total_requests"])
r1c2.metric("Success Rate", f'{metrics["success_rate"]}%')
r1c3.metric("Avg Quality", f'{metrics["average_quality"]:.2f}')

r2c1, r2c2, r2c3 = st.columns(3)
r2c1.metric("Avg Latency", f'{metrics["average_latency_ms"]:.0f} ms')
r2c2.metric("Hallucination Rate", f'{metrics["hallucination_rate"]}%')
r2c3.metric("Total Cost", f'${metrics["total_cost"]:.4f}')

st.subheader("🧠 AI Evaluation")
e1, e2, e3, e4 = st.columns(4)
e1.metric("Relevance", f'{metrics["average_relevance"]:.2f}')
e2.metric("Correctness", f'{metrics["average_correctness"]:.2f}')
e3.metric("Faithfulness", f'{metrics["average_faithfulness"]:.2f}')
e4.metric("Hallucination Rate", f'{metrics["hallucination_rate"]}%')

# ---------------- Alerts ----------------
st.divider()
st.subheader("🚨 Quality Alerts")

alerts = generate_alerts(df)

if alerts.empty:
    st.success("No active quality alerts.")
else:
    counts = alerts["Type"].value_counts()
    cols = st.columns(len(counts))
    for col, (name, count) in zip(cols, counts.items()):
        col.metric(name, int(count))
    st.dataframe(alerts.head(100))
    if len(alerts) > 100:
        st.caption(f"Showing first 100 of {len(alerts)} alerts.")

# ---------------- Charts ----------------
st.divider()

daily = (
    ok_df.set_index("timestamp")[["quality_score", "latency_ms"]]
    .resample("D")
    .mean()
    .dropna()
)

left, right = st.columns(2)
with left:
    st.subheader("📈 Quality Over Time (daily avg)")
    st.line_chart(daily["quality_score"])
with right:
    st.subheader("⚡ Latency Over Time (daily avg, ms)")
    st.line_chart(daily["latency_ms"])

left, right = st.columns(2)
with left:
    st.subheader("🤖 Model Performance (avg quality)")
    st.bar_chart(ok_df.groupby("model")["quality_score"].mean())
with right:
    st.subheader("💰 Cost by Model")
    st.bar_chart(df.groupby("model")["cost"].sum())

st.subheader("📊 Request Status")
st.bar_chart(df["status"].value_counts())

# ---------------- Model comparison ----------------
st.divider()
st.subheader("🤖 Model Comparison")

model_metrics = (
    df.groupby("model")
    .agg(
        requests=("request_id", "count"),
        avg_quality=("quality_score", "mean"),
        avg_latency_ms=("latency_ms", "mean"),
        avg_hallucination=("hallucination", "mean"),
        total_cost=("cost", "sum"),
    )
    .round(4)
)
st.dataframe(model_metrics)

# ---------------- Logs ----------------
st.divider()
st.subheader("📋 AI Request Logs")

selected = st.selectbox("Filter by model", ["All"] + sorted(df["model"].dropna().unique().tolist()))
view = df if selected == "All" else df[df["model"] == selected]

log_columns = [
    "request_id", "timestamp", "model", "latency_ms", "total_tokens", "cost",
    "quality_score", "relevance", "faithfulness", "hallucination", "success", "status",
]
st.dataframe(view[[c for c in log_columns if c in view.columns]])

st.subheader("🧠 Detailed AI Evaluation")
eval_columns = [
    "request_id", "user_prompt", "response", "relevance", "correctness",
    "faithfulness", "hallucination", "quality_score",
]
st.dataframe(view[[c for c in eval_columns if c in view.columns]])