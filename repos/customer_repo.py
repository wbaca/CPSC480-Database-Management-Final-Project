"""Queries for customer."""
import pandas as pd

from db.database import Database


class CustomerRepo:
    def __init__(self, db: Database):
        self.db = db

    def search(self, text="", include_inactive=False) -> pd.DataFrame:
        """Customers whose email or name contains text (empty text = everyone)."""
        raise NotImplementedError

    def add_customer(self, email, name, phone=None) -> int:
        raise NotImplementedError

    def update_customer(self, customer_id, email, name, phone) -> None:
        raise NotImplementedError

    def deactivate_customer(self, customer_id) -> None:
        """Soft delete: set IsActive = FALSE. (Write-up: explain vs. ON DELETE SET NULL.)"""
        raise NotImplementedError
