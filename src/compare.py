"""Create an anonymized analyst table with denominators for both quarters."""

from src.load import analytics

d = analytics()
d = d[d.date_received.dt.year.isin([2024, 2025]) & d.date_received.dt.month.ge(10)]
d["year"] = d.date_received.dt.year
for col in [["product"], ["product", "issue"]]:
    t = d.groupby(col + ["year"]).size().unstack(fill_value=0)
    print(t.sum())
    t.columns = ["q4_24", "q4_25"]
    t["change"] = t.q4_25 - t.q4_24
    t["share_shift_pp"] = (
        100 * (t.q4_25 / t.q4_25.sum() - t.q4_24 / t.q4_24.sum())
    ).round(3)
    t = t.sort_values("share_shift_pp", key=abs, ascending=False)
    print(t.head(10).to_string())
    t.to_csv("quarterly_" + col[-1] + ".csv")
