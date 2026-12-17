import streamlit as st
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.load import analytics

st.set_page_config(page_title="ComplaintIQ", layout="wide")
st.title("ComplaintIQ")
st.caption("Published CFPB narrative sample · Selected files cover January 2024 to December 2025. Publication lags affect recent months.")
d = st.cache_data(ttl=300)(analytics)()
for field in ["product", "state", "company"]:
    selected = st.sidebar.selectbox(
        field.title(), ["All"] + sorted(d[field].dropna().unique())
    )
    if selected != "All":
        d = d[d[field] == selected]
a, b, c = st.columns(3)
a.metric("Complaint narratives", f"{len(d):,}")
b.metric("Timely response", f"{d.timely.eq('Yes').mean():.1%}")
c.metric("Companies", d.company.nunique())
st.subheader("Monthly volume")
st.line_chart(d.set_index("date_received").resample("MS").size())
st.subheader("Product mix · October to December")
st.caption("Across all filters combined, Q4 credit reporting totals rose from 780,751 to 1,372,694 in the official database. Sample counts fell from 7,969 to 5,581. Interpret only as sample mix.")
q=d[d.date_received.dt.year.isin([2024,2025]) & d.date_received.dt.month.ge(10)]
if not q.empty:
    q=q.groupby(["product",q.date_received.dt.year]).size().unstack(fill_value=0).reindex(columns=[2024,2025],fill_value=0)
    if q.sum().min()>0:
        q["Share shift (pp)"]=(100*(q[2025]/q[2025].sum()-q[2024]/q[2024].sum())).round(2)
    st.dataframe(q.rename(columns=str))
    st.caption("Denominator is the selected records in each quarter, after filters.")
else:
    st.info("No matching fourth-quarter records.")
st.subheader("Top issues")
st.bar_chart(d.issue.value_counts().head(10), horizontal=True)
st.download_button("Download counts", d.issue.value_counts().to_csv(), "issues.csv")
