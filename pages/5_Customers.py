"""Customers page: search, add, edit, deactivate customers."""
import streamlit as st

from db.database import get_db
from repos.customer_repo import CustomerRepo

st.title("Customers")
repo = CustomerRepo(get_db())

# TODO: search box (email or name) -> show repo.search(...)
# TODO: "Add customer" st.form -> repo.add_customer(...)
# TODO: edit / deactivate the selected customer
