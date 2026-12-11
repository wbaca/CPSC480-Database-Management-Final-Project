# Restaurant Order & Inventory Manager

CPSC 408 Database Management, Final Project

Team members: Kavin Ravi and Will Baca

A Streamlit web app backed by MySQL for running a small restaurant: the menu and
each dish's recipe, customer orders, ingredient stock, suppliers and customers.
Placing an order subtracts the ingredients it uses in one transaction (and is
rejected, with nothing saved, if there isn't enough stock); voiding an order puts
them back. Reports can be downloaded as CSV.

## Requirements/packages
- MySQL 8.0.16 or newer (older versions ignore CHECK constraints). We used MySQL 26.10.
- Python 3.10 or newer. We used Python 3.11.
- Python libraries (installed by `requirements.txt`)

## Setup and run
1. Load the database. The dump creates the `restaurant_order_inventory` database
   with all tables, data, the view and the index:
   ```bash
   mysql -u root -p < sql/data-dump.sql
   ```
   If `mysql` isn't found on macOS, use the full path: `/usr/local/mysql/bin/mysql`.
   If a database with that name already exists, its tables are replaced.

2. Install the Python libraries:
   ```bash
   python3 -m pip install -r requirements.txt
   ```

3. Add your MySQL login. Copy `.streamlit/secrets.toml.example` to
   `.streamlit/secrets.toml` and edit it:
   ```toml
   [mysql]
   host = "localhost"
   port = 3306                      # a number, no quotes
   user = "root"                    # your MySQL username, in quotes
   password = "your-password-here"  # your MySQL password, in quotes
   database = "restaurant_order_inventory"   # leave as is
   ```

4. Run the app from the project folder:
   ```bash
   python3 -m streamlit run Database_Connection.py
   ```
   It opens at http://localhost:8501. The first time you run Streamlit it may ask
   for an email in the terminal, if it does just hit enter.

The first page, Database Connection, should show a green "Connected to MySQL."
If it shows a red error instead, check `secrets.toml` and that MySQL is running.
There is no login inside the app.

## Using the app
Every page is in the left sidebar. Each one shows its table first; the forms for
adding and editing are underneath, so scroll down. After you save something, the
page reloads with the change applied and a green confirmation message.

- Menu: filter by category. "Add item" creates a dish. Under "Edit item", pick a dish
  in the Item dropdown to rename it, change its price or category, mark it
  unavailable (soft delete) or available again, and add or change its recipe
  ingredients. Unavailable dishes are hidden until you tick "Show unavailable items".
- Place Order: pick a dish and quantity, click "Add to cart" (repeat for more
  dishes), optionally choose a customer and table number, then click "Place order".
  Stock is subtracted when the order is placed. If any ingredient would go below
  zero, the order is rejected with the reason and nothing is saved.
- Orders: filter by status and date range (both dates are optional; leave them
  empty to see every date). Pick an order in the Order dropdown to see its items and
  total. Only Open orders can be changed. "Mark completed" doesn't touch stock;
  "Void order" gives the ingredients back.
- Inventory: two tabs at the top, Ingredients and Suppliers. The Ingredients tab has
  a low-stock warning, a "Low stock only" filter, restocking, and adding and editing
  ingredients. The Suppliers tab adds, edits, deactivates (soft delete) and
  reactivates suppliers; tick "Show inactive suppliers" to see deactivated ones.
- Customers: search by name or email, add, edit, deactivate and reactivate (tick
  "Include inactive customers" to see deactivated ones), and see the selected
  customer's order history.
- Reports: four tabs (Sales by day, Popular items, Best sellers, Low stock), each
  with a "Download CSV" button. Sales by day only counts Completed orders and can be
  filtered by date.

Things that are easy to miss:
- Tables show the raw database columns. Columns ending in `Id` (e.g. `IngredientId`)
  are keys, not amounts. Stock is the `QtyInStock` column, in the unit shown in `Unit`
  (grams or ml); recipe amounts are per dish.
- Deactivated customers and suppliers and unavailable dishes stay in the database (so
  old orders still point at them) but are hidden from lists and dropdowns until you
  tick the matching "show/include inactive" box.
- If you have the app open in two browser tabs, reload one to see changes made in
  the other.

## Project structure
```
Database_Connection.py   entry point / home page (connection check)
pages/                   one file per page; Streamlit builds the sidebar from these
db/database.py           Database class: one MySQL connection, query helpers, begin/commit/rollback
repos/                   one class per area holding its SQL (MenuRepo, OrderRepo, InventoryRepo, ...)
sql/data-dump.sql        final database dump (schema + data + view + index)
sql/views_indexes.sql    source for the view and index (already in the dump)
sql/make_dump.py         regenerates data-dump.sql from your local database (Python 3.11+)
```

## Database
8 tables: `category`, `menu_item`, `item_ingredient` (recipes), `ingredient`,
`supplier`, `customer`, `orders`, `order_item`. Primary and foreign keys on every
table; CHECK constraints keep prices and stock non-negative, quantities positive and
order status one of Open / Completed / Voided.

## Rubric checklist
| # | Requirement | Where |
|---|---|---|
| 1 | Display records | Tables on every page (menu, orders + line items, ingredients, suppliers, customers + order history, reports) |
| 2 | Query with filters | Menu (category, show unavailable), Orders (status, date range), Inventory (low stock only, show inactive), Customers (search, include inactive), Reports (sales date range) |
| 3 | Create | Add menu item / recipe ingredient, place order, add ingredient, add supplier, add customer |
| 4 | Delete (soft) | Menu items (mark unavailable), suppliers and customers (deactivate); all can be restored |
| 5 | Update | Edit menu item, recipe amount, ingredient, supplier, customer; restock; complete or void an order |
| 6 | Transactions (commit/rollback) | `OrderRepo.place_order` (insert order + items, lock ingredient rows `FOR UPDATE`, check and subtract stock; any failure rolls back) and `OrderRepo.void_order` |
| 7 | CSV export | Reports page: Download CSV under each report |
| 8 | Group-by | Sales by day, popular items, best sellers, ingredient count per supplier |
| 9 | Subquery | Best sellers: items that sold more than the average item (`ReportRepo.above_average_items`) |
| 10 | Two 3-table joins | Popular items (4 tables: order_item, orders, menu_item, category); customer order history (orders, order_item, menu_item) |
| 11 | PK/FK constraints | `sql/data-dump.sql` |
| 12 | Views, indexes | View `v_low_stock` (Reports page, Low stock tab); index `idx_orders_status_date` (Orders page filters, Sales by day) |
| 13 | 5+ entities | 8 tables |

## Resources used
- Streamlit documentation (docs.streamlit.io): widgets, forms, multipage apps, session state, `st.secrets`
- MySQL 8.0 Reference Manual: CHECK constraints, transactions and `SELECT ... FOR UPDATE`, views, indexes, `mysqldump`
- MySQL Connector/Python Developer Guide
- pandas documentation
- CPSC 408 lecture material and earlier project deliverables (ER diagram, schema)
- Claude (Anthropic), used through Claude Code as an AI coding assistant for help writing,
  debugging and testing parts of the app

## Demo video
The screen recording of the full walkthrough is included with our Gradescope submission.
