"""Place Order page: build a cart of menu items and submit it as one transaction."""
import streamlit as st

from db.database import get_db
from repos.menu_repo import MenuRepo
from repos.order_repo import OrderRepo

st.title("Place Order")
db = get_db()
menu = MenuRepo(db)
orders = OrderRepo(db)

# The cart has to survive reruns, so it lives in session_state: {MenuItemId: Quantity}
if "cart" not in st.session_state:
    st.session_state.cart = {}

# TODO: pick an available menu item + quantity, "Add to cart" button
# TODO: show the cart and a running total; button to clear it
# TODO: optional customer + table number inputs
# TODO: "Place order" -> orders.place_order(...) inside try/except:
#         success -> st.success + clear cart
#         failure (e.g. not enough stock, rolled back) -> st.error with the reason
