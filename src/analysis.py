"""
Load the CSVs into SQLite, run the KPI queries in sql/02_kpi_queries.sql,
save results to outputs/ and charts to images/.

Run:  python src/analysis.py
"""
import sqlite3, csv, json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.ticker as mt

ROOT = Path(__file__).resolve().parent.parent
DATA, SQL, IMG, OUT = ROOT/"data", ROOT/"sql", ROOT/"images", ROOT/"outputs"
IMG.mkdir(exist_ok=True); OUT.mkdir(exist_ok=True)

con = sqlite3.connect(":memory:")
con.executescript((SQL/"01_schema.sql").read_text())
for table in ["territories", "agents", "agent_monthly"]:
    df = pd.read_csv(DATA/f"{table}.csv").fillna("")
    df.to_sql(table, con, if_exists="append", index=False)

queries = [q.strip() for q in (SQL/"02_kpi_queries.sql").read_text().split(";") if "SELECT" in q]
names = ["q1_yearly_growth", "q2_territory_scorecard", "q3_agent_tiers",
         "q4_agents_to_review", "q5_stockout_impact", "q6_ramp_up"]
res = {}
for name, q in zip(names, queries):
    res[name] = pd.read_sql(q, con)
    res[name].to_csv(OUT/f"{name}.csv", index=False)

# ---------- chart style ----------
NAVY, TEAL, AMBER, GREY, INK = "#1F3A5F", "#2A9D8F", "#E9A23B", "#C9CED6", "#1d2330"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.edgecolor": "#9aa3ad", "axes.titleweight": "bold",
                     "axes.titlesize": 14, "axes.titlelocation": "left", "text.color": INK,
                     "axes.labelcolor": INK, "xtick.color": "#4a5260", "ytick.color": "#4a5260"})
def save(fig, name):
    fig.tight_layout(); fig.savefig(IMG/name, dpi=160, facecolor="white"); plt.close(fig)

# 1. monthly volume trend
mon = pd.read_sql("SELECT month, SUM(txn_count) txns, COUNT(*) agents FROM agent_monthly GROUP BY month", con)
mon["month"] = pd.to_datetime(mon["month"])
fig, ax = plt.subplots(figsize=(10, 4.6))
ax.fill_between(mon["month"], mon["txns"]/1e3, color=TEAL, alpha=.15)
ax.plot(mon["month"], mon["txns"]/1e3, color=TEAL, lw=2.2)
ax.set_title("Monthly network transactions, 2020–2024 (thousands)")
ax.yaxis.set_major_formatter(mt.FuncFormatter(lambda v, _: f"{v:,.0f}K"))
ax2 = ax.twinx(); ax2.plot(mon["month"], mon["agents"], color=NAVY, lw=1.6, ls="--")
ax2.set_ylabel("Active agents", color=NAVY); ax2.spines["top"].set_visible(False)
ax.text(mon["month"].iloc[2], mon["txns"].max()/1e3*0.93, "— transactions", color=TEAL, fontsize=10)
ax.text(mon["month"].iloc[2], mon["txns"].max()/1e3*0.85, "- - active agents", color=NAVY, fontsize=10)
save(fig, "01_monthly_trend.png")

# 2. YoY growth
g = res["q1_yearly_growth"].dropna()
fig, ax = plt.subplots(figsize=(7.5, 4.4))
bars = ax.bar(g["yr"], g["yoy_growth_pct"], color=[NAVY]*len(g), width=.55)
for b, v in zip(bars, g["yoy_growth_pct"]):
    ax.text(b.get_x()+b.get_width()/2, v+0.8, f"{v:.1f}%", ha="center", fontweight="bold")
ax.set_title("Year-over-year transaction growth"); ax.set_yticks([])
ax.spines["left"].set_visible(False)
save(fig, "02_yoy_growth.png")

# 3. territory productivity vs coverage
s = res["q2_territory_scorecard"]
fig, ax = plt.subplots(figsize=(8.5, 5))
col = {"Urban": NAVY, "Semi-urban": TEAL, "Rural": AMBER}
for _, r in s.iterrows():
    ax.scatter(r["agents_per_100k_pop"], r["txn_per_agent_month"], s=r["txns_2024"]/2500,
               color=col[r["area_type"]], alpha=.85, edgecolor="white", lw=1.5)
    ax.annotate(r["territory_name"], (r["agents_per_100k_pop"], r["txn_per_agent_month"]),
                xytext=(9, 6), textcoords="offset points", fontsize=10)
ax.set_xlabel("Coverage: agents per 100K population"); ax.set_ylabel("Productivity: txns per agent / month")
ax.set_title("Territory coverage vs. productivity (2024, bubble = volume)"); ax.margins(x=0.12, y=0.12)
for k, c in col.items(): ax.scatter([], [], color=c, label=k, s=60)
ax.legend(frameon=False, loc="upper right")
save(fig, "03_territory_matrix.png")

# 4. agent tiers (pareto)
t = res["q3_agent_tiers"]
fig, ax = plt.subplots(figsize=(7.5, 4.4))
labels = ["Top 25%", "2nd 25%", "3rd 25%", "Bottom 25%"]
bars = ax.barh(labels[::-1], t["share_of_volume_pct"][::-1], color=[GREY, GREY, TEAL, NAVY])
for b, v in zip(bars, t["share_of_volume_pct"][::-1]):
    ax.text(v+0.6, b.get_y()+b.get_height()/2, f"{v:.1f}% of volume", va="center")
ax.set_title("Share of 2024 volume by agent performance tier"); ax.set_xticks([])
ax.spines["bottom"].set_visible(False)
save(fig, "04_agent_tiers.png")

# 5. stockout impact
so = res["q5_stockout_impact"]
fig, ax = plt.subplots(figsize=(7, 4.2))
bars = ax.bar(so["stockout_band"], so["avg_txn"], color=[TEAL, AMBER, "#C8553D"], width=.55)
for b, v in zip(bars, so["avg_txn"]):
    ax.text(b.get_x()+b.get_width()/2, v+15, f"{v:,.0f}", ha="center", fontweight="bold")
ax.set_title("Avg monthly txns per agent by stock-out days"); ax.set_yticks([])
ax.spines["left"].set_visible(False)
save(fig, "05_stockout_impact.png")

# 6. ramp-up
r = res["q6_ramp_up"]
fig, ax = plt.subplots(figsize=(7.5, 4.2))
ax.plot(r["tenure_month"], r["avg_txn"], marker="o", color=NAVY, lw=2)
ax.set_xlabel("Months since onboarding"); ax.set_title("New agent ramp-up curve")
ax.set_ylabel("Avg monthly txns")
save(fig, "06_ramp_up.png")

# key numbers for README
y = res["q1_yearly_growth"]
top = t.iloc[0]["share_of_volume_pct"]; bottom = t.iloc[3]["share_of_volume_pct"]
summary = {
  "agents_total": int(pd.read_sql("SELECT COUNT(*) c FROM agents", con).c[0]),
  "agent_months": int(pd.read_sql("SELECT COUNT(*) c FROM agent_monthly", con).c[0]),
  "yoy": {r.yr: r.yoy_growth_pct for r in y.itertuples() if pd.notna(r.yoy_growth_pct)},
  "top_quartile_share": top, "bottom_quartile_share": bottom,
  "stockout": dict(zip(so.stockout_band, so.avg_txn)),
  "ramp_m0": float(r.avg_txn.iloc[0]), "ramp_m6": float(r.avg_txn.iloc[min(6, len(r)-1)]),
  "agents_to_review": len(res["q4_agents_to_review"]),
}
(OUT/"summary.json").write_text(json.dumps(summary, indent=2, default=float))
print(json.dumps(summary, indent=2, default=float))
for n in names: print("\n==", n); print(res[n].to_string(index=False))
