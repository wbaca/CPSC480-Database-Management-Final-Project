"""Report queries. Each returns a DataFrame so the page can show it and export CSV."""
import pandas as pd

from db.database import Database


class ReportRepo:
    def __init__(self, db: Database):
        self.db = db

    def sales_by_day(self, start_date=None, end_date=None) -> pd.DataFrame:
        """Completed orders -> SUM(Quantity * PriceAtOrder) per day.  [rubric: group-by]"""
        raise NotImplementedError

    def popular_items(self) -> pd.DataFrame:
        """Total quantity sold per menu item, most popular first.  [rubric: group-by, 3-table join?]"""
        raise NotImplementedError

    def low_stock(self) -> pd.DataFrame:
        """Ingredients at/below ReorderLevel with supplier contact info.  [rubric: view?]"""
        raise NotImplementedError

    # Rubric still needs a SUBQUERY somewhere. Ideas: menu items that sold more than
    # the average item, or customers who spent more than the average customer.
