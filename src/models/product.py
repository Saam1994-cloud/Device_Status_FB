"""
Product Model
"""
from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(200), nullable=False, index=True)
    sku = Column(String(100), unique=True, nullable=False, index=True)
    description = Column(Text, nullable=True)
    unit = Column(String(50), nullable=False, default="pcs")  # unit of measurement
    category = Column(String(100), nullable=True, index=True)
    is_active = Column(Boolean, default=True, nullable=False)
    vat_rate = Column(Numeric(5, 2), default=0.0, nullable=True)  # Optional VAT %
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())

    # Relationships
    inventory_batches = relationship("InventoryBatch", back_populates="product", cascade="all, delete-orphan")
    purchase_items = relationship("PurchaseItem", back_populates="product")
    sale_items = relationship("SaleItem", back_populates="product")

    def __repr__(self):
        return f"<Product(id={self.id}, sku='{self.sku}', name='{self.name}')>"

    @property
    def total_quantity(self) -> float:
        """Calculate total available quantity from all batches"""
        return sum(batch.remaining_quantity for batch in self.inventory_batches if batch.remaining_quantity > 0)

    @property
    def total_value_eur(self) -> float:
        """Calculate total inventory value in EUR"""
        return sum(batch.remaining_quantity * batch.unit_price_eur for batch in self.inventory_batches if batch.remaining_quantity > 0)
