"""
Sale Models
"""
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base


class Sale(Base):
    __tablename__ = "sales"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_date = Column(Date, nullable=False, index=True)
    customer_name = Column(String(200), nullable=False)
    reference_number = Column(String(100), nullable=True, unique=True)

    total_toman = Column(Numeric(20, 4), nullable=False)
    total_eur = Column(Numeric(15, 4), nullable=False)
    eur_to_toman_rate = Column(Numeric(15, 4), nullable=False)

    # COGS (Cost of Goods Sold) - calculated from inventory batches
    total_cogs_eur = Column(Numeric(15, 4), default=0.0, nullable=False)
    total_cogs_toman = Column(Numeric(20, 4), default=0.0, nullable=False)

    is_return = Column(Boolean, default=False, nullable=False)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    items = relationship("SaleItem", back_populates="sale", cascade="all, delete-orphan")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        return f"<Sale(id={self.id}, date={self.sale_date}, customer='{self.customer_name}')>"

    @property
    def gross_profit_eur(self) -> float:
        """Calculate gross profit in EUR"""
        return float(self.total_eur) - float(self.total_cogs_eur)

    @property
    def gross_profit_toman(self) -> float:
        """Calculate gross profit in Toman"""
        return float(self.total_toman) - float(self.total_cogs_toman)

    @property
    def margin_percentage(self) -> float:
        """Calculate profit margin percentage"""
        if float(self.total_eur) > 0:
            return (self.gross_profit_eur / float(self.total_eur)) * 100
        return 0.0


class SaleItem(Base):
    __tablename__ = "sale_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_id = Column(Integer, ForeignKey("sales.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)

    quantity = Column(Numeric(15, 4), nullable=False)
    unit_price_toman = Column(Numeric(20, 4), nullable=False)
    total_toman = Column(Numeric(20, 4), nullable=False)
    total_eur = Column(Numeric(15, 4), nullable=False)

    # COGS for this item (from FIFO batches)
    unit_cogs_eur = Column(Numeric(15, 4), default=0.0, nullable=False)
    total_cogs_eur = Column(Numeric(15, 4), default=0.0, nullable=False)

    # Relationships
    sale = relationship("Sale", back_populates="items")
    product = relationship("Product", back_populates="sale_items")
    batch_deductions = relationship("SaleItemBatchDeduction", back_populates="sale_item", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<SaleItem(id={self.id}, sale_id={self.sale_id}, product_id={self.product_id})>"


class SaleItemBatchDeduction(Base):
    """Track which inventory batches were used for each sale item (FIFO trail)"""
    __tablename__ = "sale_item_batch_deductions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    sale_item_id = Column(Integer, ForeignKey("sale_items.id", ondelete="CASCADE"), nullable=False, index=True)
    inventory_batch_id = Column(Integer, ForeignKey("inventory_batches.id"), nullable=False, index=True)

    quantity_deducted = Column(Numeric(15, 4), nullable=False)
    unit_cost_eur = Column(Numeric(15, 4), nullable=False)  # end_price from batch at deduction time

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # Relationships
    sale_item = relationship("SaleItem", back_populates="batch_deductions")
    inventory_batch = relationship("InventoryBatch")

    def __repr__(self):
        return f"<SaleItemBatchDeduction(sale_item_id={self.sale_item_id}, batch_id={self.inventory_batch_id}, qty={self.quantity_deducted})>"
