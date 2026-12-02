"""Database connection wrapper shared by every page and repo class.

Connection setup is done for you. The query helpers below are stubs — fill them in.
Agree on these method names with your partner before changing them, since every
repo class depends on them.
"""
import mysql.connector
import pandas as pd
import streamlit as st


class Database:
    """Owns one MySQL connection and exposes small helpers for running SQL."""

    def __init__(self, host, user, password, database, port=3306):
        # autocommit=False means nothing is saved until commit() is called,
        # which is what makes commit/rollback transactions possible.
        self.conn = mysql.connector.connect(
            host=host,
            port=port,
            user=user,
            password=password,
            database=database,
            autocommit=False,
        )

    def _cursor(self):
        """Return a fresh cursor, reconnecting first if MySQL dropped the connection."""
        self.conn.ping(reconnect=True)
        return self.conn.cursor()

    def fetch_df(self, sql, params=None) -> pd.DataFrame:
        """Run a SELECT and return the rows as a pandas DataFrame.

        TODO: execute the query with params (use %s placeholders, never f-strings),
        fetch all rows, and build a DataFrame. Hint: after execute(), the cursor's
        column_names attribute gives you the headers.
        """
        raise NotImplementedError

    def execute(self, sql, params=None) -> int:
        """Run a single INSERT / UPDATE and save it immediately.

        TODO: execute, commit, and return something useful
        (e.g. cursor.lastrowid for an INSERT, or cursor.rowcount for an UPDATE).
        For multi-step work that must succeed or fail together, don't use this —
        use a cursor + commit()/rollback() directly (see OrderRepo.place_order).
        """
        raise NotImplementedError

    def commit(self):
        """TODO: save the current transaction."""
        raise NotImplementedError

    def rollback(self):
        """TODO: undo everything since the last commit."""
        raise NotImplementedError


@st.cache_resource
def get_db() -> Database:
    """Create the Database once and reuse it across page reruns.

    Streamlit reruns each page script on every click; cache_resource keeps us
    from opening a new MySQL connection each time. Credentials come from
    .streamlit/secrets.toml under the [mysql] section.
    """
    cfg = st.secrets["mysql"]
    return Database(
        host=cfg["host"],
        port=cfg.get("port", 3306),
        user=cfg["user"],
        password=cfg["password"],
        database=cfg["database"],
    )
