from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
OUTPUTS = ROOT / "outputs"

def load_data():
    users = pd.read_csv(DATA / "users.csv", parse_dates=["signup_date"])
    payments = pd.read_csv(DATA / "payments.csv", parse_dates=["payment_date"])
    events = pd.read_csv(DATA / "events.csv", parse_dates=["event_date"])
    return users, payments, events

def compute_kpis(users, payments):
    successful = payments[payments["payment_status"] == "Success"].copy()
    revenue = successful["amount_usd"].sum()
    payer_count = successful["user_id"].nunique()
    total_users = users["user_id"].nunique()
    return {
        "users": int(total_users),
        "payers": int(payer_count),
        "payer_conversion_rate": payer_count / total_users,
        "revenue_usd": revenue,
        "arpu_usd": revenue / total_users,
        "arppu_usd": revenue / payer_count if payer_count else 0,
        "day_7_retention": users["retained_day_7"].mean(),
    }

def segment_performance(users, payments):
    successful = payments[payments["payment_status"] == "Success"]
    revenue_by_user = successful.groupby("user_id", as_index=False)["amount_usd"].sum()
    revenue_by_user = revenue_by_user.rename(columns={"amount_usd": "revenue_usd"})
    df = users.merge(revenue_by_user, on="user_id", how="left")
    df["revenue_usd"] = df["revenue_usd"].fillna(0)
    return (
        df.groupby(["region", "acquisition_channel", "lifecycle_segment"], as_index=False)
        .agg(
            users=("user_id", "nunique"),
            payers=("is_payer", "sum"),
            revenue_usd=("revenue_usd", "sum"),
            day_7_retention=("retained_day_7", "mean"),
        )
        .assign(
            payer_conversion_rate=lambda x: x["payers"] / x["users"],
            arpu_usd=lambda x: x["revenue_usd"] / x["users"],
            arppu_usd=lambda x: np.where(x["payers"] > 0, x["revenue_usd"] / x["payers"], 0),
        )
        .sort_values("revenue_usd", ascending=False)
    )

def funnel(events):
    order = ["store_view", "offer_click", "checkout_start", "purchase_success"]
    counts = events.groupby("event_name")["user_id"].nunique().reindex(order).fillna(0).astype(int)
    result = pd.DataFrame({"stage": order, "users": counts.values})
    result["conversion_from_previous"] = result["users"] / result["users"].shift(1)
    result.loc[0, "conversion_from_previous"] = 1.0
    return result

def ab_test(users):
    summary = users.groupby("experiment_group").agg(users=("user_id", "count"), payers=("is_payer", "sum"))
    summary["conversion_rate"] = summary["payers"] / summary["users"]
    control = summary.loc["Control"]
    treatment = summary.loc["Treatment"]
    p_pool = (control["payers"] + treatment["payers"]) / (control["users"] + treatment["users"])
    se = np.sqrt(p_pool * (1 - p_pool) * (1 / control["users"] + 1 / treatment["users"]))
    lift = treatment["conversion_rate"] - control["conversion_rate"]
    z_score = lift / se if se > 0 else np.nan
    return summary.reset_index(), {
        "absolute_lift": float(lift),
        "relative_lift": float(lift / control["conversion_rate"]),
        "z_score": float(z_score),
        "significant_at_95pct": bool(abs(z_score) >= 1.96),
    }

def main():
    OUTPUTS.mkdir(exist_ok=True)
    users, payments, events = load_data()
    kpis = compute_kpis(users, payments)
    segments = segment_performance(users, payments)
    funnel_df = funnel(events)
    experiment_summary, experiment_result = ab_test(users)
    pd.DataFrame([kpis]).to_csv(OUTPUTS / "kpis.csv", index=False)
    segments.to_csv(OUTPUTS / "segment_performance.csv", index=False)
    funnel_df.to_csv(OUTPUTS / "funnel.csv", index=False)
    experiment_summary.to_csv(OUTPUTS / "experiment_summary.csv", index=False)
    print("Core KPIs")
    for key, value in kpis.items():
        print(f"{key}: {value}")
    print("\nA/B Test")
    for key, value in experiment_result.items():
        print(f"{key}: {value}")

if __name__ == "__main__":
    main()
