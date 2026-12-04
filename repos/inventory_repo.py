"""Queries for ingredient and supplier."""
import pandas as pd

from db.database import Database


class InventoryRepo:
    def __init__(self, db: Database):
        self.db = db

    # ---------- ingredients ----------

    def list_ingredients(self, low_stock_only=False) -> pd.DataFrame:
        """Ingredients joined with their supplier's name.

        Columns: IngredientId, Name, QtyInStock, Unit, ReorderLevel, SupplierId, Supplier
        low_stock_only -> only rows where QtyInStock <= ReorderLevel.
        """
        sql = """
            SELECT i.IngredientId, i.Name, i.QtyInStock, i.Unit, i.ReorderLevel,
                   i.SupplierId, s.Name AS Supplier
            FROM ingredient i
            JOIN supplier s ON s.SupplierId = i.SupplierId
        """
        if low_stock_only:
            sql += " WHERE i.QtyInStock <= i.ReorderLevel"
        sql += " ORDER BY i.Name"
        return self.db.fetch_df(sql)

    def add_ingredient(self, supplier_id, name, qty_in_stock, unit, reorder_level) -> int:
        """INSERT an ingredient; return its new IngredientId."""
        return self.db.insert(
            """INSERT INTO ingredient (SupplierId, Name, QtyInStock, Unit, ReorderLevel)
               VALUES (%s, %s, %s, %s, %s)""",
            (supplier_id, name, qty_in_stock, unit, reorder_level),
        )

    def update_ingredient(self, ingredient_id, supplier_id, name, unit, reorder_level) -> None:
        """Edit an ingredient's details. Stock changes go through restock() instead."""
        self.db.execute(
            """UPDATE ingredient
               SET SupplierId = %s, Name = %s, Unit = %s, ReorderLevel = %s
               WHERE IngredientId = %s""",
            (supplier_id, name, unit, reorder_level, ingredient_id),
        )

    def restock(self, ingredient_id, qty_added) -> None:
        """Add qty_added to QtyInStock for one ingredient (a delivery arrived)."""
        if qty_added <= 0:
            raise ValueError("Restock amount must be greater than 0.")
        changed = self.db.execute(
            "UPDATE ingredient SET QtyInStock = QtyInStock + %s WHERE IngredientId = %s",
            (qty_added, ingredient_id),
        )
        if changed == 0:
            raise ValueError(f"No ingredient with id {ingredient_id}.")

    # ---------- suppliers ----------

    def list_suppliers(self, include_inactive=False) -> pd.DataFrame:
        """Suppliers with how many ingredients each one provides.

        Columns: SupplierId, Name, ContactEmail, Phone, IsActive, Ingredients
        Inactive (soft-deleted) suppliers are hidden unless include_inactive.
        """
        sql = """
            SELECT s.SupplierId, s.Name, s.ContactEmail, s.Phone, s.IsActive,
                   COUNT(i.IngredientId) AS Ingredients
            FROM supplier s
            LEFT JOIN ingredient i ON i.SupplierId = s.SupplierId
        """
        if not include_inactive:
            sql += " WHERE s.IsActive = TRUE"
        sql += """
            GROUP BY s.SupplierId, s.Name, s.ContactEmail, s.Phone, s.IsActive
            ORDER BY s.Name
        """
        return self.db.fetch_df(sql)

    def add_supplier(self, name, contact_email=None, phone=None) -> int:
        """INSERT a supplier; return its new SupplierId."""
        return self.db.insert(
            "INSERT INTO supplier (Name, ContactEmail, Phone) VALUES (%s, %s, %s)",
            (name, contact_email, phone),
        )

    def update_supplier(self, supplier_id, name, contact_email, phone) -> None:
        self.db.execute(
            "UPDATE supplier SET Name = %s, ContactEmail = %s, Phone = %s WHERE SupplierId = %s",
            (name, contact_email, phone, supplier_id),
        )

    def set_supplier_active(self, supplier_id, active: bool) -> None:
        """Soft delete / restore: flip IsActive instead of DELETE.

        A hard DELETE would be blocked anyway while ingredients still reference
        the supplier (ON DELETE RESTRICT).
        """
        self.db.execute(
            "UPDATE supplier SET IsActive = %s WHERE SupplierId = %s",
            (active, supplier_id),
        )
