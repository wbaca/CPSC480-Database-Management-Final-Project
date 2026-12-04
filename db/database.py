"""Database connection wrapper shared by every page and repo class.

How repos use it:
    df = db.fetch_df("SELECT ... WHERE x = %s", (value,))   # read rows
    new_id = db.insert("INSERT INTO ... VALUES (%s, %s)", (a, b))
    count = db.execute("UPDATE ... WHERE id = %s", (some_id,))

Outside a transaction, insert() and execute() save immediately.
For multi-step work that must all succeed or all fail:
    db.begin()
    try:
        ...several insert()/execute()/fetch_df() calls...
        db.commit()
    except Exception:
        db.rollback()
        raise

Agree on changes with your partner, since every repo class depends on these names.
"""
from decimal import Decimal

import mysql.connector
import pandas as pd
import streamlit as st


class Database:
    """Owns one MySQL connection and exposes small helpers for running SQL.

    Note: get_db() shares this one connection across every browser tab, which
    is fine for a single-user demo but not for several users at the same time.
    """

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
        # True between begin() and commit()/rollback()
        self._in_tx = False

    # ---------- internal helpers ----------

    def _cursor(self):
        """Return a fresh cursor, reconnecting first if MySQL dropped the connection.

        Never reconnect in the middle of a transaction: a new connection would
        silently lose the uncommitted work, so in that case let the error surface.
        """
        if not self._in_tx:
            self.conn.ping(reconnect=True)
        return self.conn.cursor()

    def _finish(self, success):
        """End MySQL's automatic transaction when we're not inside begin().

        With autocommit off, even a SELECT opens a transaction; leaving it open
        would make later SELECTs keep seeing old data. Inside begin() we leave
        everything alone so the caller decides when to commit or roll back.
        """
        if self._in_tx:
            return
        if success:
            self.conn.commit()
        else:
            self.conn.rollback()

    def _run(self, sql, params, fetch):
        """Execute one statement, pass the cursor to fetch() for the result, tidy up."""
        cur = self._cursor()
        try:
            cur.execute(sql, params)
            result = fetch(cur)
            self._finish(success=True)
            return result
        except Exception:
            self._finish(success=False)
            raise
        finally:
            cur.close()

    @staticmethod
    def _to_df(cur) -> pd.DataFrame:
        """Turn the cursor's rows into a DataFrame, converting DECIMAL columns.

        MySQL DECIMAL values arrive as Python Decimal, which can't be mixed with
        floats in math (Decimal * 1.1 raises TypeError), so convert them here:
        whole numbers (e.g. SUM of an INT column) become ints, the rest floats.
        """
        df = pd.DataFrame(cur.fetchall(), columns=cur.column_names)
        for col in df.columns:
            values = [v for v in df[col] if isinstance(v, Decimal)]
            if not values:
                continue
            if all(v.as_tuple().exponent >= 0 for v in values):
                df[col] = df[col].map(lambda v: None if v is None else int(v)).astype("Int64")
            else:
                df[col] = df[col].astype(float)
        return df

    # ---------- public API ----------

    def fetch_df(self, sql, params=None) -> pd.DataFrame:
        """Run a SELECT and return the rows as a pandas DataFrame.

        Always pass user input through params with %s placeholders, never f-strings.
        """
        return self._run(sql, params, self._to_df)

    def insert(self, sql, params=None) -> int:
        """Run an INSERT and return the new row's AUTO_INCREMENT id."""
        return self._run(sql, params, lambda cur: cur.lastrowid)

    def execute(self, sql, params=None) -> int:
        """Run an UPDATE / DELETE and return how many rows it changed.

        A result of 0 usually means the WHERE clause matched nothing.
        """
        return self._run(sql, params, lambda cur: cur.rowcount)

    def begin(self):
        """Start a transaction. Nothing is saved until commit()."""
        if self._in_tx:
            raise RuntimeError("A transaction is already in progress.")
        self.conn.ping(reconnect=True)
        if self.conn.in_transaction:  # defensive: clear any leftover read transaction
            self.conn.rollback()
        self.conn.start_transaction()
        self._in_tx = True

    def commit(self):
        """Save everything since begin()."""
        try:
            self.conn.commit()
        finally:
            self._in_tx = False

    def rollback(self):
        """Undo everything since begin()."""
        try:
            self.conn.rollback()
        finally:
            self._in_tx = False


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
