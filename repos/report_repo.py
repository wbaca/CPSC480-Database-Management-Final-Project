"""Report queries. Each returns a DataFrame so the page can show it and export CSV."""
from datetime import timedelta

import pandas as pd

from db.database import Database


class ReportRepo:
    def __init__(self, db: Database):
        self.db = db

    def sales_by_day(self, start_date=None, end_date=None) -> pd.DataFrame:
        """Revenue from Completed orders, one row per day.  [rubric: group-by]

        Columns: Day, Orders, ItemsSold, Revenue
        start_date / end_date are optional datetime.date values (inclusive).
        Uses the idx_orders_status_date index (see sql/views_indexes.sql).
        """
        sql = """
            SELECT DATE(o.OrderDate) AS Day,
                   COUNT(DISTINCT o.OrderId) AS Orders,
                   SUM(oi.Quantity) AS ItemsSold,
                   SUM(oi.Quantity * oi.PriceAtOrder) AS Revenue
            FROM orders o
            JOIN order_item oi ON oi.OrderId = o.OrderId
            WHERE o.Status = 'Completed'
        """
        params = []
        if start_date:
            sql += " AND o.OrderDate >= %s"
            params.append(start_date)
        if end_date:
            # OrderDate is a DATETIME, so "on or before end_date" = "before the next day"
            sql += " AND o.OrderDate < %s"
            params.append(end_date + timedelta(days=1))
        sql += " GROUP BY DATE(o.OrderDate) ORDER BY Day"
        return self.db.fetch_df(sql, tuple(params))

    def popular_items(self) -> pd.DataFrame:
        """Quantity sold and revenue per menu item, most popular first.

        [rubric: group-by, join across 4 tables]
        Voided orders are left out; Open and Completed orders count.
        Columns: Item, Category, QtySold, Revenue
        """
        return self.db.fetch_df(
            """
            SELECT mi.Name AS Item, c.Name AS Category,
                   SUM(oi.Quantity) AS QtySold,
                   SUM(oi.Quantity * oi.PriceAtOrder) AS Revenue
            FROM order_item oi
            JOIN orders o ON o.OrderId = oi.OrderId
            JOIN menu_item mi ON mi.MenuItemId = oi.MenuItemId
            JOIN category c ON c.CategoryId = mi.CategoryId
            WHERE o.Status <> 'Voided'
            GROUP BY mi.MenuItemId, mi.Name, c.Name
            ORDER BY QtySold DESC, Item
            """
        )

    def above_average_items(self) -> pd.DataFrame:
        """Menu items that sold more than the average item.  [rubric: subquery]

        The inner query totals each item's sales; the middle one averages those
        totals; HAVING keeps only items above that average.
        Columns: Item, QtySold
        """
        return self.db.fetch_df(
            """
            SELECT mi.Name AS Item, SUM(oi.Quantity) AS QtySold
            FROM order_item oi
            JOIN orders o ON o.OrderId = oi.OrderId
            JOIN menu_item mi ON mi.MenuItemId = oi.MenuItemId
            WHERE o.Status <> 'Voided'
            GROUP BY mi.MenuItemId, mi.Name
            HAVING SUM(oi.Quantity) > (
                SELECT AVG(item_total)
                FROM (
                    SELECT SUM(oi2.Quantity) AS item_total
                    FROM order_item oi2
                    JOIN orders o2 ON o2.OrderId = oi2.OrderId
                    WHERE o2.Status <> 'Voided'
                    GROUP BY oi2.MenuItemId
                ) AS per_item
            )
            ORDER BY QtySold DESC, Item
            """
        )

    def low_stock(self) -> pd.DataFrame:
        """Ingredients at/below ReorderLevel with supplier contact info.  [rubric: view]

        Reads the v_low_stock view (see sql/views_indexes.sql).
        Columns: IngredientId, Ingredient, QtyInStock, ReorderLevel, Unit,
                 Shortfall, Supplier, ContactEmail, Phone
        """
        return self.db.fetch_df("SELECT * FROM v_low_stock ORDER BY Shortfall DESC")
