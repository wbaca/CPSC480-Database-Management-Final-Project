"""Orders page: filter orders, view their items, complete or void them.

Columns this page reads from the repos:
  list_orders      -> OrderId, Status
  get_order_items  -> Quantity, PriceAtOrder
"""
import streamlit as st

from db.database import get_db
from repos.order_repo import OrderRepo

st.title("Orders")
repo = OrderRepo(get_db())

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

# --- Filters ------------------------------------------------------------------
status = st.selectbox("Status", ["All", "Open", "Completed", "Voided"])
start_date = st.date_input("From", value=None)
end_date = st.date_input("To", value=None)

orders = repo.list_orders(
    status=None if status == "All" else status, start_date=start_date, end_date=end_date
)
st.dataframe(orders, hide_index=True)

if orders.empty:
    st.info("No orders match these filters.")
    st.stop()

# --- One order ----------------------------------------------------------------
st.subheader("Order details")
statuses = {int(r.OrderId): r.Status for r in orders.itertuples()}
# key keeps the selection when the label changes (status updates)
order_id = st.selectbox(
    "Order", list(statuses), format_func=lambda o: f"#{o} ({statuses[o]})", key="pick_order"
)

lines = repo.get_order_items(order_id)
st.dataframe(lines, hide_index=True)
total = sum(float(q) * float(p) for q, p in zip(lines["Quantity"], lines["PriceAtOrder"]))
st.write(f"**Total: ${total:.2f}**")

# Only open orders can change: completing is final, and voiding puts stock back
is_open = statuses[order_id] == "Open"
if not is_open:
    st.caption(f"This order is {statuses[order_id]}, so it can't be changed.")

if st.button("Mark completed", disabled=not is_open):
    try:
        repo.complete_order(order_id)
    except Exception as err:
        st.error(f"Could not complete order: {err}")
    else:
        st.session_state.flash = f"Order #{order_id} completed."
        st.rerun()

if st.button("Void order (returns ingredients to stock)", disabled=not is_open):
    try:
        repo.void_order(order_id)
    except Exception as err:
        st.error(f"Void failed and was rolled back: {err}")
    else:
        st.session_state.flash = f"Order #{order_id} voided; ingredients returned to stock."
        st.rerun()
