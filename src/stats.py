from src.load import analytics

d = analytics()
d["month"] = d.date_received.dt.strftime("%Y-%m")
d["yes"] = d.timely.eq("Yes").astype(int)
g = (
    d.groupby(["month", "product", "issue"], dropna=False)
    .agg(total=("timely", "size"), yes=("yes", "sum"))
    .reset_index()
)
g.to_json("analytics.json", orient="records")
print(
    d.shape,
    d.date_received.min(),
    d.date_received.max(),
    d.yes.sum(),
    d.company.nunique(),
)
print(
    d["product"].value_counts(),
    d.issue.value_counts().head(),
    d.state.value_counts().head(),
)
print(d.groupby("month").size().tail(6))
