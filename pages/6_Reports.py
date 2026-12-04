"""Reports page: sales, popular items, best sellers, low stock — each exportable to CSV."""
import streamlit as st

from db.database import get_db
from repos.report_repo import ReportRepo

st.title("Reports")
repo = ReportRepo(get_db())


def show_report(df, filename, key, money_cols=()):
    """Display a report table with a CSV download button underneath."""
    if df.empty:
        st.info("No data for this report.")
        return
    money = st.column_config.NumberColumn(format="$%.2f")
    st.dataframe(df, hide_index=True, column_config={c: money for c in money_cols})
    st.download_button(
        "Download CSV", df.to_csv(index=False), file_name=filename, mime="text/csv", key=key
    )


sales_tab, popular_tab, best_tab, low_tab = st.tabs(
    ["Sales by day", "Popular items", "Best sellers", "Low stock"]
)

with sales_tab:
    st.caption("Revenue from completed orders, grouped by day.")
    col1, col2 = st.columns(2)
    start = col1.date_input("From", value=None, key="rep_from")
    end = col2.date_input("To", value=None, key="rep_to")
    sales = repo.sales_by_day(start, end)
    if not sales.empty:
        st.metric("Total revenue", f"${sales['Revenue'].sum():,.2f}")
    show_report(sales, "sales_by_day.csv", "dl_sales", money_cols=["Revenue"])

with popular_tab:
    st.caption("Quantity sold per menu item (open and completed orders).")
    show_report(repo.popular_items(), "popular_items.csv", "dl_popular", money_cols=["Revenue"])

with best_tab:
    st.caption("Menu items that sold more than the average item.")
    show_report(repo.above_average_items(), "best_sellers.csv", "dl_best")

with low_tab:
    st.caption("Ingredients at or below their reorder level, with the supplier to contact.")
    show_report(repo.low_stock(), "low_stock.csv", "dl_low")
