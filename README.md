# Game Payment Funnel & Growth Analytics

A portfolio project demonstrating **Python, SQL, payment-funnel analysis, user segmentation, experimentation, and dashboarding** using fully synthetic game-user and payment data.

> **Data note:** All records are synthetic and contain no real user, company, or confidential information.

## Business Questions

- Where do users drop off in the payment funnel?
- Which regions, acquisition channels, and lifecycle segments generate the most revenue?
- How do payer conversion, ARPU, ARPPU, and Day-7 retention differ across segments?
- Did a simulated promotional treatment improve payment conversion?
- Which user groups should receive targeted growth or retention actions?

## Dataset

- `users.csv` - region, acquisition channel, lifecycle segment, experiment group, retention
- `payments.csv` - payment amount, status, and date
- `events.csv` - store view, offer click, checkout start, purchase success

Current sample:

- **5,000 users**
- **1,434 payment records**
- **6,423 funnel events**

## Key Metrics

- Payer conversion rate
- ARPU and ARPPU
- Revenue by region, channel, and lifecycle segment
- Day-7 retention
- Funnel conversion and drop-off
- Promotional A/B-test lift

## Repository Structure

```text
game-payment-funnel-analytics/
|-- data/
|-- dashboard/app.py
|-- outputs/
|-- sql/metrics.sql
|-- src/analysis.py
|-- src/generate_data.py
|-- requirements.txt
`-- README.md
```

## Quick Start

```bash
python -m venv .venv
pip install -r requirements.txt
python src/analysis.py
streamlit run dashboard/app.py
```

## Resume Bullet

Built a reproducible Python and SQL analytics workflow using synthetic game-user, behavioral, and payment data; calculated payer conversion, ARPU, ARPPU, retention, and funnel drop-off metrics across lifecycle, region, channel, and user segments.

## Next Improvements

- Add first-purchase latency and repeat-purchase cohorts
- Add country-level pricing and payment-method failure analysis
- Add experiment confidence intervals and power analysis
- Add an LLM-assisted anomaly-summary module
- Deploy the Streamlit dashboard
