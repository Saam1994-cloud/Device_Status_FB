# Import-Export Manager - Usage Guide

## Getting Started

### First Run

1. **Launch the application**:
   ```bash
   python main.py
   ```

2. **Login with default credentials**:
   - Username: `admin`
   - Password: `admin123`

3. **Change password** (recommended):
   - Go to Admin → Manage Users
   - Change the default password

### Setting Up the System

#### Step 1: Add Currency Rates

Before entering any transactions, you must add exchange rates:

1. Navigate to **Currency Rates** (from toolbar or View menu)
2. For each date you plan to enter transactions:
   - Select the date
   - Enter EUR to Toman rate (e.g., 55000)
   - Click "Add Rate"

**Tip**: Import multiple rates at once:
- Create a CSV file with columns: `date,rate`
- Example:
  ```
  date,rate
  2024-01-01,50000
  2024-01-02,50100
  2024-01-03,50200
  ```
- Click "Import from CSV" and select your file

#### Step 2: Create Products

1. Go to **Inventory** → **Products** tab
2. Click "Add New Product"
3. Fill in required fields:
   - **SKU**: Unique identifier (e.g., "ELEC-001")
   - **Name**: Product name (e.g., "Laptop Computer")
   - **Category**: Product category (e.g., "Electronics")
   - **Unit**: Measurement unit (pcs, kg, box, etc.)
   - **Description**: Optional details

## Daily Operations

### Recording a Purchase

When you buy products from a supplier:

1. Go to **Inventory** → **Purchases** tab
2. Click "Create Purchase Order"
3. Enter purchase details:
   - **Date**: When you purchased (cannot be future)
   - **Supplier**: Supplier name
   - **Reference No**: Invoice/PO number (optional)
   - **Product**: Select from dropdown
   - **Quantity**: Amount purchased
   - **Unit Price**: Price per unit **in EUR**

4. Click "Create Purchase"

**What happens**:
- System gets exchange rate for that date
- Converts EUR to Toman automatically
- Creates inventory batch for FIFO tracking
- Updates stock levels

**Example**:
- Date: 2024-10-15
- Product: Laptop Computer
- Quantity: 50 pcs
- Unit Price: €500
- Rate on 2024-10-15: 55,000 TMN
- Total: €25,000 = 1,375,000,000 TMN

### Recording a Sale

When you sell products:

1. Go to **Inventory** → **Sales** tab
2. Click "Create Sale"
3. Enter sale details:
   - **Date**: When you sold
   - **Customer**: Customer name
   - **Product**: Select from dropdown
   - **Quantity**: Amount sold
   - **Unit Price**: Price per unit **in Toman**

4. Click "Create Sale"

**What happens**:
- System checks available inventory
- Applies FIFO (uses oldest stock first)
- Calculates COGS from batch costs
- Converts Toman to EUR
- Calculates profit automatically

**Example**:
- Date: 2024-10-20
- Product: Laptop Computer
- Quantity: 10 pcs
- Unit Price: 40,000,000 TMN
- Rate on 2024-10-20: 56,000 TMN
- Revenue: €7,142.86
- COGS: €5,000 (from purchase batch)
- Profit: €2,142.86

### Managing Expenses

#### Adding an Expense

1. Go to **Expenses**
2. Click "Add Expense"
3. Enter details:
   - **Date**: Expense date
   - **Category**: Select from list (Shipping, Customs, etc.)
   - **Description**: What it's for
   - **Amount**: In EUR
   - **Notes**: Optional details

#### Allocating Expenses to Inventory

To include expenses in product cost:

1. Click "Allocate to Purchase"
2. Select:
   - **Expense**: The expense to allocate
   - **Purchase**: Which purchase it relates to
3. Click "Allocate"

**What happens**:
- Expense is split proportionally across all items in that purchase
- Inventory batch costs are updated
- Future sales will use updated costs in COGS

**Example**:
- Purchase had 2 products:
  - Product A: €10,000 (50% of total)
  - Product B: €10,000 (50% of total)
- Shipping expense: €1,000
- Allocation:
  - Product A gets: €500 (50%)
  - Product B gets: €500 (50%)

## Viewing Reports

### Profit & Loss Report

1. Go to **Reports**
2. Select date range:
   - Start Date
   - End Date
3. Click "Generate Report"

The report shows:
- **Revenue**: Total sales
- **COGS**: Cost of goods sold (from FIFO)
- **Gross Profit**: Revenue - COGS
- **Expenses**: Operating expenses
- **Net Profit**: Gross Profit - Expenses
- **Margins**: Profitability percentages

Available in both EUR and Toman.

### Sales by Product

Shows for each product:
- Quantity sold
- Revenue
- COGS
- Profit
- Margin %

Use this to identify your most profitable products.

### Expenses by Category

Shows breakdown of expenses by category with percentages.

### Export to Excel

Click "Export to Excel" to save reports for further analysis.

## Understanding Inventory

### Current Inventory View

Go to **Inventory** → **Current Inventory** tab to see:
- Products in stock
- Quantities available
- Total value
- Number of batches
- Age of oldest batch

### FIFO Explained

**First-In-First-Out** means oldest stock is sold first.

**Example**:
1. Purchase 1 (Jan 1): 100 units @ €10 = €1,000
2. Purchase 2 (Feb 1): 100 units @ €12 = €1,200
3. Sale (Mar 1): 150 units

**FIFO deduction**:
- Take 100 units from Purchase 1 @ €10 = €1,000
- Take 50 units from Purchase 2 @ €12 = €600
- Total COGS = €1,600

### Low Stock Alerts

Dashboard shows products below threshold (default: 10 units).

## Tips and Best Practices

### Daily Workflow

1. **Morning**: Add today's exchange rate
2. **As they happen**: Enter purchases and sales
3. **Weekly**: Review expenses, allocate to purchases
4. **Monthly**: Generate P&L report

### Data Accuracy

- **Enter rates daily**: Don't wait, rates change
- **Reference numbers**: Use actual invoice numbers
- **Descriptions**: Be clear for future reference
- **Regular backups**: File → Backup Database

### Understanding Margins

- **Good gross margin**: 30-50%
- **Watch for**: Declining margins (costs rising?)
- **Compare**: Product margins to find best sellers

### Common Scenarios

#### "I bought in USD, not EUR"
Convert USD to EUR first, then enter in EUR.

#### "I have old inventory from before the system"
Create "opening stock" purchases with:
- Date: When you acquired them
- Price: Your actual cost
- Add appropriate currency rate for that date

#### "I returned goods to supplier"
Currently not built-in. Contact support.

#### "I need multi-currency sales"
System supports EUR purchases, Toman sales. Other currencies need manual conversion.

## Troubleshooting

### "No currency rate found"
Add rate for that date or earlier. System looks for most recent rate on or before transaction date.

### "Insufficient inventory"
Check available stock in Current Inventory tab. You may need to record a purchase first.

### "Cannot allocate expense"
Expense might already be allocated. Check if "Allocated" column shows "Yes".

### Database seems corrupted
Restore from backup:
1. Close application
2. Copy backup file from `backups/` folder
3. Replace `data/import_export.db`
4. Restart application

## Keyboard Shortcuts

- **Ctrl+D**: Go to Dashboard
- **Enter**: Submit forms
- **Esc**: Close dialogs

## Getting Help

- Check this guide
- Review sample data (if generated)
- Check audit logs for transaction history

---

**Remember**: Always backup before making major changes!
