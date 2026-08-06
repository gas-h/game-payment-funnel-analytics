from pathlib import Path
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"

st.set_page_config(page_title="Game Payment Analytics", layout="wide")
st.title("Game Payment Funnel & Growth Analytics")
st.caption("Synthetic data only - no real user or company information.")

users = pd.read_csv(DATA / "users.csv")
payments = pd.read_csv(DATA / "payments.csv")
events = pd.read_csv(DATA / "events.csv")

successful = payments[payments["payment_status"] == "Success"]
revenue_by_user = successful.groupby("user_id", as_index=False)["amount_usd"].sum().rename(columns={"amount_usd": "revenue_usd"})
df = users.merge(revenue_by_user, on="user_id", how="left")
df["revenue_usd"] = df["revenue_usd"].fillna(0)

regions = st.sidebar.multiselect("Region", sorted(df["region"].unique()), default=sorted(df["region"].unique()))
channels = st.sidebar.multiselect("Acquisition channel", sorted(df["acquisition_channel"].unique()), default=sorted(df["acquisition_channel"].unique()))
segments = st.sidebar.multiselect("Lifecycle segment", sorted(df["lifecycle_segment"].unique()), default=sorted(df["lifecycle_segment"].unique()))

filtered = df[df["region"].isin(regions) & df["acquisition_channel"].isin(channels) & df["lifecycle_segment"].isin(segments)]
users_count = filtered["user_id"].nunique()
payers = int(filtered["is_payer"].sum())
revenue = filtered["revenue_usd"].sum()
conversion = payers / users_count if users_count else 0
arpu = revenue / users_count if users_count else 0
arppu = revenue / payers if payers else 0

c1, c2, c3, c4 = st.columns(4)
c1.metric("Users", f"{users_count:,}")
c2.metric("Payer conversion", f"{conversion:.2%}")
c3.metric("ARPU", f"${arpu:,.2f}")
c4.metric("ARPPU", f"${arppu:,.2f}")

st.subheader("Revenue by lifecycle segment")
segment_revenue = filtered.groupby("lifecycle_segment", as_index=False)["revenue_usd"].sum().sort_values("revenue_usd", ascending=False)
st.bar_chart(segment_revenue.set_index("lifecycle_segment"))

st.subheader("Payment funnel")
funnel_order = ["store_view", "offer_click", "checkout_start", "purchase_success"]
eligible_users = set(filtered["user_id"])
funnel = events[events["user_id"].isin(eligible_users)].groupby("event_name")["user_id"].nunique().reindex(funnel_order).fillna(0).astype(int)
st.bar_chart(funnel)

st.subheader("Segment performance")
segment_table = filtered.groupby(["region", "acquisition_channel", "lifecycle_segment"], as_index=False).agg(users=("user_id", "nunique"), payers=("is_payer", "sum"), revenue_usd=("revenue_usd", "sum"), day_7_retention=("retained_day_7", "mean"))
segment_table["payer_conversion_rate"] = segment_table["payers"] / segment_table["users"]
segment_table["arpu_usd"] = segment_table["revenue_usd"] / segment_table["users"]
st.dataframe(segment_table.sort_values("revenue_usd", ascending=False), use_container_width=True)
