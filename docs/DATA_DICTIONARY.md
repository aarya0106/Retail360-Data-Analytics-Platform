# Retail360 Data Dictionary

## 1. `data/raw/orders_demo.csv` (1,500 rows, 14 columns)
| Column | Type | Description |
| :--- | :--- | :--- |
| `order_id` | VARCHAR(20) | Primary key (`ORD000001` – `ORD001500`) |
| `order_date` | DATE | Order transaction date (`2024-01-02` to `2025-12-30`) |
| `customer_id` | VARCHAR(20) | Foreign key referencing `customers_demo.csv` |
| `product` | VARCHAR(100) | Product name (10 distinct SKUs) |
| `category` | VARCHAR(50) | Product category (`Electronics`, `Sports`, `Home`, `Fashion`, `Beauty`, `Books`) |
| `quantity` | INT | Units purchased per order |
| `unit_price` | DECIMAL(12,2) | Catalog unit price in USD |
| `discount_pct` | DECIMAL(5,2) | Fractional discount rate (`0.00` to `0.20`) |
| `region` | VARCHAR(30) | Sales territory (`Central`, `East`, `North`, `South`, `West`) |
| `sales_channel` | VARCHAR(30) | Acquisition channel (`Marketplace`, `Mobile App`, `Web`) |
| `order_status` | VARCHAR(20) | Fulfillment state (`Delivered`, `Cancelled`, `Returned`) |
| `revenue` | DECIMAL(14,2) | `quantity * unit_price * (1 - discount_pct)` for Delivered orders; `0.00` otherwise |
| `cost` | DECIMAL(14,2) | Direct product cost in USD (`0.00` for Cancelled/Returned) |
| `profit` | DECIMAL(14,2) | `revenue - cost` in USD |

## 2. `data/raw/customers_demo.csv` (770 rows, 4 columns)
| Column | Type | Description |
| :--- | :--- | :--- |
| `customer_id` | VARCHAR(20) | Primary key (`C00001` – `C00770`) |
| `customer_segment` | VARCHAR(30) | Initial CRM tier (`New`, `Returning`, `Loyal`) |
| `signup_date` | DATE | Account registration date |
| `city` | VARCHAR(50) | Customer city (`Chennai`, `Hyderabad`, `Kolkata`, `Jaipur`, etc.) |
