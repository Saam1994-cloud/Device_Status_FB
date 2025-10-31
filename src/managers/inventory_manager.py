"""
Inventory Manager
Handles inventory operations with FIFO logic
"""
from datetime import date
from decimal import Decimal
from typing import List, Dict, Optional, Tuple
from sqlalchemy.orm import Session
from sqlalchemy import and_, func

from src.models import (
    Product, InventoryBatch, Purchase, PurchaseItem,
    Sale, SaleItem, SaleItemBatchDeduction
)
from src.managers.currency_manager import CurrencyManager
from src.utils.validators import validate_positive_number, validate_date_not_future
from src.utils.converters import float_to_decimal


class InventoryManager:
    """Manager for inventory operations with FIFO"""

    def __init__(self, db: Session):
        self.db = db
        self.currency_manager = CurrencyManager(db)

    def create_product(self, name: str, sku: str, unit: str = "pcs",
                      description: str = None, category: str = None,
                      vat_rate: Decimal = None) -> Product:
        """
        Create a new product

        Args:
            name: Product name
            sku: Stock keeping unit (unique identifier)
            unit: Unit of measurement
            description: Product description
            category: Product category
            vat_rate: VAT rate percentage

        Returns:
            Created Product object

        Raises:
            ValueError: If SKU already exists
        """
        # Check if SKU exists
        existing = self.db.query(Product).filter(Product.sku == sku).first()
        if existing:
            raise ValueError(f"Product with SKU '{sku}' already exists")

        product = Product(
            name=name,
            sku=sku,
            unit=unit,
            description=description,
            category=category,
            vat_rate=float_to_decimal(vat_rate) if vat_rate else None
        )

        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)

        return product

    def create_purchase(self, purchase_date: date, supplier_name: str,
                       items: List[Dict], reference_number: str = None,
                       notes: str = None, user_id: int = None) -> Purchase:
        """
        Create a purchase and update inventory

        Args:
            purchase_date: Date of purchase
            supplier_name: Supplier name
            items: List of dicts with product_id, quantity, unit_price_eur
            reference_number: Purchase reference number
            notes: Additional notes
            user_id: User creating the purchase

        Returns:
            Created Purchase object

        Raises:
            ValueError: If validation fails
        """
        validated_date = validate_date_not_future(purchase_date)

        # Get exchange rate for the purchase date
        rate = self.currency_manager.get_rate_value_for_date(validated_date)

        # Calculate totals
        total_eur = Decimal('0')
        purchase_items = []

        for item_data in items:
            product_id = item_data['product_id']
            quantity = float_to_decimal(item_data['quantity'])
            unit_price_eur = float_to_decimal(item_data['unit_price_eur'])

            validate_positive_number(quantity, "Quantity")
            validate_positive_number(unit_price_eur, "Unit price")

            # Verify product exists
            product = self.db.query(Product).filter(Product.id == product_id).first()
            if not product:
                raise ValueError(f"Product with ID {product_id} not found")

            item_total_eur = quantity * unit_price_eur
            item_total_toman = item_total_eur * rate

            total_eur += item_total_eur

            purchase_items.append({
                'product_id': product_id,
                'quantity': quantity,
                'unit_price_eur': unit_price_eur,
                'total_eur': item_total_eur,
                'total_toman': item_total_toman
            })

        total_toman = total_eur * rate

        # Create purchase
        purchase = Purchase(
            purchase_date=validated_date,
            supplier_name=supplier_name,
            reference_number=reference_number,
            total_eur=total_eur,
            total_toman=total_toman,
            eur_to_toman_rate=rate,
            notes=notes,
            created_by=user_id
        )

        self.db.add(purchase)
        self.db.flush()  # Get purchase ID

        # Create purchase items and inventory batches
        for item_data in purchase_items:
            purchase_item = PurchaseItem(
                purchase_id=purchase.id,
                **item_data
            )
            self.db.add(purchase_item)
            self.db.flush()  # Get purchase_item ID

            # Create inventory batch
            batch = InventoryBatch(
                product_id=item_data['product_id'],
                purchase_item_id=purchase_item.id,
                purchase_date=validated_date,
                initial_quantity=item_data['quantity'],
                remaining_quantity=item_data['quantity'],
                unit_price_eur=item_data['unit_price_eur'],
                allocated_expense_eur=Decimal('0'),
                end_price_eur=item_data['unit_price_eur'],  # Initially same as unit price
                eur_to_toman_rate=rate,
                supplier_name=supplier_name,
                batch_reference=reference_number
            )
            self.db.add(batch)

        self.db.commit()
        self.db.refresh(purchase)

        return purchase

    def create_sale(self, sale_date: date, customer_name: str,
                   items: List[Dict], reference_number: str = None,
                   notes: str = None, user_id: int = None,
                   is_return: bool = False) -> Sale:
        """
        Create a sale and deduct inventory using FIFO

        Args:
            sale_date: Date of sale
            customer_name: Customer name
            items: List of dicts with product_id, quantity, unit_price_toman
            reference_number: Sale reference number
            notes: Additional notes
            user_id: User creating the sale
            is_return: Whether this is a return

        Returns:
            Created Sale object

        Raises:
            ValueError: If validation fails or insufficient inventory
        """
        validated_date = validate_date_not_future(sale_date)

        # Get exchange rate for the sale date
        rate = self.currency_manager.get_rate_value_for_date(validated_date)

        # Calculate totals and prepare items
        total_toman = Decimal('0')
        total_cogs_eur = Decimal('0')
        sale_items = []

        for item_data in items:
            product_id = item_data['product_id']
            quantity = float_to_decimal(item_data['quantity'])
            unit_price_toman = float_to_decimal(item_data['unit_price_toman'])

            validate_positive_number(quantity, "Quantity")
            validate_positive_number(unit_price_toman, "Unit price")

            # Verify product exists
            product = self.db.query(Product).filter(Product.id == product_id).first()
            if not product:
                raise ValueError(f"Product with ID {product_id} not found")

            item_total_toman = quantity * unit_price_toman
            item_total_eur = item_total_toman / rate

            total_toman += item_total_toman

            # FIFO: Get inventory batches and calculate COGS
            cogs_info = self._calculate_cogs_fifo(product_id, quantity)

            if cogs_info['available_quantity'] < quantity:
                raise ValueError(
                    f"Insufficient inventory for {product.name}. "
                    f"Required: {quantity}, Available: {cogs_info['available_quantity']}"
                )

            total_cogs_eur += cogs_info['total_cogs']

            sale_items.append({
                'product_id': product_id,
                'quantity': quantity,
                'unit_price_toman': unit_price_toman,
                'total_toman': item_total_toman,
                'total_eur': item_total_eur,
                'unit_cogs_eur': cogs_info['total_cogs'] / quantity,
                'total_cogs_eur': cogs_info['total_cogs'],
                'batch_deductions': cogs_info['deductions']
            })

        total_eur = total_toman / rate
        total_cogs_toman = total_cogs_eur * rate

        # Create sale
        sale = Sale(
            sale_date=validated_date,
            customer_name=customer_name,
            reference_number=reference_number,
            total_toman=total_toman,
            total_eur=total_eur,
            eur_to_toman_rate=rate,
            total_cogs_eur=total_cogs_eur,
            total_cogs_toman=total_cogs_toman,
            is_return=is_return,
            notes=notes,
            created_by=user_id
        )

        self.db.add(sale)
        self.db.flush()  # Get sale ID

        # Create sale items and deduct inventory
        for item_data in sale_items:
            sale_item = SaleItem(
                sale_id=sale.id,
                product_id=item_data['product_id'],
                quantity=item_data['quantity'],
                unit_price_toman=item_data['unit_price_toman'],
                total_toman=item_data['total_toman'],
                total_eur=item_data['total_eur'],
                unit_cogs_eur=item_data['unit_cogs_eur'],
                total_cogs_eur=item_data['total_cogs_eur']
            )
            self.db.add(sale_item)
            self.db.flush()

            # Apply FIFO deductions
            for deduction in item_data['batch_deductions']:
                batch = self.db.query(InventoryBatch).filter(
                    InventoryBatch.id == deduction['batch_id']
                ).first()

                batch.remaining_quantity -= deduction['quantity']

                # Record deduction
                batch_deduction = SaleItemBatchDeduction(
                    sale_item_id=sale_item.id,
                    inventory_batch_id=batch.id,
                    quantity_deducted=deduction['quantity'],
                    unit_cost_eur=deduction['unit_cost']
                )
                self.db.add(batch_deduction)

        self.db.commit()
        self.db.refresh(sale)

        return sale

    def _calculate_cogs_fifo(self, product_id: int, quantity_needed: Decimal) -> Dict:
        """
        Calculate COGS using FIFO method

        Args:
            product_id: Product ID
            quantity_needed: Quantity to deduct

        Returns:
            Dict with total_cogs, deductions list, and available_quantity
        """
        # Get available batches ordered by purchase_date (FIFO)
        batches = self.db.query(InventoryBatch).filter(
            and_(
                InventoryBatch.product_id == product_id,
                InventoryBatch.remaining_quantity > 0
            )
        ).order_by(
            InventoryBatch.purchase_date.asc(),
            InventoryBatch.id.asc()
        ).all()

        total_available = sum(float(b.remaining_quantity) for b in batches)

        if total_available < float(quantity_needed):
            return {
                'total_cogs': Decimal('0'),
                'deductions': [],
                'available_quantity': float_to_decimal(total_available)
            }

        # Apply FIFO deduction
        remaining_needed = quantity_needed
        total_cogs = Decimal('0')
        deductions = []

        for batch in batches:
            if remaining_needed <= 0:
                break

            available_in_batch = float_to_decimal(batch.remaining_quantity)
            quantity_to_deduct = min(available_in_batch, remaining_needed)

            cost_for_deduction = quantity_to_deduct * float_to_decimal(batch.end_price_eur)
            total_cogs += cost_for_deduction

            deductions.append({
                'batch_id': batch.id,
                'quantity': quantity_to_deduct,
                'unit_cost': float_to_decimal(batch.end_price_eur)
            })

            remaining_needed -= quantity_to_deduct

        return {
            'total_cogs': total_cogs,
            'deductions': deductions,
            'available_quantity': float_to_decimal(total_available)
        }

    def get_product_inventory(self, product_id: int) -> Dict:
        """
        Get inventory summary for a product

        Args:
            product_id: Product ID

        Returns:
            Dict with inventory details
        """
        product = self.db.query(Product).filter(Product.id == product_id).first()
        if not product:
            raise ValueError(f"Product with ID {product_id} not found")

        batches = self.db.query(InventoryBatch).filter(
            and_(
                InventoryBatch.product_id == product_id,
                InventoryBatch.remaining_quantity > 0
            )
        ).order_by(InventoryBatch.purchase_date).all()

        total_quantity = sum(float(b.remaining_quantity) for b in batches)
        total_value_eur = sum(float(b.remaining_quantity) * float(b.end_price_eur) for b in batches)

        return {
            'product': product,
            'total_quantity': total_quantity,
            'total_value_eur': total_value_eur,
            'batches': batches,
            'batch_count': len(batches)
        }

    def get_low_stock_products(self, threshold: float = 10) -> List[Dict]:
        """
        Get products with low stock

        Args:
            threshold: Low stock threshold

        Returns:
            List of dicts with product and inventory info
        """
        # Get all products with their total quantities
        products = self.db.query(Product).filter(Product.is_active == True).all()

        low_stock = []

        for product in products:
            total_qty = sum(float(b.remaining_quantity) for b in product.inventory_batches if float(b.remaining_quantity) > 0)

            if total_qty < threshold:
                low_stock.append({
                    'product': product,
                    'quantity': total_qty,
                    'threshold': threshold
                })

        return low_stock

    def get_inventory_aging(self) -> List[Dict]:
        """
        Get inventory aging report

        Returns:
            List of batches with age information
        """
        from datetime import datetime

        batches = self.db.query(InventoryBatch).filter(
            InventoryBatch.remaining_quantity > 0
        ).order_by(InventoryBatch.purchase_date).all()

        aging_data = []
        today = date.today()

        for batch in batches:
            age_days = (today - batch.purchase_date).days

            aging_data.append({
                'batch': batch,
                'age_days': age_days,
                'product': batch.product,
                'quantity': float(batch.remaining_quantity),
                'value_eur': float(batch.remaining_quantity) * float(batch.end_price_eur)
            })

        return aging_data
