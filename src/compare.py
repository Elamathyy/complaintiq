"""Create an anonymized analyst table with denominators for both quarters."""

from src.load import analytics

d = analytics()
d = d[d.date_received.dt.year.isin([2025, 2026]) & d.date_received.dt.month.le(3)]
d["year"] = d.date_received.dt.year
for col in [["product"], ["product", "issue"]]:
    t = d.groupby(col + ["year"]).size().unstack(fill_value=0)
    print(t.sum())
    t.columns = ["q1_25", "q1_26"]
    t["change"] = t.q1_26 - t.q1_25
    t["share_shift_pp"] = (
        100 * (t.q1_26 / t.q1_26.sum() - t.q1_25 / t.q1_25.sum())
    ).round(3)
    t = t.sort_values("share_shift_pp", key=abs, ascending=False)
    print(t.head(10).to_string())
    t.to_csv("quarterly_" + col[-1] + ".csv")
