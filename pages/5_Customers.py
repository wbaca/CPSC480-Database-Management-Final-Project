"""Customers page: search, add, edit, deactivate customers; view order history.

Columns this page reads from the repo:
  search         -> CustomerId, Name, Email, Phone, IsActive
  order_history  -> OrderId, OrderDate, Status, Item, Quantity, PriceAtOrder, LineTotal
"""
import streamlit as st

from db.database import get_db
from repos.customer_repo import CustomerRepo

st.title("Customers")
repo = CustomerRepo(get_db())

# A message saved before st.rerun() so it survives the rerun
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def done(message):
    """Show message after reloading the page so tables pick up the change."""
    st.session_state.flash = message
    st.rerun()


def blank_to_none(text):
    """Optional text boxes: store an empty box as NULL instead of ''."""
    return text.strip() or None


def valid(name, email):
    """Return an error message for bad input, or None if it looks fine."""
    if not name.strip() or not email.strip():
        return "Name and email are required."
    if "@" not in email:
        return "That email doesn't look right."
    return None


# --- Search -------------------------------------------------------------------
search_text = st.text_input("Search by name or email", key="cust_search")
show_inactive = st.checkbox("Include inactive customers", key="cust_inactive")
results = repo.search(search_text, include_inactive=show_inactive)
st.dataframe(results, hide_index=True)

# --- Add ----------------------------------------------------------------------
with st.form("cust_add", clear_on_submit=True):
    st.subheader("Add customer")
    name = st.text_input("Name")
    email = st.text_input("Email")
    phone = st.text_input("Phone (optional)")
    if st.form_submit_button("Add customer"):
        problem = valid(name, email)
        if problem:
            st.error(problem)
        else:
            try:
                new_id = repo.add_customer(email.strip(), name.strip(), blank_to_none(phone))
            except Exception as err:
                st.error(f"Could not add customer: {err}")
            else:
                done(f"Added customer #{new_id}.")

# --- Selected customer --------------------------------------------------------
st.subheader("Customer details")
if results.empty:
    st.info("No customers match this search.")
    st.stop()

labels = {int(r.CustomerId): f"{r.Name} ({r.Email})" for r in results.itertuples()}
# key keeps the selection when the label changes (e.g. after an edit)
cust_id = st.selectbox("Customer", list(labels), format_func=labels.get, key="cust_pick")
cust = results[results["CustomerId"] == cust_id].iloc[0]

# Form key includes the id so the inputs reset when a different customer is picked
with st.form(f"cust_edit_{cust_id}"):
    name = st.text_input("Name", cust["Name"])
    email = st.text_input("Email", cust["Email"])
    phone = st.text_input("Phone", cust["Phone"] or "")
    if st.form_submit_button("Save changes"):
        problem = valid(name, email)
        if problem:
            st.error(problem)
        else:
            try:
                repo.update_customer(cust_id, email.strip(), name.strip(), blank_to_none(phone))
            except Exception as err:
                st.error(f"Could not update customer: {err}")
            else:
                done(f"Updated customer #{cust_id}.")

# Soft delete: the row stays (so past orders keep their customer), it's just hidden
active = bool(cust["IsActive"])
if st.button("Deactivate customer" if active else "Reactivate customer"):
    try:
        repo.set_customer_active(cust_id, not active)
    except Exception as err:
        st.error(f"Could not change customer status: {err}")
    else:
        done(f"Customer #{cust_id} is now {'inactive' if active else 'active'}.")

# --- Order history ------------------------------------------------------------
st.subheader(f"Order history for {cust['Name']}")
history = repo.order_history(cust_id)
if history.empty:
    st.caption("No orders yet.")
else:
    money = st.column_config.NumberColumn(format="$%.2f")
    st.dataframe(
        history, hide_index=True,
        column_config={"PriceAtOrder": money, "LineTotal": money},
    )
    spent = history.loc[history["Status"] != "Voided", "LineTotal"].sum()
    st.write(f"**Total spent (excluding voided orders): ${spent:.2f}**")
