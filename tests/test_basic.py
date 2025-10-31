"""
Basic Tests for Import-Export Manager
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import date, timedelta
from decimal import Decimal

from src.models import SessionLocal, init_db
from src.managers import (
    AuthManager, CurrencyManager, InventoryManager,
    ExpenseManager, ReportManager
)


def test_database_initialization():
    """Test database creation"""
    print("Testing database initialization...")
    try:
        init_db()
        print("✓ Database initialized successfully")
        return True
    except Exception as e:
        print(f"✗ Database initialization failed: {e}")
        return False


def test_user_creation():
    """Test user creation"""
    print("\nTesting user creation...")
    db = SessionLocal()
    try:
        auth_manager = AuthManager(db)

        # Create admin user
        admin = auth_manager.create_user(
            username="test_admin",
            password="test123",
            full_name="Test Admin",
            role="admin"
        )

        print(f"✓ Created admin user: {admin.username}")

        # Test login
        logged_in = auth_manager.login("test_admin", "test123")
        print(f"✓ Login successful: {logged_in.username}")

        return True

    except Exception as e:
        print(f"✗ User creation failed: {e}")
        return False
    finally:
        db.close()


def test_currency_rates():
    """Test currency rate management"""
    print("\nTesting currency rate management...")
    db = SessionLocal()
    try:
        currency_manager = CurrencyManager(db)

        # Add rate
        rate = currency_manager.add_rate(
            rate_date=date.today(),
            eur_to_toman=Decimal("55000"),
            user_id=1
        )

        print(f"✓ Added currency rate: {rate.rate_date} = {rate.eur_to_toman}")

        # Get rate
        retrieved_rate = currency_manager.get_rate_for_date(date.today())
        print(f"✓ Retrieved rate: {retrieved_rate.eur_to_toman}")

        return True

    except Exception as e:
        print(f"✗ Currency rate test failed: {e}")
        return False
    finally:
        db.close()


def test_inventory_operations():
    """Test inventory operations"""
    print("\nTesting inventory operations...")
    db = SessionLocal()
    try:
        inventory_manager = InventoryManager(db)
        currency_manager = CurrencyManager(db)

        # Ensure currency rate exists
        try:
            currency_manager.add_rate(
                rate_date=date.today(),
                eur_to_toman=Decimal("55000"),
                user_id=1
            )
        except:
            pass  # Rate might already exist

        # Create product
        product = inventory_manager.create_product(
            name="Test Product",
            sku="TEST-001",
            unit="pcs",
            category="Test"
        )

        print(f"✓ Created product: {product.name}")

        # Create purchase
        purchase = inventory_manager.create_purchase(
            purchase_date=date.today(),
            supplier_name="Test Supplier",
            items=[{
                'product_id': product.id,
                'quantity': 100,
                'unit_price_eur': 10.50
            }],
            user_id=1
        )

        print(f"✓ Created purchase: {purchase.id}, Total: €{purchase.total_eur}")

        # Check inventory
        inventory_info = inventory_manager.get_product_inventory(product.id)
        print(f"✓ Inventory quantity: {inventory_info['total_quantity']}")

        # Create sale
        sale = inventory_manager.create_sale(
            sale_date=date.today(),
            customer_name="Test Customer",
            items=[{
                'product_id': product.id,
                'quantity': 10,
                'unit_price_toman': 1000000
            }],
            user_id=1
        )

        print(f"✓ Created sale: {sale.id}, Profit: €{sale.gross_profit_eur:.2f}")

        # Check updated inventory
        updated_inventory = inventory_manager.get_product_inventory(product.id)
        print(f"✓ Updated inventory: {updated_inventory['total_quantity']}")

        return True

    except Exception as e:
        print(f"✗ Inventory test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_expense_allocation():
    """Test expense allocation"""
    print("\nTesting expense allocation...")
    db = SessionLocal()
    try:
        expense_manager = ExpenseManager(db)
        inventory_manager = InventoryManager(db)

        # Create expense
        expense = expense_manager.create_expense(
            expense_date=date.today(),
            category="Shipping",
            description="Test shipping expense",
            amount_eur=Decimal("500"),
            user_id=1
        )

        print(f"✓ Created expense: {expense.category}, Amount: €{expense.total_eur}")

        # Get a purchase to allocate to
        from src.models import Purchase
        purchase = db.query(Purchase).first()

        if purchase:
            # Allocate expense
            allocations = expense_manager.allocate_expense_to_purchase(
                expense_id=expense.id,
                purchase_id=purchase.id
            )

            print(f"✓ Allocated expense to {len(allocations)} inventory batches")

        return True

    except Exception as e:
        print(f"✗ Expense allocation test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def test_profit_loss():
    """Test P&L calculation"""
    print("\nTesting P&L calculation...")
    db = SessionLocal()
    try:
        report_manager = ReportManager(db)

        # Calculate P&L for last 30 days
        end_date = date.today()
        start_date = end_date - timedelta(days=30)

        pl_data = report_manager.calculate_profit_loss(start_date, end_date)

        print(f"✓ P&L Report:")
        print(f"  Revenue: €{pl_data['eur']['revenue']}")
        print(f"  COGS: €{pl_data['eur']['cogs']}")
        print(f"  Gross Profit: €{pl_data['eur']['gross_profit']}")
        print(f"  Expenses: €{pl_data['eur']['total_expenses']}")
        print(f"  Net Profit: €{pl_data['eur']['net_profit']}")
        print(f"  Margin: {pl_data['metrics']['net_margin_pct']}%")

        return True

    except Exception as e:
        print(f"✗ P&L test failed: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        db.close()


def run_all_tests():
    """Run all tests"""
    print("=" * 60)
    print("Running Import-Export Manager Tests")
    print("=" * 60)

    tests = [
        test_database_initialization,
        test_user_creation,
        test_currency_rates,
        test_inventory_operations,
        test_expense_allocation,
        test_profit_loss
    ]

    results = []
    for test in tests:
        results.append(test())

    print("\n" + "=" * 60)
    print(f"Test Results: {sum(results)}/{len(results)} passed")
    print("=" * 60)

    return all(results)


if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
