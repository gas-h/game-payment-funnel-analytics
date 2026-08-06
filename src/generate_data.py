from pathlib import Path
import pandas as pd
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)

rng = np.random.default_rng(42)
n_users = 5000
regions = np.array(["CN", "JP", "US", "KR", "EU"])
channels = np.array(["Organic", "Social", "Search", "Influencer", "Referral"])
segments = np.array(["New", "Returning", "High-Value"])
users = pd.DataFrame({
    "user_id": np.arange(1, n_users + 1),
    "region": rng.choice(regions, n_users, p=[0.34, 0.18, 0.18, 0.12, 0.18]),
    "acquisition_channel": rng.choice(channels, n_users, p=[0.28, 0.22, 0.18, 0.17, 0.15]),
    "lifecycle_segment": rng.choice(segments, n_users, p=[0.48, 0.40, 0.12]),
    "experiment_group": rng.choice(["Control", "Treatment"], n_users),
    "signup_date": pd.Timestamp("2026-01-01") + pd.to_timedelta(rng.integers(0, 90, n_users), unit="D"),
})
base_prob = (
    0.07
    + users["region"].map({"CN": 0.02, "JP": 0.025, "US": 0.01, "KR": 0.018, "EU": 0.0}).to_numpy()
    + users["acquisition_channel"].map({"Organic": 0.015, "Social": 0.0, "Search": 0.01, "Influencer": 0.02, "Referral": 0.012}).to_numpy()
    + users["lifecycle_segment"].map({"New": -0.015, "Returning": 0.02, "High-Value": 0.18}).to_numpy()
    + (users["experiment_group"].eq("Treatment").to_numpy() * 0.012)
)
users["is_payer"] = rng.binomial(1, np.clip(base_prob, 0.01, 0.55))
users["days_active_30"] = np.clip(rng.poisson(users["lifecycle_segment"].map({"New": 6, "Returning": 12, "High-Value": 20}).to_numpy()), 1, 30)
users["retained_day_7"] = rng.binomial(1, np.clip(0.22 + users["lifecycle_segment"].map({"New": 0.0, "Returning": 0.18, "High-Value": 0.32}).to_numpy() + users["is_payer"].to_numpy() * 0.08, 0, 0.95))

payment_rows = []
order_id = 1
for row in users.itertuples(index=False):
    if row.is_payer:
        order_count = max(1, rng.poisson({"New": 1.0, "Returning": 1.8, "High-Value": 4.2}[row.lifecycle_segment]))
        for _ in range(order_count):
            amount = float(rng.choice([0.99, 4.99, 9.99, 14.99, 29.99, 49.99, 99.99]))
            payment_rows.append({
                "order_id": order_id,
                "user_id": row.user_id,
                "payment_date": row.signup_date + pd.to_timedelta(int(rng.integers(0, 30)), unit="D"),
                "amount_usd": amount,
                "payment_status": rng.choice(["Success", "Failed"], p=[0.96, 0.04]),
            })
            order_id += 1

events = []
event_id = 1
for row in users.itertuples(index=False):
    viewed = rng.random() < 0.72
    clicked = viewed and rng.random() < 0.42
    checkout = clicked and rng.random() < 0.46
    purchased = bool(row.is_payer)
    for event_name, flag in [("store_view", viewed), ("offer_click", clicked), ("checkout_start", checkout), ("purchase_success", purchased)]:
        if flag:
            events.append({
                "event_id": event_id,
                "user_id": row.user_id,
                "event_name": event_name,
                "event_date": row.signup_date + pd.to_timedelta(int(rng.integers(0, 30)), unit="D"),
            })
            event_id += 1

users.to_csv(DATA / "users.csv", index=False)
pd.DataFrame(payment_rows).to_csv(DATA / "payments.csv", index=False)
pd.DataFrame(events).to_csv(DATA / "events.csv", index=False)
print(f"Generated {len(users):,} users, {len(payment_rows):,} payments, and {len(events):,} events.")
