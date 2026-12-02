"""Reports page: sales, popular items, low stock — each exportable to CSV."""
import streamlit as st

from db.database import get_db
from repos.report_repo import ReportRepo

st.title("Reports")
repo = ReportRepo(get_db())

# TODO: pick a report (st.radio or st.tabs)
# TODO: df = the matching repo method; st.dataframe(df)
# TODO: st.download_button("Download CSV", df.to_csv(index=False), "<name>.csv", "text/csv")
#       (same pattern as your hello-world test.py)
