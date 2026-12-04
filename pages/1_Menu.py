"""Menu page: browse, add, edit, and soft-delete menu items; manage their ingredients.

Columns this page reads from the repos:
  list_categories      -> CategoryId, Name
  list_menu_items      -> MenuItemId, CategoryId, Name, Price, IsAvailable
  list_ingredients     -> IngredientId, Name, Unit
"""
import streamlit as st

from db.database import get_db
from repos.inventory_repo import InventoryRepo
from repos.menu_repo import MenuRepo

st.title("Menu")
db = get_db()
repo = MenuRepo(db)
inventory = InventoryRepo(db)

# A message saved before st.rerun() so it survives the rerun
if "flash" in st.session_state:
    st.success(st.session_state.pop("flash"))


def done(message):
    """Show message after reloading the page so tables pick up the change."""
    st.session_state.flash = message
    st.rerun()


categories = repo.list_categories()
cat_names = {int(r.CategoryId): r.Name for r in categories.itertuples()}
cat_ids = list(cat_names)

# --- Browse -----------------------------------------------------------------
cat_filter = st.selectbox(
    "Category", [None] + cat_ids, format_func=lambda c: "All" if c is None else cat_names[c]
)
show_unavailable = st.checkbox("Show unavailable items")
items = repo.list_menu_items(category_id=cat_filter, include_unavailable=show_unavailable)
st.dataframe(items, hide_index=True)

# --- Add --------------------------------------------------------------------
with st.form("add_item", clear_on_submit=True):
    st.subheader("Add item")
    name = st.text_input("Name")
    category_id = st.selectbox("Category", cat_ids, format_func=cat_names.get)
    price = st.number_input("Price", min_value=0.0, step=0.25, format="%.2f")
    if st.form_submit_button("Add item"):
        if not name.strip():
            st.error("Name is required.")
        else:
            try:
                new_id = repo.add_menu_item(category_id, name.strip(), price)
            except Exception as err:
                st.error(f"Could not add item: {err}")
            else:
                done(f"Added item #{new_id}.")

# --- Edit selected item -----------------------------------------------------
st.subheader("Edit item")
if items.empty:
    st.info("No items to edit with the current filter.")
    st.stop()

labels = {int(r.MenuItemId): f"#{r.MenuItemId} {r.Name}" for r in items.itertuples()}
# key keeps the selection when the item's label changes (e.g. after a rename)
item_id = st.selectbox("Item", list(labels), format_func=labels.get, key="edit_item")
item = items[items["MenuItemId"] == item_id].iloc[0]

# Form key includes the id so the inputs reset when a different item is picked
with st.form(f"edit_item_{item_id}"):
    name = st.text_input("Name", item["Name"])
    category_id = st.selectbox(
        "Category", cat_ids, index=cat_ids.index(int(item["CategoryId"])), format_func=cat_names.get
    )
    price = st.number_input("Price", min_value=0.0, value=float(item["Price"]), step=0.25, format="%.2f")
    if st.form_submit_button("Save changes"):
        try:
            repo.update_menu_item(item_id, category_id, name.strip(), price)
        except Exception as err:
            st.error(f"Could not update item: {err}")
        else:
            done(f"Updated item #{item_id}.")

available = bool(item["IsAvailable"])
if st.button("Mark unavailable" if available else "Mark available"):
    try:
        repo.set_available(item_id, not available)
    except Exception as err:
        st.error(f"Could not change availability: {err}")
    else:
        done(f"Item #{item_id} is now {'unavailable' if available else 'available'}.")

# --- Ingredients for the selected item ---------------------------------------
st.subheader(f"Ingredients in {item['Name']}")
st.dataframe(repo.get_item_ingredients(item_id), hide_index=True)

try:
    ing_labels = {
        int(r.IngredientId): f"{r.Name} ({r.Unit})" for r in inventory.list_ingredients().itertuples()
    }
except NotImplementedError:
    # PLACEHOLDER: delete this branch once InventoryRepo.list_ingredients() is written.
    # IDs 1-10 are the sample-data ingredients, so saving still works against the real DB.
    st.warning("PLACEHOLDER ingredient names: InventoryRepo.list_ingredients() isn't implemented yet.")
    ing_labels = {i: f"PLACEHOLDER ingredient #{i}" for i in range(1, 11)}
with st.form(f"set_ingredient_{item_id}", clear_on_submit=True):
    st.write("Add an ingredient, or change the amount of one already listed:")
    ingredient_id = st.selectbox("Ingredient", list(ing_labels), format_func=ing_labels.get)
    qty = st.number_input("Quantity needed per item", min_value=0.01, value=1.0, step=1.0)
    if st.form_submit_button("Save ingredient"):
        try:
            repo.set_item_ingredient(item_id, ingredient_id, qty)
        except Exception as err:
            st.error(f"Could not save ingredient: {err}")
        else:
            done(f"Saved {ing_labels[ingredient_id]} for {item['Name']}.")
