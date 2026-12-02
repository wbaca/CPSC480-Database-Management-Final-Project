"""Queries for ingredient and supplier."""
import pandas as pd

from db.database import Database


class InventoryRepo:
    def __init__(self, db: Database):
        self.db = db

    def list_ingredients(self, low_stock_only=False) -> pd.DataFrame:
        """Ingredients joined with supplier name.

        low_stock_only -> only rows where QtyInStock <= ReorderLevel.
        """
        raise NotImplementedError

    def add_ingredient(self, supplier_id, name, qty_in_stock, unit, reorder_level) -> int:
        raise NotImplementedError

    def restock(self, ingredient_id, qty_added) -> None:
        """Add qty_added to QtyInStock for one ingredient."""
        raise NotImplementedError

    def list_suppliers(self, include_inactive=False) -> pd.DataFrame:
        raise NotImplementedError

    def add_supplier(self, name, contact_email=None, phone=None) -> int:
        raise NotImplementedError

    def update_supplier(self, supplier_id, name, contact_email, phone) -> None:
        raise NotImplementedError

    def deactivate_supplier(self, supplier_id) -> None:
        """Soft delete: set IsActive = FALSE."""
        raise NotImplementedError
