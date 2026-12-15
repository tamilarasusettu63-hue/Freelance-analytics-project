"""Freelance analytics project: discount & profit analysis for a (synthetic) online retailer.
Run: python analysis.py  -> regenerates data, SQL outputs, charts, report and LinkedIn image."""
import numpy as np, pandas as pd, sqlite3, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch

rng = np.random.default_rng(42)
N = 6000
# ---------- 1. Synthetic dataset (clearly labelled; swap with Kaggle / data.gov.in data) ----------
month_w = np.array([6,6,7,7,7,8,8,9,10,14,15,12], float); month_w /= month_w.sum()
months = rng.choice(np.arange(1,13), N, p=month_w)
days = rng.integers(1,28,N)
dates = pd.to_datetime(dict(year=2025, month=months, day=days))
cats = {"Electronics":(8000,0.78,0.09),"Fashion":(1500,0.55,0.16),"Home & Kitchen":(2500,0.62,0.07),
        "Beauty":(900,0.50,0.05),"Books":(450,0.70,0.03)}
cat = rng.choice(list(cats), N, p=[.2,.28,.2,.17,.15])
df = pd.DataFrame({
 "order_id": np.arange(10001,10001+N),
 "order_date": dates.dt.strftime("%Y-%m-%d"),
 "customer_id": rng.integers(1,2200,N),
 "region": rng.choice(["South","North","West","East"],N,p=[.34,.28,.25,.13]),
 "category": cat,
 "channel": rng.choice(["Website","Mobile App","Marketplace"],N,p=[.3,.45,.25]),
})
df["quantity"] = rng.choice([1,2,3,4],N,p=[.62,.24,.10,.04])
df["unit_price"] = [round(cats[c][0]*rng.uniform(.6,1.5)) for c in cat]
df["cost_ratio"] = [cats[c][1] for c in cat]
# Heavier discounts in Fashion/Marketplace
disc_opts = np.array([0,5,10,20,30])
df["discount_pct"] = [rng.choice(disc_opts,p=[.2,.2,.2,.2,.2] if (c=="Fashion" or ch=="Marketplace") else [.45,.25,.2,.07,.03])
                      for c,ch in zip(df.category,df.channel)]
df["returned"] = (rng.random(N) < [cats[c][2] for c in cat]).astype(int)
df.to_csv("data/orders.csv", index=False)

# ---------- 2. SQL layer (SQLite) ----------
con = sqlite3.connect(":memory:")
df.to_sql("orders", con, index=False)
queries = open("sql/queries.sql").read().split("-- name:")[1:]
res = {}
for q in queries:
    name, sql = q.split("\n",1)
    res[name.strip()] = pd.read_sql(sql, con)
    res[name.strip()].to_csv(f"outputs/{name.strip()}.csv", index=False)

# ---------- 3. Pandas analysis ----------
d = df[df.returned==0].copy()
d["revenue"] = d.quantity*d.unit_price*(1-d.discount_pct/100)
d["profit"]  = d.revenue - d.quantity*d.unit_price*d.cost_ratio
d["month"]   = pd.to_datetime(d.order_date).dt.month
total_rev, total_profit = d.revenue.sum(), d.profit.sum()
margin = total_profit/total_rev*100
ret_rate = df.returned.mean()*100
monthly = d.groupby("month")[["revenue","profit"]].sum()
bydisc = d.groupby("discount_pct").agg(revenue=("revenue","sum"),profit=("profit","sum"),orders=("order_id","count"))
bydisc["margin_pct"] = bydisc.profit/bydisc.revenue*100
bycat = d.groupby("category").agg(revenue=("revenue","sum"),profit=("profit","sum"))
bycat["margin_pct"] = bycat.profit/bycat.revenue*100
bych = d.groupby("channel").agg(revenue=("revenue","sum"),profit=("profit","sum")); bych["margin_pct"]=bych.profit/bych.revenue*100
deep = d[d.discount_pct>=20]; deep_share = deep.revenue.sum()/total_rev*100
deep_profit_share = deep.profit.sum()/total_profit*100
cust_orders = df.groupby("customer_id").size(); repeat = (cust_orders>1).mean()*100
q4 = monthly.loc[10:12,"revenue"].sum()/total_rev*100
best_cat = bycat.margin_pct.idxmax(); worst_cat = bycat.margin_pct.idxmin()
m0, m30 = bydisc.loc[0,"margin_pct"], bydisc.loc[30,"margin_pct"]

C = {"blue":"#1F4E79","teal":"#2A9D8F","red":"#E76F51","grey":"#6B7280"}
plt.rcParams.update({"font.family":"DejaVu Sans","axes.spines.top":False,"axes.spines.right":False})
names = ["Jan","Feb","Mar","Apr","May","Jun","Jul","Aug","Sep","Oct","Nov","Dec"]
fig,ax = plt.subplots(figsize=(8,4.2))
ax.plot(names, monthly.revenue/1e6, marker="o", color=C["blue"], label="Revenue")
ax.plot(names, monthly.profit/1e6, marker="o", color=C["teal"], label="Profit")
ax.set_ylabel("₹ million"); ax.set_title("Monthly revenue and profit (2025, net of returns)"); ax.legend(frameon=False)
fig.tight_layout(); fig.savefig("charts/monthly_trend.png",dpi=150); plt.close()

fig,ax = plt.subplots(figsize=(8,4.2))
cols = [C["teal"] if m>=10 else C["red"] if m<5 else C["grey"] for m in bydisc.margin_pct]
ax.bar([f"{x}%" for x in bydisc.index], bydisc.margin_pct, color=cols)
for i,v in enumerate(bydisc.margin_pct): ax.text(i,v+.5,f"{v:.1f}%",ha="center",fontsize=9)
ax.set_xlabel("Discount given"); ax.set_ylabel("Profit margin (%)"); ax.set_title("Deeper discounts erode margin")
fig.tight_layout(); fig.savefig("charts/margin_by_discount.png",dpi=150); plt.close()

fig,ax = plt.subplots(figsize=(8,4.2))
s = bycat.sort_values("profit")
ax.barh(s.index, s.profit/1e6, color=C["blue"])
ax.set_xlabel("Profit (₹ million)"); ax.set_title("Profit by category")
fig.tight_layout(); fig.savefig("charts/profit_by_category.png",dpi=150); plt.close()

# ---------- 4. Report ----------
lakh = lambda v: f"₹{v/1e7:.2f} crore"
report = f"""# Discount & Profit Analysis – Online Retailer (2025)

> **Summary:** Analysed {len(df):,} orders from a synthetic Indian online retailer to find where discounts help or hurt profit.
> Finding: deep discounts (≥20%) bring {deep_share:.0f}% of revenue but only {deep_profit_share:.0f}% of profit, so a capped-discount policy is recommended.

## 1. Business problem
The (fictional) client runs sales across Website, Mobile App and Marketplace and gives frequent discounts. They asked: *Which discounts are worth it, and where is profit leaking?*

## 2. Data
`data/orders.csv` – {len(df):,} orders, 11 columns (order, date, customer, region, category, channel, quantity, price, discount, cost ratio, returned).
**Note:** data is synthetic (generated by `analysis.py`, seed 42) so the project is reproducible. The same pipeline works on a Kaggle or data.gov.in dataset.

## 3. Method
1. Cleaned and modelled data; excluded returned orders from revenue ({ret_rate:.1f}% of orders returned).
2. SQL (`sql/queries.sql`): monthly trend, margin by discount, category ranking, window-function ranking, repeat customers.
3. Python (pandas, matplotlib) for charts and KPIs.
4. Basic statistics: margin = profit / revenue; share-of-total comparisons.

## 4. Key metrics
| Metric | Value |
|---|---|
| Net revenue | {lakh(total_rev)} |
| Net profit | {lakh(total_profit)} |
| Overall margin | {margin:.1f}% |
| Return rate | {ret_rate:.1f}% |
| Repeat-customer share | {repeat:.0f}% |
| Q4 (Oct–Dec) share of revenue | {q4:.0f}% |

## 5. Findings
1. **Discounts erode margin:** margin falls from {m0:.1f}% (no discount) to {m30:.1f}% at 30% off.
2. **Deep discounts are inefficient:** orders with ≥20% discount give {deep_share:.0f}% of revenue but {deep_profit_share:.0f}% of profit.
3. **Category gap:** {best_cat} has the best margin ({bycat.margin_pct.max():.1f}%); {worst_cat} the weakest ({bycat.margin_pct.min():.1f}%).
4. **Seasonality:** Q4 delivers {q4:.0f}% of annual revenue – stock and ad budget should be planned around it.
5. **Channel:** margins by channel – {", ".join(f"{k} {v:.1f}%" for k,v in bych.margin_pct.items())}.

![Monthly trend](charts/monthly_trend.png)
![Margin by discount](charts/margin_by_discount.png)
![Profit by category](charts/profit_by_category.png)

## 6. Recommendations
- Cap discounts at 10% for low-margin categories ({worst_cat}) and review the 20–30% tiers.
- Run deep-discount promotions only in Q4 peak or for clearance.
- Reduce returns in the highest-return category (see `outputs/return_rate_by_category.csv`).
- Convert one-time buyers with loyalty offers instead of blanket discounts.

## 7. Limitations & next steps
Synthetic data; no customer-lifetime-value model; next: A/B test discount caps, build a Power BI dashboard (PL-300 practice).

## 8. Tools
SQL (SQLite) · Python (pandas, matplotlib) · Markdown reporting
"""
open("REPORT.md","w").write(report)

# ---------- 5. LinkedIn image (1080x1080) ----------
fig = plt.figure(figsize=(10.8,10.8),dpi=100); fig.patch.set_facecolor("#0F2A43")
fig.text(.06,.92,"FREELANCE ANALYTICS PROJECT",color="#8FD3C8",fontsize=15,weight="bold")
fig.text(.06,.84,"Do bigger discounts\nmean bigger profit?",color="white",fontsize=36,weight="bold",va="top",linespacing=1.15)
kp = [(f"{len(df):,}","orders analysed"),(f"{margin:.1f}%","overall margin"),(f"{deep_share:.0f}% → {deep_profit_share:.0f}%","revenue vs profit share\nof ≥20% discounts")]
for i,(v,l) in enumerate(kp):
    x = .06+i*.305
    fig.patches.append(FancyBboxPatch((x,.52),.28,.15,boxstyle="round,pad=0.005,rounding_size=0.015",transform=fig.transFigure,fc="#17405F",ec="none"))
    fig.text(x+.14,.625,v,color="white",fontsize=24 if i<2 else 21,weight="bold",ha="center")
    fig.text(x+.14,.55,l,color="#B9C7D4",fontsize=11,ha="center",va="center")
ax = fig.add_axes([.1,.13,.82,.30]); ax.set_facecolor("#0F2A43")
ax.bar([f"{x}%" for x in bydisc.index], bydisc.margin_pct, color=[C["teal"] if m>=10 else C["red"] for m in bydisc.margin_pct])
for i,v in enumerate(bydisc.margin_pct): ax.text(i,v+.6,f"{v:.1f}%",ha="center",color="white",fontsize=12)
ax.set_title("Profit margin by discount level",color="white",fontsize=14,loc="left")
ax.tick_params(colors="white"); ax.set_yticks([]); 
for s_ in ["left","bottom"]: ax.spines[s_].set_color("#486581")
fig.text(.06,.05,"SQL · Python · pandas   |   Full project on my GitHub",color="#8FD3C8",fontsize=13)
fig.savefig("linkedin/linkedin_post.png",dpi=100,facecolor=fig.get_facecolor()); plt.close()

caption = f"""📊 Finished a freelance-style analytics project: Do bigger discounts mean bigger profit?

I analysed {len(df):,} orders from a (synthetic) Indian online retailer using SQL + Python.

What I found:
▪️ Margin drops from {m0:.1f}% (no discount) to {m30:.1f}% at 30% off
▪️ Discounts of 20%+ bring {deep_share:.0f}% of revenue but only {deep_profit_share:.0f}% of profit
▪️ Q4 delivers {q4:.0f}% of yearly revenue, so plan stock and ads around it

My recommendation: cap discounts for low-margin categories and keep deep offers for peak season or clearance.

Skills practised: SQL (window functions), pandas, data storytelling, business recommendations.
Next up: a Power BI dashboard for this and the PL-300 certification.

Feedback welcome! 🙌

#DataAnalytics #SQL #Python #PortfolioProject #DataAnalyst #Freelance #LearningInPublic #TrainingTrains"""
open("linkedin/caption.txt","w").write(caption)
print(report[:1500]); print(bydisc.round(1)); print(bycat.round(1))
