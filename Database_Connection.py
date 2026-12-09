"""Entry point for the Restaurant Order & Inventory app.

Run with:  python3 -m streamlit run Database_Connection.py
Streamlit builds the sidebar menu automatically from the files in pages/.
"""
import streamlit as st

from db.database import get_db

st.set_page_config(page_title="Restaurant Manager", layout="wide")

st.title("Restaurant Order & Inventory Manager")
st.write("Use the sidebar to open a page.")

# Quick connection check so setup problems show up on the home page
try:
    get_db()
    st.success("Connected to MySQL.")
except Exception as err:  # broad on purpose: show any setup error to the user
    st.error(f"Could not connect to MySQL: {err}")
    st.info("Check .streamlit/secrets.toml (see secrets.toml.example) and that MySQL is running.")
