# Import-Export Manager

A comprehensive Windows desktop application for managing import-export business operations with FIFO inventory tracking, expense allocation, and dual-currency (EUR/Toman) profit & loss reporting.

## Features

### Core Features
- **Currency Conversion Management**: Historical EUR to Toman exchange rates with automatic lookup
- **FIFO Inventory Tracking**: First-In-First-Out inventory management with batch-level tracking
- **Expense Allocation**: Proportional allocation of expenses to inventory batches
- **Dual-Currency P&L**: Complete profit & loss reporting in both EUR and Toman
- **User Authentication**: Role-based access control (Admin/Operator)
- **Audit Logging**: Complete audit trail of all operations
- **Data Import/Export**: CSV import for rates, Excel export for reports

### Key Capabilities
- **Purchase Management**: Record purchases in EUR with automatic Toman conversion
- **Sales Management**: Process sales in Toman with FIFO COGS calculation
- **Expense Management**: Track and allocate operational expenses
- **Reporting & Analytics**:
  - P&L statements
  - Sales by product
  - Expense breakdown by category
  - Inventory valuation
  - Monthly trends
- **Dashboard**: Real-time overview of key business metrics
- **Low Stock Alerts**: Automatic identification of products below threshold
- **Inventory Aging**: Track age of inventory batches

## Technology Stack

- **Language**: Python 3.12
- **GUI Framework**: PyQt6
- **Database**: SQLite with SQLAlchemy ORM
- **Data Analysis**: Pandas
- **Reporting**: ReportLab (PDF), openpyxl (Excel)
- **Security**: bcrypt for password hashing

## Installation

### Prerequisites
- Python 3.12 or higher
- pip (Python package manager)

### Setup Instructions

1. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

2. **Generate sample data** (optional):
   ```bash
   python src/utils/sample_data.py
   ```

3. **Run the application**:
   ```bash
   python main.py
   ```

## Default Login Credentials

- **Username**: `admin`
- **Password**: `admin123`

**IMPORTANT**: Change the default password immediately after first login!

## Quick Start Guide

### 1. Add Currency Rates
Before entering any transactions, add exchange rates:
- Go to **Currency Rates**
- Add rates for relevant dates
- Or import from CSV (format: date,rate)

### 2. Create Products
- Go to **Inventory** → **Products**
- Click "Add New Product"
- Enter SKU, name, category, unit

### 3. Record Purchases
- Go to **Inventory** → **Purchases**
- Click "Create Purchase Order"
- Enter supplier, date, and items (in EUR)

### 4. Record Sales
- Go to **Inventory** → **Sales**
- Click "Create Sale"
- Enter customer, date, and items (in Toman)
- FIFO automatically calculates COGS

### 5. Manage Expenses
- Go to **Expenses**
- Add expenses (in EUR)
- Optionally allocate to specific purchases

### 6. View Reports
- Go to **Reports**
- Select date range
- View P&L, sales by product, expenses
- Export to Excel

## Key Concepts

### FIFO (First-In-First-Out)
Sales automatically deduct from oldest inventory first, ensuring accurate cost tracking.

### Expense Allocation
Expenses can be allocated to purchases proportionally, updating the true cost of inventory.

### Dual-Currency
- Purchases in EUR, sales in Toman
- All conversions use historical rates
- P&L available in both currencies

## File Structure

```
Device_Status_FB/
├── main.py                 # Application entry point
├── config.py               # Configuration
├── requirements.txt        # Dependencies
├── src/
│   ├── models/            # Database models
│   ├── managers/          # Business logic
│   ├── ui/                # User interface
│   └── utils/             # Utilities
├── data/                  # Database (auto-created)
├── backups/               # Backups
└── logs/                  # Logs
```

## Troubleshooting

### Database Reset
```bash
rm data/import_export.db
python main.py
```

### Reinstall Dependencies
```bash
pip install -r requirements.txt --force-reinstall
```

## License

All rights reserved © 2024
