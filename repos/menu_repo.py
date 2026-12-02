"""Queries for menu_item, category, and item_ingredient."""
import pandas as pd

from db.database import Database


class MenuRepo:
    def __init__(self, db: Database):
        self.db = db

    def list_categories(self) -> pd.DataFrame:
        """All categories (used for the category dropdown)."""
        raise NotImplementedError

    def list_menu_items(self, category_id=None, include_unavailable=False) -> pd.DataFrame:
        """Menu items joined with their category name.

        Filters: optional category; hide IsAvailable = FALSE unless include_unavailable.
        """
        raise NotImplementedError

    def add_menu_item(self, category_id, name, price) -> int:
        """INSERT a menu item; return its new MenuItemId."""
        raise NotImplementedError

    def update_menu_item(self, menu_item_id, category_id, name, price) -> None:
        raise NotImplementedError

    def set_available(self, menu_item_id, available: bool) -> None:
        """Soft delete / restore: flip IsAvailable instead of DELETE."""
        raise NotImplementedError

    def get_item_ingredients(self, menu_item_id) -> pd.DataFrame:
        """Ingredients (name, QtyNeeded, unit) for one menu item."""
        raise NotImplementedError

    def set_item_ingredient(self, menu_item_id, ingredient_id, qty_needed) -> None:
        """Add or change one item_ingredient row."""
        raise NotImplementedError
