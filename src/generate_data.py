"""
Generate a SIMULATED retail agent network dataset.

All names and numbers are synthetic. The structure is modeled on how
mobile-financial-services and telecom retail networks are typically run
(territories -> distribution houses -> agents/retail points), so the
analysis techniques carry over to real data.

Run:  python src/generate_data.py
"""
import csv, random, math
from datetime import date
from pathlib import Path

random.seed(42)
OUT = Path(__file__).resolve().parent.parent / "data"
OUT.mkdir(exist_ok=True)

TERRITORIES = [
    # id, name, type, base monthly txn per agent, yearly growth, population (k)
    ("T01", "North Hub",    "Urban",      1450, 0.22, 2100),
    ("T02", "Harbor City",  "Urban",      1380, 0.25, 1850),
    ("T03", "East Valley",  "Semi-urban",  980, 0.30,  920),
    ("T04", "River Delta",  "Rural",       640, 0.38,  780),
    ("T05", "Hill Region",  "Rural",       520, 0.18,  610),
    ("T06", "Lake District","Semi-urban",  870, 0.27,  850),
]
AGENT_TYPES = ["Retailer", "Pharmacy", "Grocery", "Mobile Shop", "Kiosk"]
MONTHS = [date(y, m, 1) for y in range(2020, 2025) for m in range(1, 13)]

def write(name, header, rows):
    with open(OUT / name, "w", newline="") as f:
        w = csv.writer(f); w.writerow(header); w.writerows(rows)

write("territories.csv",
      ["territory_id", "territory_name", "area_type", "population_k"],
      [(t[0], t[1], t[2], t[5]) for t in TERRITORIES])

agents, txns = [], []
aid = 1000
for t_id, t_name, t_type, base, growth, pop in TERRITORIES:
    n_start = int(pop / 22)                      # starting footprint
    n_end = int(n_start * (1.9 if t_type == "Rural" else 1.45))
    for i in range(n_end):
        aid += 1
        onboard_idx = 0 if i < n_start else random.randint(6, 52)
        quality = random.lognormvariate(0, 0.45)  # some agents far better than others
        churned = random.random() < 0.07
        churn_idx = random.randint(onboard_idx + 6, 59) if churned and onboard_idx < 50 else None
        agents.append((f"A{aid}", t_id, random.choice(AGENT_TYPES),
                       MONTHS[onboard_idx].isoformat(),
                       MONTHS[churn_idx].isoformat() if churn_idx else "",
                       "Inactive" if churn_idx else "Active"))
        for m_idx, m in enumerate(MONTHS):
            if m_idx < onboard_idx or (churn_idx and m_idx >= churn_idx):
                continue
            tenure = m_idx - onboard_idx
            ramp = min(1.0, 0.35 + tenure * 0.11)            # new agents ramp up
            yrs = m_idx / 12
            yearly = (1 + growth * math.exp(-0.28 * yrs)) ** yrs   # growth slows over time
            season = 1 + 0.12 * math.sin((m.month - 3) / 12 * 2 * math.pi) \
                       + (0.18 if m.month in (4, 6) else 0)      # festival peaks
            stockout_days = max(0, int(random.gauss(2.2 if t_type == "Rural" else 1.1, 1.3)))
            lost = 1 - 0.035 * stockout_days                     # each stock-out day loses sales
            cnt = max(0, int(base * quality * ramp * yearly * season * lost * random.uniform(0.88, 1.12)))
            avg_ticket = round(random.uniform(18, 26) * (1.15 if t_type == "Urban" else 1.0), 2)
            txns.append((f"A{aid}", m.isoformat(), cnt, round(cnt * avg_ticket, 2), stockout_days))

write("agents.csv", ["agent_id", "territory_id", "agent_type", "onboard_month", "churn_month", "status"], agents)
write("agent_monthly.csv", ["agent_id", "month", "txn_count", "txn_value_usd", "stockout_days"], txns)
print(f"territories={len(TERRITORIES)} agents={len(agents)} agent-months={len(txns)}")
