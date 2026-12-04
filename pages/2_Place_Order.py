"""Place Order page: build a cart of menu items and submit it as one transaction.

Columns this page reads from the repos:
  list_menu_items  -> MenuItemId, Name, Price
  customer search  -> CustomerId, Name, Email
"""
import streamlit as st

from db.database import get_db
from repos.customer_repo import CustomerRepo
from repos.menu_repo import MenuRepo
from repos.order_repo import OrderRepo

st.title("Place Order")
db = get_db()
menu = MenuRepo(db)
orders = OrderRepo(db)
customers = CustomerRepo(db)

# The cart has to survive reruns, so it lives in session_state: {MenuItemId: Quantity}
if "cart" not in st.session_state:
    st.session_state.cart = {}

if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))

menu_items = menu.list_menu_items()  # available items only
lookup = {int(r.MenuItemId): (r.Name, float(r.Price)) for r in menu_items.itertuples()}
# Drop anything from the cart that has been marked unavailable since it was added
st.session_state.cart = {i: q for i, q in st.session_state.cart.items() if i in lookup}
cart = st.session_state.cart

# --- Add to cart --------------------------------------------------------------
with st.form("add_to_cart", clear_on_submit=True):
    item_id = st.selectbox(
        "Menu item", list(lookup), format_func=lambda i: f"{lookup[i][0]} (${lookup[i][1]:.2f})"
    )
    qty = st.number_input("Quantity", min_value=1, value=1, step=1)
    if st.form_submit_button("Add to cart") and item_id is not None:
        cart[item_id] = cart.get(item_id, 0) + int(qty)

# --- Cart ---------------------------------------------------------------------
st.subheader("Cart")
if not cart:
    st.write("Cart is empty.")
else:
    rows = [
        {"Item": lookup[i][0], "Quantity": q, "Price": lookup[i][1], "Line total": q * lookup[i][1]}
        for i, q in cart.items()
    ]
    st.dataframe(rows, hide_index=True)
    st.write(f"**Total: ${sum(r['Line total'] for r in rows):.2f}**")
    if st.button("Clear cart"):
        st.session_state.cart = {}
        st.rerun()

# --- Order details + submit ---------------------------------------------------
try:
    cust_labels = {int(r.CustomerId): f"{r.Name} ({r.Email})" for r in customers.search().itertuples()}
except NotImplementedError:
    # PLACEHOLDER: delete this branch once CustomerRepo.search() is written.
    # IDs 1-3 are the sample-data customers, so orders still save against the real DB.
    st.warning("PLACEHOLDER customer names: CustomerRepo.search() isn't implemented yet.")
    cust_labels = {i: f"PLACEHOLDER customer #{i}" for i in range(1, 4)}
customer_id = st.selectbox(
    "Customer (optional)", [None] + list(cust_labels),
    format_func=lambda c: "None / walk-in" if c is None else cust_labels[c],
    key="order_customer",
)
table_number = st.number_input(
    "Table number (optional)", min_value=1, value=None, step=1, key="order_table"
)

if st.button("Place order", type="primary", disabled=not cart):
    try:
        order_id = orders.place_order(
            dict(cart),
            customer_id=customer_id,
            table_number=int(table_number) if table_number is not None else None,
        )
    except Exception as err:
        # place_order rolls back on failure, so nothing was saved
        st.error(f"Order not placed (nothing was saved): {err}")
    else:
        # Start the next order fresh: empty cart, no customer, no table
        st.session_state.cart = {}
        st.session_state.pop("order_customer", None)
        st.session_state.pop("order_table", None)
        st.session_state.flash = f"Order #{order_id} placed."
        st.rerun()
