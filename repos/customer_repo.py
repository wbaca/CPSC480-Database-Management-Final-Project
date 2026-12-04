"""Queries for customer (plus a customer's order history)."""
import pandas as pd

from db.database import Database


class CustomerRepo:
    def __init__(self, db: Database):
        self.db = db

    def search(self, text="", include_inactive=False) -> pd.DataFrame:
        """Customers whose name or email contains text (empty text = everyone).

        Columns: CustomerId, Name, Email, Phone, IsActive
        Inactive (soft-deleted) customers are hidden unless include_inactive,
        so they can't be picked for new orders.
        """
        pattern = f"%{text.strip()}%"
        sql = """
            SELECT CustomerId, Name, Email, Phone, IsActive
            FROM customer
            WHERE (Name LIKE %s OR Email LIKE %s)
        """
        if not include_inactive:
            sql += " AND IsActive = TRUE"
        sql += " ORDER BY Name"
        return self.db.fetch_df(sql, (pattern, pattern))

    def add_customer(self, email, name, phone=None) -> int:
        """INSERT a customer; return the new CustomerId. Email must be unique."""
        return self.db.insert(
            "INSERT INTO customer (Email, Name, Phone) VALUES (%s, %s, %s)",
            (email, name, phone),
        )

    def update_customer(self, customer_id, email, name, phone) -> None:
        self.db.execute(
            "UPDATE customer SET Email = %s, Name = %s, Phone = %s WHERE CustomerId = %s",
            (email, name, phone, customer_id),
        )

    def set_customer_active(self, customer_id, active: bool) -> None:
        """Soft delete / restore: flip IsActive instead of DELETE.

        Their past orders keep pointing at them. (The orders FK's ON DELETE SET NULL
        only matters if a row were ever hard-deleted directly in MySQL.)
        """
        self.db.execute(
            "UPDATE customer SET IsActive = %s WHERE CustomerId = %s",
            (active, customer_id),
        )

    def order_history(self, customer_id) -> pd.DataFrame:
        """Every item a customer has ordered, newest order first.  [rubric: 3-table join]

        Columns: OrderId, OrderDate, Status, Item, Quantity, PriceAtOrder, LineTotal
        """
        return self.db.fetch_df(
            """
            SELECT o.OrderId, o.OrderDate, o.Status, mi.Name AS Item,
                   oi.Quantity, oi.PriceAtOrder,
                   oi.Quantity * oi.PriceAtOrder AS LineTotal
            FROM orders o
            JOIN order_item oi ON oi.OrderId = o.OrderId
            JOIN menu_item mi ON mi.MenuItemId = oi.MenuItemId
            WHERE o.CustomerId = %s
            ORDER BY o.OrderDate DESC, o.OrderId, mi.Name
            """,
            (customer_id,),
        )
