"""Queries for orders and order_item, including the two transactions."""
import pandas as pd

from db.database import Database


class OrderRepo:
    def __init__(self, db: Database):
        self.db = db

    def place_order(self, items: dict, customer_id=None, table_number=None) -> int:
        """TRANSACTION. items = {MenuItemId: Quantity}. Returns the new OrderId.

        Steps from the design doc, all inside one transaction:
          1. INSERT into orders
          2. INSERT one order_item row per menu item, PriceAtOrder = current Price
          3. Work out total ingredient use (QtyNeeded x Quantity, per ingredient)
          4. SELECT ... FOR UPDATE on those ingredients; check there's enough
          5. UPDATE ingredient stock
        Any failure -> rollback() and re-raise so the page can show an error.
        Success -> commit().
        """
        raise NotImplementedError

    def list_orders(self, status=None, start_date=None, end_date=None) -> pd.DataFrame:
        """Orders with customer name (if any), filtered by status and/or date range."""
        raise NotImplementedError

    def get_order_items(self, order_id) -> pd.DataFrame:
        """Line items for one order: menu item name, Quantity, PriceAtOrder."""
        raise NotImplementedError

    def complete_order(self, order_id) -> None:
        """Open -> Completed. Stock was already subtracted when the order was placed."""
        raise NotImplementedError

    def void_order(self, order_id) -> None:
        """TRANSACTION. Set Status = 'Voided' AND add the ingredients back, together."""
        raise NotImplementedError
