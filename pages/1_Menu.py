"""Menu page: browse, add, edit, and soft-delete menu items; manage their ingredients."""
import streamlit as st

from db.database import get_db
from repos.menu_repo import MenuRepo

st.title("Menu")
repo = MenuRepo(get_db())

# TODO: category filter (st.selectbox) + "show unavailable" checkbox
# TODO: show repo.list_menu_items(...) with st.dataframe
# TODO: "Add item" st.form -> repo.add_menu_item(...)
# TODO: edit / mark unavailable for a selected item
# TODO: view + edit the selected item's ingredients (item_ingredient)
