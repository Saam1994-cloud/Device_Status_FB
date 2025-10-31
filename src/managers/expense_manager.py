"""
Expense Manager
Handles expense tracking and allocation to inventory batches
"""
from datetime import date
from decimal import Decimal
from typing import List, Dict, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_

from src.models import Expense, ExpenseAllocation, InventoryBatch, Purchase
from src.managers.currency_manager import CurrencyManager
from src.utils.validators import validate_positive_number, validate_date_not_future
from src.utils.converters import float_to_decimal


class ExpenseManager:
    """Manager for expense operations and allocation"""

    def __init__(self, db: Session):
        self.db = db
        self.currency_manager = CurrencyManager(db)

    def create_expense(self, expense_date: date, category: str, description: str,
                      amount_eur: Optional[Decimal] = None,
                      amount_toman: Optional[Decimal] = None,
                      purchase_id: Optional[int] = None,
                      reference_number: str = None,
                      notes: str = None,
                      user_id: int = None) -> Expense:
        """
        Create an expense

        Args:
            expense_date: Date of expense
            category: Expense category
            description: Expense description
            amount_eur: Amount in EUR (if applicable)
            amount_toman: Amount in Toman (if applicable)
            purchase_id: Related purchase ID (for allocation)
            reference_number: Reference number
            notes: Additional notes
            user_id: User creating the expense

        Returns:
            Created Expense object

        Raises:
            ValueError: If validation fails
        """
        validated_date = validate_date_not_future(expense_date)

        # At least one amount must be provided
        if not amount_eur and not amount_toman:
            raise ValueError("Either EUR or Toman amount must be provided")

        # Get exchange rate
        rate = self.currency_manager.get_rate_value_for_date(validated_date)

        # Validate amounts
        if amount_eur:
            validate_positive_number(amount_eur, "EUR amount")
            amount_eur = float_to_decimal(amount_eur)

        if amount_toman:
            validate_positive_number(amount_toman, "Toman amount")
            amount_toman = float_to_decimal(amount_toman)

        # Verify purchase exists if provided
        if purchase_id:
            purchase = self.db.query(Purchase).filter(Purchase.id == purchase_id).first()
            if not purchase:
                raise ValueError(f"Purchase with ID {purchase_id} not found")

        expense = Expense(
            expense_date=validated_date,
            category=category,
            description=description,
            amount_eur=amount_eur,
            amount_toman=amount_toman,
            eur_to_toman_rate=rate,
            purchase_id=purchase_id,
            is_allocated=False,
            reference_number=reference_number,
            notes=notes,
            created_by=user_id
        )

        self.db.add(expense)
        self.db.commit()
        self.db.refresh(expense)

        return expense

    def allocate_expense_to_purchase(self, expense_id: int, purchase_id: int) -> List[ExpenseAllocation]:
        """
        Allocate an expense to a purchase's inventory batches proportionally

        Args:
            expense_id: Expense ID
            purchase_id: Purchase ID to allocate to

        Returns:
            List of ExpenseAllocation objects

        Raises:
            ValueError: If expense or purchase not found, or already allocated
        """
        expense = self.db.query(Expense).filter(Expense.id == expense_id).first()
        if not expense:
            raise ValueError(f"Expense with ID {expense_id} not found")

        if expense.is_allocated:
            raise ValueError("Expense is already allocated")

        purchase = self.db.query(Purchase).filter(Purchase.id == purchase_id).first()
        if not purchase:
            raise ValueError(f"Purchase with ID {purchase_id} not found")

        # Get all inventory batches for this purchase
        batches = self.db.query(InventoryBatch).join(
            InventoryBatch.purchase_item
        ).filter(
            InventoryBatch.purchase_item.has(purchase_id=purchase_id)
        ).all()

        if not batches:
            raise ValueError(f"No inventory batches found for purchase {purchase_id}")

        # Calculate total value of the purchase in EUR
        total_purchase_value_eur = sum(
            float(batch.initial_quantity) * float(batch.unit_price_eur)
            for batch in batches
        )

        if total_purchase_value_eur == 0:
            raise ValueError("Purchase has zero value, cannot allocate")

        # Get expense amount in EUR
        expense_amount_eur = float_to_decimal(expense.total_eur)

        # Allocate proportionally to each batch
        allocations = []

        for batch in batches:
            batch_value_eur = float_to_decimal(batch.initial_quantity) * float_to_decimal(batch.unit_price_eur)
            proportion = batch_value_eur / float_to_decimal(total_purchase_value_eur)

            allocated_amount_eur = expense_amount_eur * proportion
            allocated_per_unit_eur = allocated_amount_eur / float_to_decimal(batch.initial_quantity)

            # Update batch with allocated expense
            batch.allocated_expense_eur = float_to_decimal(batch.allocated_expense_eur) + allocated_per_unit_eur
            batch.end_price_eur = float_to_decimal(batch.unit_price_eur) + float_to_decimal(batch.allocated_expense_eur)

            # Create allocation record
            allocation = ExpenseAllocation(
                expense_id=expense_id,
                inventory_batch_id=batch.id,
                allocated_amount_eur=allocated_amount_eur,
                allocated_per_unit_eur=allocated_per_unit_eur,
                quantity_affected=batch.initial_quantity,
                proportion=proportion
            )

            self.db.add(allocation)
            allocations.append(allocation)

        # Mark expense as allocated
        expense.is_allocated = True
        expense.purchase_id = purchase_id

        self.db.commit()

        return allocations

    def get_expense_allocations(self, expense_id: int) -> List[ExpenseAllocation]:
        """
        Get all allocations for an expense

        Args:
            expense_id: Expense ID

        Returns:
            List of ExpenseAllocation objects
        """
        return self.db.query(ExpenseAllocation).filter(
            ExpenseAllocation.expense_id == expense_id
        ).all()

    def get_unallocated_expenses(self, start_date: Optional[date] = None,
                                end_date: Optional[date] = None) -> List[Expense]:
        """
        Get unallocated expenses

        Args:
            start_date: Start date filter
            end_date: End date filter

        Returns:
            List of unallocated Expense objects
        """
        query = self.db.query(Expense).filter(Expense.is_allocated == False)

        if start_date:
            query = query.filter(Expense.expense_date >= start_date)

        if end_date:
            query = query.filter(Expense.expense_date <= end_date)

        return query.order_by(Expense.expense_date.desc()).all()

    def get_expenses_by_category(self, start_date: Optional[date] = None,
                                 end_date: Optional[date] = None) -> Dict[str, Decimal]:
        """
        Get expenses grouped by category

        Args:
            start_date: Start date filter
            end_date: End date filter

        Returns:
            Dict mapping category to total amount in EUR
        """
        query = self.db.query(Expense)

        if start_date:
            query = query.filter(Expense.expense_date >= start_date)

        if end_date:
            query = query.filter(Expense.expense_date <= end_date)

        expenses = query.all()

        category_totals = {}
        for expense in expenses:
            category = expense.category
            amount = float_to_decimal(expense.total_eur)

            if category in category_totals:
                category_totals[category] += amount
            else:
                category_totals[category] = amount

        return category_totals

    def get_all_expenses(self, start_date: Optional[date] = None,
                        end_date: Optional[date] = None) -> List[Expense]:
        """
        Get all expenses with optional date filtering

        Args:
            start_date: Start date filter
            end_date: End date filter

        Returns:
            List of Expense objects
        """
        query = self.db.query(Expense)

        if start_date:
            query = query.filter(Expense.expense_date >= start_date)

        if end_date:
            query = query.filter(Expense.expense_date <= end_date)

        return query.order_by(Expense.expense_date.desc()).all()

    def delete_expense(self, expense_id: int) -> bool:
        """
        Delete an expense (only if not allocated)

        Args:
            expense_id: Expense ID

        Returns:
            True if deleted

        Raises:
            ValueError: If expense not found or is allocated
        """
        expense = self.db.query(Expense).filter(Expense.id == expense_id).first()
        if not expense:
            raise ValueError(f"Expense with ID {expense_id} not found")

        if expense.is_allocated:
            raise ValueError("Cannot delete allocated expense. Deallocate first.")

        self.db.delete(expense)
        self.db.commit()

        return True
