"""
Inventory Batch Model - for FIFO tracking
"""
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, CheckConstraint
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base
from decimal import Decimal


class InventoryBatch(Base):
    __tablename__ = "inventory_batches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False, index=True)
    purchase_item_id = Column(Integer, ForeignKey("purchase_items.id"), nullable=True)

    purchase_date = Column(Date, nullable=False, index=True)  # For FIFO sorting
    initial_quantity = Column(Numeric(15, 4), nullable=False)
    remaining_quantity = Column(Numeric(15, 4), nullable=False)

    # Costs in EUR
    unit_price_eur = Column(Numeric(15, 4), nullable=False)  # Base purchase price
    allocated_expense_eur = Column(Numeric(15, 4), default=0.0, nullable=False)  # Allocated expenses

    # Total cost per unit (base + allocated expenses)
    # This is the "end price" used for COGS calculation
    end_price_eur = Column(Numeric(15, 4), nullable=False)

    # Conversion rate at purchase time
    eur_to_toman_rate = Column(Numeric(15, 4), nullable=False)

    # Supplier reference
    supplier_name = Column(String(200), nullable=True)
    batch_reference = Column(String(100), nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    __table_args__ = (
        CheckConstraint('initial_quantity > 0', name='check_positive_initial_qty'),
        CheckConstraint('remaining_quantity >= 0', name='check_non_negative_remaining_qty'),
        CheckConstraint('remaining_quantity <= initial_quantity', name='check_remaining_lte_initial'),
        CheckConstraint('unit_price_eur > 0', name='check_positive_unit_price'),
        CheckConstraint('end_price_eur > 0', name='check_positive_end_price'),
    )

    # Relationships
    product = relationship("Product", back_populates="inventory_batches")
    purchase_item = relationship("PurchaseItem", back_populates="inventory_batch", uselist=False)

    def __repr__(self):
        return f"<InventoryBatch(id={self.id}, product_id={self.product_id}, remaining={self.remaining_quantity})>"

    @property
    def is_depleted(self) -> bool:
        """Check if batch is completely used"""
        return float(self.remaining_quantity) <= 0

    @property
    def unit_price_toman(self) -> Decimal:
        """Get unit price in Toman"""
        return Decimal(str(self.unit_price_eur)) * Decimal(str(self.eur_to_toman_rate))

    @property
    def end_price_toman(self) -> Decimal:
        """Get end price (with allocated expenses) in Toman"""
        return Decimal(str(self.end_price_eur)) * Decimal(str(self.eur_to_toman_rate))

    def deduct_quantity(self, quantity: Decimal) -> Decimal:
        """
        Deduct quantity from batch (for FIFO)
        Returns the amount actually deducted
        """
        quantity_to_deduct = min(Decimal(str(self.remaining_quantity)), quantity)
        self.remaining_quantity = Decimal(str(self.remaining_quantity)) - quantity_to_deduct
        return quantity_to_deduct

    def add_allocated_expense(self, expense_per_unit_eur: Decimal):
        """
        Add allocated expense to the batch
        Updates end_price_eur accordingly
        """
        self.allocated_expense_eur = Decimal(str(self.allocated_expense_eur)) + expense_per_unit_eur
        self.end_price_eur = Decimal(str(self.unit_price_eur)) + Decimal(str(self.allocated_expense_eur))
