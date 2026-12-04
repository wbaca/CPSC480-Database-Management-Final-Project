"""Inventory page: ingredient stock, low-stock alerts, restocking, suppliers.

Columns this page reads from the repo:
  list_ingredients -> IngredientId, Name, QtyInStock, Unit, ReorderLevel, SupplierId, Supplier
  list_suppliers   -> SupplierId, Name, ContactEmail, Phone, IsActive, Ingredients
"""
import streamlit as st

from db.database import get_db
from repos.inventory_repo import InventoryRepo

st.title("Inventory")
repo = InventoryRepo(get_db())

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


ingredients_tab, suppliers_tab = st.tabs(["Ingredients", "Suppliers"])

# =============================================================================
# Ingredients
# =============================================================================
with ingredients_tab:
    ingredients = repo.list_ingredients()

    # Low-stock alert across all ingredients
    low = ingredients[ingredients["QtyInStock"] <= ingredients["ReorderLevel"]]
    if not low.empty:
        st.warning(f"At or below reorder level: {', '.join(low['Name'])}")

    if st.checkbox("Low stock only", key="inv_low_only"):
        st.dataframe(repo.list_ingredients(low_stock_only=True), hide_index=True)
    else:
        st.dataframe(ingredients, hide_index=True)

    ing_names = {int(r.IngredientId): r.Name for r in ingredients.itertuples()}
    ing_labels = {
        int(r.IngredientId): f"{r.Name} ({r.QtyInStock:g} {r.Unit} in stock)"
        for r in ingredients.itertuples()
    }
    all_suppliers = repo.list_suppliers(include_inactive=True)
    sup_labels = {
        int(r.SupplierId): r.Name + ("" if r.IsActive else " (inactive)")
        for r in all_suppliers.itertuples()
    }
    active_sup_ids = [int(i) for i in all_suppliers.loc[all_suppliers["IsActive"] == 1, "SupplierId"]]

    # --- Restock ---------------------------------------------------------------
    st.subheader("Restock")
    with st.form("inv_restock", clear_on_submit=True):
        ing_id = st.selectbox("Ingredient", list(ing_labels), format_func=ing_labels.get)
        amount = st.number_input("Amount received", min_value=0.0, step=100.0)
        if st.form_submit_button("Add to stock"):
            try:
                repo.restock(ing_id, amount)
            except Exception as err:
                st.error(f"Could not restock: {err}")
            else:
                done(f"Added {amount:g} to {ing_names[ing_id]}.")

    # --- Add ingredient --------------------------------------------------------
    st.subheader("Add ingredient")
    with st.form("inv_add_ing", clear_on_submit=True):
        name = st.text_input("Name")
        supplier_id = st.selectbox("Supplier", active_sup_ids, format_func=sup_labels.get)
        qty = st.number_input("Starting quantity", min_value=0.0, step=100.0)
        unit = st.text_input("Unit (g, ml, each...)")
        reorder = st.number_input("Reorder level", min_value=0.0, step=100.0)
        if st.form_submit_button("Add ingredient"):
            if not name.strip() or not unit.strip():
                st.error("Name and unit are required.")
            else:
                try:
                    new_id = repo.add_ingredient(supplier_id, name.strip(), qty, unit.strip(), reorder)
                except Exception as err:
                    st.error(f"Could not add ingredient: {err}")
                else:
                    done(f"Added ingredient #{new_id}.")

    # --- Edit ingredient -------------------------------------------------------
    st.subheader("Edit ingredient")
    if ingredients.empty:
        st.info("No ingredients yet.")
    else:
        edit_id = st.selectbox(
            "Ingredient to edit", list(ing_labels), format_func=ing_labels.get, key="inv_edit_ing"
        )
        ing = ingredients[ingredients["IngredientId"] == edit_id].iloc[0]
        sup_ids = list(sup_labels)
        # Form key includes the id so the inputs reset when a different ingredient is picked
        with st.form(f"inv_edit_{edit_id}"):
            name = st.text_input("Name", ing["Name"])
            supplier_id = st.selectbox(
                "Supplier", sup_ids, index=sup_ids.index(int(ing["SupplierId"])),
                format_func=sup_labels.get,
            )
            unit = st.text_input("Unit", ing["Unit"])
            reorder = st.number_input(
                "Reorder level", min_value=0.0, value=float(ing["ReorderLevel"]), step=100.0
            )
            if st.form_submit_button("Save changes"):
                if not name.strip() or not unit.strip():
                    st.error("Name and unit are required.")
                else:
                    try:
                        repo.update_ingredient(edit_id, supplier_id, name.strip(), unit.strip(), reorder)
                    except Exception as err:
                        st.error(f"Could not update ingredient: {err}")
                    else:
                        done(f"Updated ingredient #{edit_id}.")

# =============================================================================
# Suppliers
# =============================================================================
with suppliers_tab:
    show_inactive = st.checkbox("Show inactive suppliers", key="inv_sup_inactive")
    suppliers = repo.list_suppliers(include_inactive=show_inactive)
    st.dataframe(suppliers, hide_index=True)

    # --- Add supplier ----------------------------------------------------------
    st.subheader("Add supplier")
    with st.form("inv_add_sup", clear_on_submit=True):
        name = st.text_input("Name")
        email = st.text_input("Contact email (optional)")
        phone = st.text_input("Phone (optional)")
        if st.form_submit_button("Add supplier"):
            if not name.strip():
                st.error("Name is required.")
            else:
                try:
                    new_id = repo.add_supplier(name.strip(), blank_to_none(email), blank_to_none(phone))
                except Exception as err:
                    st.error(f"Could not add supplier: {err}")
                else:
                    done(f"Added supplier #{new_id}.")

    # --- Edit / deactivate supplier --------------------------------------------
    st.subheader("Edit supplier")
    if suppliers.empty:
        st.info("No suppliers to show.")
    else:
        labels = {int(r.SupplierId): f"#{r.SupplierId} {r.Name}" for r in suppliers.itertuples()}
        sup_id = st.selectbox("Supplier", list(labels), format_func=labels.get, key="inv_edit_sup")
        sup = suppliers[suppliers["SupplierId"] == sup_id].iloc[0]

        with st.form(f"inv_edit_sup_{sup_id}"):
            name = st.text_input("Name", sup["Name"])
            email = st.text_input("Contact email", sup["ContactEmail"] or "")
            phone = st.text_input("Phone", sup["Phone"] or "")
            if st.form_submit_button("Save changes"):
                if not name.strip():
                    st.error("Name is required.")
                else:
                    try:
                        repo.update_supplier(sup_id, name.strip(), blank_to_none(email), blank_to_none(phone))
                    except Exception as err:
                        st.error(f"Could not update supplier: {err}")
                    else:
                        done(f"Updated supplier #{sup_id}.")

        active = bool(sup["IsActive"])
        if active and sup["Ingredients"] > 0:
            st.caption(f"{sup['Ingredients']} ingredient(s) still list this supplier.")
        if st.button("Deactivate supplier" if active else "Reactivate supplier"):
            try:
                repo.set_supplier_active(sup_id, not active)
            except Exception as err:
                st.error(f"Could not change supplier status: {err}")
            else:
                done(f"Supplier #{sup_id} is now {'inactive' if active else 'active'}.")
