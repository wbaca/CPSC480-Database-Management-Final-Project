"""queries for menu_item, category, and item_ingredient."""
import pandas as pd

from db.database import Database


class MenuRepo:
    def __init__(self, db: Database):
        self.db = db

    def list_categories(self) -> pd.DataFrame:
        """all categories for dropdown."""
        return self.db.fetch_df("SELECT CategoryId, Name FROM category ORDER BY Name")

    def list_menu_items(self, category_id=None, include_unavailable=False) -> pd.DataFrame:
        """menu items with category name, optional filters."""
        sql = """
            SELECT m.MenuItemId, m.CategoryId, m.Name, c.Name AS Category,
                   m.Price, m.IsAvailable
            FROM menu_item m
            JOIN category c ON c.CategoryId = m.CategoryId
            WHERE 1=1
        """
        params = []
        if category_id is not None:
            sql += " AND m.CategoryId = %s"
            params.append(int(category_id))
        if not include_unavailable:
            sql += " AND m.IsAvailable = TRUE"
        sql += " ORDER BY m.Name"
        return self.db.fetch_df(sql, tuple(params))

    def add_menu_item(self, category_id, name, price) -> int:
        """insert menu item and return id."""
        return self.db.insert(
            "INSERT INTO menu_item (CategoryId, Name, Price) VALUES (%s, %s, %s)",
            (int(category_id), name, price),
        )

    def update_menu_item(self, menu_item_id, category_id, name, price) -> None:
        self.db.execute(
            """UPDATE menu_item
               SET CategoryId = %s, Name = %s, Price = %s
               WHERE MenuItemId = %s""",
            (int(category_id), name, price, int(menu_item_id)),
        )

    def set_available(self, menu_item_id, available: bool) -> None:
        """soft delete / restore by toggling IsAvailable."""
        self.db.execute(
            "UPDATE menu_item SET IsAvailable = %s WHERE MenuItemId = %s",
            (bool(available), int(menu_item_id)),
        )

    def get_item_ingredients(self, menu_item_id) -> pd.DataFrame:
        """ingredients needed for one menu item."""
        return self.db.fetch_df(
            """SELECT i.IngredientId, i.Name, ii.QtyNeeded, i.Unit
               FROM item_ingredient ii
               JOIN ingredient i ON i.IngredientId = ii.IngredientId
               WHERE ii.MenuItemId = %s
               ORDER BY i.Name""",
            (int(menu_item_id),),
        )

    def set_item_ingredient(self, menu_item_id, ingredient_id, qty_needed) -> None:
        """add or update one item_ingredient row."""
        self.db.execute(
            """INSERT INTO item_ingredient (MenuItemId, IngredientId, QtyNeeded)
               VALUES (%s, %s, %s)
               ON DUPLICATE KEY UPDATE QtyNeeded = %s""",
            (int(menu_item_id), int(ingredient_id), qty_needed, qty_needed),
        )
