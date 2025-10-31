"""
Expense Models
"""
from sqlalchemy import Column, Integer, String, Numeric, Date, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from .base import Base


class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expense_date = Column(Date, nullable=False, index=True)
    category = Column(String(100), nullable=False, index=True)
    description = Column(Text, nullable=False)

    amount_eur = Column(Numeric(15, 4), nullable=True)
    amount_toman = Column(Numeric(20, 4), nullable=True)
    eur_to_toman_rate = Column(Numeric(15, 4), nullable=False)

    # If expense is linked to a specific purchase batch
    purchase_id = Column(Integer, ForeignKey("purchases.id"), nullable=True, index=True)
    is_allocated = Column(Boolean, default=False, nullable=False)

    reference_number = Column(String(100), nullable=True)
    notes = Column(Text, nullable=True)

    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True)

    # Relationships
    purchase = relationship("Purchase")
    allocations = relationship("ExpenseAllocation", back_populates="expense", cascade="all, delete-orphan")
    creator = relationship("User", foreign_keys=[created_by])

    def __repr__(self):
        return f"<Expense(id={self.id}, date={self.expense_date}, category='{self.category}')>"

    @property
    def total_eur(self) -> float:
        """Get expense amount in EUR"""
        if self.amount_eur:
            return float(self.amount_eur)
        elif self.amount_toman:
            return float(self.amount_toman) / float(self.eur_to_toman_rate)
        return 0.0

    @property
    def total_toman(self) -> float:
        """Get expense amount in Toman"""
        if self.amount_toman:
            return float(self.amount_toman)
        elif self.amount_eur:
            return float(self.amount_eur) * float(self.eur_to_toman_rate)
        return 0.0


class ExpenseAllocation(Base):
    """Track how expenses are allocated to inventory batches"""
    __tablename__ = "expense_allocations"

    id = Column(Integer, primary_key=True, autoincrement=True)
    expense_id = Column(Integer, ForeignKey("expenses.id", ondelete="CASCADE"), nullable=False, index=True)
    inventory_batch_id = Column(Integer, ForeignKey("inventory_batches.id"), nullable=False, index=True)

    allocated_amount_eur = Column(Numeric(15, 4), nullable=False)
    allocated_per_unit_eur = Column(Numeric(15, 4), nullable=False)
    quantity_affected = Column(Numeric(15, 4), nullable=False)

    proportion = Column(Numeric(10, 6), nullable=False)  # Proportion of total expense

    created_at = Column(DateTime, server_default=func.now(), nullable=False)

    # Relationships
    expense = relationship("Expense", back_populates="allocations")
    inventory_batch = relationship("InventoryBatch")

    def __repr__(self):
        return f"<ExpenseAllocation(expense_id={self.expense_id}, batch_id={self.inventory_batch_id})>"
