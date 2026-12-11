-- Views and indexes (rubric #12).
-- Already included in data-dump.sql, so you do NOT need to run this file
-- (running it after the dump fails because the index already exists).
-- It's kept as the readable source for the view and index we wrote.
--
-- PK and FK columns are already indexed automatically by InnoDB, so the index
-- below is one we chose for our own queries.

USE restaurant_order_inventory;

-- Low-stock ingredients with the supplier to call.
-- Used by ReportRepo.low_stock() (Reports page -> Low stock tab).
CREATE OR REPLACE VIEW v_low_stock AS
SELECT i.IngredientId,
       i.Name AS Ingredient,
       i.QtyInStock,
       i.ReorderLevel,
       i.Unit,
       i.ReorderLevel - i.QtyInStock AS Shortfall,
       s.Name AS Supplier,
       s.ContactEmail,
       s.Phone
FROM ingredient i
JOIN supplier s ON s.SupplierId = i.SupplierId
WHERE i.QtyInStock <= i.ReorderLevel;

-- Speeds up filtering orders by status and date range:
-- the sales report (Status = 'Completed' AND OrderDate in range) and the Orders page filters.
CREATE INDEX idx_orders_status_date ON orders (Status, OrderDate);
