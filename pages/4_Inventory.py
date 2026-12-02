"""Inventory page: ingredient stock, low-stock alerts, restocking, suppliers."""
import streamlit as st

from db.database import get_db
from repos.inventory_repo import InventoryRepo

st.title("Inventory")
repo = InventoryRepo(get_db())

# TODO: "Low stock only" checkbox -> show repo.list_ingredients(low_stock_only=...)
# TODO: restock st.form: pick ingredient, enter amount -> repo.restock(...)
# TODO: add ingredient form (supplier dropdown from repo.list_suppliers())
# TODO: supplier section: list, add, edit, deactivate (soft delete)
