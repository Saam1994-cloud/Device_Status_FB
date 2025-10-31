"""
Sample Data Generator
Creates realistic test data for the application
"""
from datetime import date, timedelta
from decimal import Decimal
import random
from faker import Faker
from sqlalchemy.orm import Session

from src.models import SessionLocal
from src.managers import (
    AuthManager, CurrencyManager, InventoryManager,
    ExpenseManager, ReportManager
)
import config


fake = Faker()


def generate_sample_data(db: Session):
    """Generate comprehensive sample data"""

    print("Generating sample data...")

    # Create managers
    auth_manager = AuthManager(db)
    currency_manager = CurrencyManager(db)
    inventory_manager = InventoryManager(db)
    expense_manager = ExpenseManager(db)

    # 1. Create users
    print("Creating users...")
    try:
        admin = auth_manager.create_user(
            username="admin",
            password="admin123",
            full_name="Administrator",
            role=config.ROLE_ADMIN
        )
        print(f"  Created admin user: {admin.username}")
    except:
        print("  Admin already exists")

    try:
        operator = auth_manager.create_user(
            username="operator",
            password="operator123",
            full_name="John Doe",
            role=config.ROLE_OPERATOR
        )
        print(f"  Created operator user: {operator.username}")
    except:
        print("  Operator already exists")

    # 2. Create currency rates (last 90 days)
    print("Creating currency rates...")
    today = date.today()
    base_rate = 50000  # Starting rate

    for i in range(90, -1, -1):
        rate_date = today - timedelta(days=i)
        # Simulate rate fluctuations
        rate = base_rate + random.randint(-2000, 2000) + (i * 10)  # Trending upward

        try:
            currency_manager.add_rate(
                rate_date=rate_date,
                eur_to_toman=Decimal(str(rate)),
                user_id=1
            )
        except:
            pass  # Rate might already exist

    print(f"  Created currency rates for last 90 days")

    # 3. Create products
    print("Creating products...")
    products = []

    product_data = [
        {"name": "Laptop Computer", "sku": "ELEC-001", "category": "Electronics", "unit": "pcs"},
        {"name": "Office Chair", "sku": "FURN-001", "category": "Furniture", "unit": "pcs"},
        {"name": "USB Cable", "sku": "ELEC-002", "category": "Electronics", "unit": "pcs"},
        {"name": "Desk Lamp", "sku": "FURN-002", "category": "Furniture", "unit": "pcs"},
        {"name": "Wireless Mouse", "sku": "ELEC-003", "category": "Electronics", "unit": "pcs"},
        {"name": "Keyboard", "sku": "ELEC-004", "category": "Electronics", "unit": "pcs"},
        {"name": "Monitor 24 inch", "sku": "ELEC-005", "category": "Electronics", "unit": "pcs"},
        {"name": "Notebook A4", "sku": "STAT-001", "category": "Stationery", "unit": "pcs"},
        {"name": "Pen Set", "sku": "STAT-002", "category": "Stationery", "unit": "box"},
        {"name": "Printer Paper", "sku": "STAT-003", "category": "Stationery", "unit": "box"},
    ]

    for p_data in product_data:
        try:
            product = inventory_manager.create_product(
                name=p_data["name"],
                sku=p_data["sku"],
                category=p_data["category"],
                unit=p_data["unit"],
                description=fake.sentence()
            )
            products.append(product)
            print(f"  Created product: {product.name}")
        except:
            print(f"  Product {p_data['sku']} already exists")
            # Get existing product
            from src.models import Product
            product = db.query(Product).filter(Product.sku == p_data['sku']).first()
            if product:
                products.append(product)

    # 4. Create purchases
    print("Creating purchases...")

    for i in range(10):
        purchase_date = today - timedelta(days=random.randint(5, 80))
        supplier = fake.company()

        # Random number of items per purchase
        num_items = random.randint(1, 3)
        selected_products = random.sample(products, min(num_items, len(products)))

        items = []
        for product in selected_products:
            items.append({
                'product_id': product.id,
                'quantity': random.randint(10, 100),
                'unit_price_eur': Decimal(str(random.uniform(50, 500)))
            })

        try:
            purchase = inventory_manager.create_purchase(
                purchase_date=purchase_date,
                supplier_name=supplier,
                items=items,
                reference_number=f"PO-{fake.random_int(1000, 9999)}",
                user_id=1
            )
            print(f"  Created purchase {purchase.id} from {supplier}")
        except Exception as e:
            print(f"  Failed to create purchase: {e}")

    # 5. Create sales
    print("Creating sales...")

    for i in range(15):
        sale_date = today - timedelta(days=random.randint(0, 60))
        customer = fake.company()

        # Random product
        product = random.choice(products)

        # Get available quantity
        inventory_info = inventory_manager.get_product_inventory(product.id)
        available_qty = inventory_info['total_quantity']

        if available_qty > 0:
            # Sell a portion
            qty_to_sell = min(random.randint(1, 10), available_qty)

            items = [{
                'product_id': product.id,
                'quantity': qty_to_sell,
                'unit_price_toman': Decimal(str(random.randint(2000000, 10000000)))
            }]

            try:
                sale = inventory_manager.create_sale(
                    sale_date=sale_date,
                    customer_name=customer,
                    items=items,
                    reference_number=f"SO-{fake.random_int(1000, 9999)}",
                    user_id=1
                )
                print(f"  Created sale {sale.id} to {customer}")
            except Exception as e:
                print(f"  Failed to create sale: {e}")

    # 6. Create expenses
    print("Creating expenses...")

    for i in range(20):
        expense_date = today - timedelta(days=random.randint(0, 80))
        category = random.choice(config.EXPENSE_CATEGORIES)

        try:
            expense = expense_manager.create_expense(
                expense_date=expense_date,
                category=category,
                description=fake.sentence(),
                amount_eur=Decimal(str(random.uniform(100, 5000))),
                user_id=1
            )
            print(f"  Created expense {expense.id}: {category}")
        except Exception as e:
            print(f"  Failed to create expense: {e}")

    # 7. Allocate some expenses to purchases
    print("Allocating expenses to purchases...")

    from src.models import Purchase, Expense

    unallocated_expenses = expense_manager.get_unallocated_expenses()
    purchases = db.query(Purchase).limit(5).all()

    for i, expense in enumerate(unallocated_expenses[:5]):
        if i < len(purchases):
            try:
                expense_manager.allocate_expense_to_purchase(
                    expense_id=expense.id,
                    purchase_id=purchases[i].id
                )
                print(f"  Allocated expense {expense.id} to purchase {purchases[i].id}")
            except Exception as e:
                print(f"  Failed to allocate expense: {e}")

    print("\nSample data generation complete!")
    print("\nLogin credentials:")
    print("  Admin - Username: admin, Password: admin123")
    print("  Operator - Username: operator, Password: operator123")


def main():
    """Main function"""
    db = SessionLocal()
    try:
        generate_sample_data(db)
    finally:
        db.close()


if __name__ == "__main__":
    main()
