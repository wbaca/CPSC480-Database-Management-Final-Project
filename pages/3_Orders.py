"""Orders page: filter orders, view their items, complete or void them."""
import streamlit as st

from db.database import get_db
from repos.order_repo import OrderRepo

st.title("Orders")
repo = OrderRepo(get_db())

# TODO: filters — status (selectbox) and date range (st.date_input)
# TODO: show repo.list_orders(...)
# TODO: pick an order -> show repo.get_order_items(order_id)
# TODO: "Mark completed" and "Void order" buttons (void = transaction)
