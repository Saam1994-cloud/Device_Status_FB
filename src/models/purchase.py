"""
Purchase Models
"""
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, Text
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base


class Purchase(Base):
    __tablename__ = "purchases"

    id = Column(Integer, primary_key=True, autoincrement=True)
    purchase_date = Column(Date, nullable=False, index=True)
    supplier_name = Column(String(200), nullable=False)
    reference_number = Column(String(100), nullable=True, unique=True)

    total_eur = Column(Numeric(15, 4), nullable=False)
    total_toman = Column(Numeric(20, 4), nullable=False)
    eur_to_toman_rate = Column(Numeric(15, 4), nullable=False)

    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    items = relationship("PurchaseItem", back_populates="purchase", cascade="all, delete-orphan")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        return f"<Purchase(id={self.id}, date={self.purchase_date}, supplier='{self.supplier_name}')>"


class PurchaseItem(Base):
    __tablename__ = "purchase_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    purchase_id = Column(Integer, ForeignKey("purchases.id", ondelete="CASCADE"), nullable=False, index=True)
    product_id = Column(Integer, ForeignKey("products.id"), nullable=False, index=True)

    quantity = Column(Numeric(15, 4), nullable=False)
    unit_price_eur = Column(Numeric(15, 4), nullable=False)
    total_eur = Column(Numeric(15, 4), nullable=False)
    total_toman = Column(Numeric(20, 4), nullable=False)

    # Relationships
    purchase = relationship("Purchase", back_populates="items")
    product = relationship("Product", back_populates="purchase_items")
    inventory_batch = relationship("InventoryBatch", back_populates="purchase_item", uselist=False)

    def __repr__(self):
        return f"<PurchaseItem(id={self.id}, purchase_id={self.purchase_id}, product_id={self.product_id})>"
