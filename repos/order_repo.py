"""queries for orders and order_item, including place/void transactions."""
from datetime import timedelta

import pandas as pd

from db.database import Database


class OrderRepo:
    def __init__(self, db: Database):
        self.db = db

    def place_order(self, items: dict, customer_id=None, table_number=None) -> int:
        """transaction: insert order + items, check stock, subtract ingredients."""
        if not items:
            raise ValueError("order needs at least one item")

        cid = int(customer_id) if customer_id is not None else None
        tbl = int(table_number) if table_number is not None else None

        self.db.begin()
        try:
            order_id = self.db.insert(
                "INSERT INTO orders (CustomerId, TableNumber) VALUES (%s, %s)",
                (cid, tbl),
            )

            for item_id, qty in items.items():
                item_id = int(item_id)
                qty = int(qty)
                if qty <= 0:
                    raise ValueError("quantity must be > 0")

                row = self.db.fetch_df(
                    "SELECT Price, IsAvailable FROM menu_item WHERE MenuItemId = %s",
                    (item_id,),
                )
                if row.empty or not bool(row.iloc[0]["IsAvailable"]):
                    raise ValueError(f"item {item_id} not available")

                self.db.execute(
                    """INSERT INTO order_item (OrderId, MenuItemId, Quantity, PriceAtOrder)
                       VALUES (%s, %s, %s, %s)""",
                    (order_id, item_id, qty, float(row.iloc[0]["Price"])),
                )

            # total ingredient usage across all items in this order
            needed = self.db.fetch_df(
                """SELECT ii.IngredientId, SUM(ii.QtyNeeded * oi.Quantity) AS TotalNeeded
                   FROM order_item oi
                   JOIN item_ingredient ii ON ii.MenuItemId = oi.MenuItemId
                   WHERE oi.OrderId = %s
                   GROUP BY ii.IngredientId
                   ORDER BY ii.IngredientId""",
                (order_id,),
            )

            # lock rows, check stock, subtract
            for r in needed.itertuples():
                ing_id = int(r.IngredientId)
                need_qty = round(float(r.TotalNeeded), 2)
                ing = self.db.fetch_df(
                    "SELECT Name, QtyInStock, Unit FROM ingredient WHERE IngredientId = %s FOR UPDATE",
                    (ing_id,),
                )
                have = round(float(ing.iloc[0]["QtyInStock"]), 2)
                if have < need_qty:
                    name = ing.iloc[0]["Name"]
                    unit = ing.iloc[0]["Unit"]
                    raise ValueError(f"not enough {name} (need {need_qty:g} {unit}, have {have:g} {unit})")

                self.db.execute(
                    "UPDATE ingredient SET QtyInStock = QtyInStock - %s WHERE IngredientId = %s",
                    (need_qty, ing_id),
                )

            self.db.commit()
            return order_id
        except Exception:
            self.db.rollback()
            raise

    def list_orders(self, status=None, start_date=None, end_date=None) -> pd.DataFrame:
        """orders with customer name, filtered by status and date range."""
        sql = """
            SELECT o.OrderId, o.OrderDate, o.Status, o.TableNumber, c.Name AS Customer
            FROM orders o
            LEFT JOIN customer c ON c.CustomerId = o.CustomerId
            WHERE 1=1
        """
        params = []
        if status:
            sql += " AND o.Status = %s"
            params.append(status)
        if start_date:
            sql += " AND o.OrderDate >= %s"
            params.append(start_date)
        if end_date:
            sql += " AND o.OrderDate < %s"
            params.append(end_date + timedelta(days=1))
        sql += " ORDER BY o.OrderDate DESC, o.OrderId DESC"
        return self.db.fetch_df(sql, tuple(params))

    def get_order_items(self, order_id) -> pd.DataFrame:
        """line items for one order."""
        return self.db.fetch_df(
            """SELECT mi.Name AS Item, oi.Quantity, oi.PriceAtOrder,
                      oi.Quantity * oi.PriceAtOrder AS LineTotal
               FROM order_item oi
               JOIN menu_item mi ON mi.MenuItemId = oi.MenuItemId
               WHERE oi.OrderId = %s
               ORDER BY mi.Name""",
            (int(order_id),),
        )

    def complete_order(self, order_id) -> None:
        """mark open order as completed."""
        changed = self.db.execute(
            "UPDATE orders SET Status = 'Completed' WHERE OrderId = %s AND Status = 'Open'",
            (int(order_id),),
        )
        if changed == 0:
            raise ValueError("order not found or not open")

    def void_order(self, order_id) -> None:
        """transaction: mark open order voided and add ingredients back."""
        order_id = int(order_id)
        self.db.begin()
        try:
            changed = self.db.execute(
                "UPDATE orders SET Status = 'Voided' WHERE OrderId = %s AND Status = 'Open'",
                (order_id,),
            )
            if changed == 0:
                raise ValueError("order not found or not open")

            used = self.db.fetch_df(
                """SELECT ii.IngredientId, SUM(ii.QtyNeeded * oi.Quantity) AS TotalUsed
                   FROM order_item oi
                   JOIN item_ingredient ii ON ii.MenuItemId = oi.MenuItemId
                   WHERE oi.OrderId = %s
                   GROUP BY ii.IngredientId
                   ORDER BY ii.IngredientId""",
                (order_id,),
            )

            for r in used.itertuples():
                self.db.execute(
                    "UPDATE ingredient SET QtyInStock = QtyInStock + %s WHERE IngredientId = %s",
                    (round(float(r.TotalUsed), 2), int(r.IngredientId)),
                )

            self.db.commit()
        except Exception:
            self.db.rollback()
            raise
