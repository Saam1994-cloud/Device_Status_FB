"""
Report Manager
Handles P&L calculation and report generation
"""
from datetime import date
from decimal import Decimal
from typing import Dict, List, Optional
from sqlalchemy.orm import Session
from sqlalchemy import and_, func
import pandas as pd

from src.models import Sale, SaleItem, Expense, Product, InventoryBatch
from src.utils.converters import float_to_decimal


class ReportManager:
    """Manager for report generation and P&L calculations"""

    def __init__(self, db: Session):
        self.db = db

    def calculate_profit_loss(self, start_date: date, end_date: date) -> Dict:
        """
        Calculate Profit & Loss for a date range

        Args:
            start_date: Start date of period
            end_date: End date of period

        Returns:
            Dict with P&L details in both EUR and Toman
        """
        # Get all sales in period
        sales = self.db.query(Sale).filter(
            and_(
                Sale.sale_date >= start_date,
                Sale.sale_date <= end_date,
                Sale.is_return == False
            )
        ).all()

        # Calculate revenue and COGS
        total_revenue_eur = sum(float(sale.total_eur) for sale in sales)
        total_revenue_toman = sum(float(sale.total_toman) for sale in sales)
        total_cogs_eur = sum(float(sale.total_cogs_eur) for sale in sales)
        total_cogs_toman = sum(float(sale.total_cogs_toman) for sale in sales)

        # Get all expenses in period
        expenses = self.db.query(Expense).filter(
            and_(
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            )
        ).all()

        # Calculate total expenses (separated by allocated and unallocated)
        allocated_expenses_eur = sum(
            float(exp.total_eur) for exp in expenses if exp.is_allocated
        )
        unallocated_expenses_eur = sum(
            float(exp.total_eur) for exp in expenses if not exp.is_allocated
        )
        total_expenses_eur = allocated_expenses_eur + unallocated_expenses_eur

        allocated_expenses_toman = sum(
            float(exp.total_toman) for exp in expenses if exp.is_allocated
        )
        unallocated_expenses_toman = sum(
            float(exp.total_toman) for exp in expenses if not exp.is_allocated
        )
        total_expenses_toman = allocated_expenses_toman + unallocated_expenses_toman

        # Calculate gross profit (Revenue - COGS)
        gross_profit_eur = total_revenue_eur - total_cogs_eur
        gross_profit_toman = total_revenue_toman - total_cogs_toman

        # Calculate net profit (Gross Profit - Expenses)
        # Note: Allocated expenses are already in COGS, so only subtract unallocated
        net_profit_eur = gross_profit_eur - unallocated_expenses_eur
        net_profit_toman = gross_profit_toman - unallocated_expenses_toman

        # Calculate margins
        gross_margin = (gross_profit_eur / total_revenue_eur * 100) if total_revenue_eur > 0 else 0
        net_margin = (net_profit_eur / total_revenue_eur * 100) if total_revenue_eur > 0 else 0

        return {
            'period': {
                'start_date': start_date,
                'end_date': end_date
            },
            'eur': {
                'revenue': float_to_decimal(total_revenue_eur),
                'cogs': float_to_decimal(total_cogs_eur),
                'gross_profit': float_to_decimal(gross_profit_eur),
                'allocated_expenses': float_to_decimal(allocated_expenses_eur),
                'unallocated_expenses': float_to_decimal(unallocated_expenses_eur),
                'total_expenses': float_to_decimal(total_expenses_eur),
                'net_profit': float_to_decimal(net_profit_eur)
            },
            'toman': {
                'revenue': float_to_decimal(total_revenue_toman),
                'cogs': float_to_decimal(total_cogs_toman),
                'gross_profit': float_to_decimal(gross_profit_toman),
                'allocated_expenses': float_to_decimal(allocated_expenses_toman),
                'unallocated_expenses': float_to_decimal(unallocated_expenses_toman),
                'total_expenses': float_to_decimal(total_expenses_toman),
                'net_profit': float_to_decimal(net_profit_toman)
            },
            'metrics': {
                'gross_margin_pct': float_to_decimal(gross_margin),
                'net_margin_pct': float_to_decimal(net_margin),
                'number_of_sales': len(sales),
                'number_of_expenses': len(expenses)
            }
        }

    def get_sales_by_product(self, start_date: date, end_date: date) -> List[Dict]:
        """
        Get sales breakdown by product

        Args:
            start_date: Start date
            end_date: End date

        Returns:
            List of dicts with product sales details
        """
        sale_items = self.db.query(
            SaleItem.product_id,
            Product.name,
            Product.sku,
            func.sum(SaleItem.quantity).label('total_quantity'),
            func.sum(SaleItem.total_eur).label('total_revenue_eur'),
            func.sum(SaleItem.total_toman).label('total_revenue_toman'),
            func.sum(SaleItem.total_cogs_eur).label('total_cogs_eur')
        ).join(
            Sale, SaleItem.sale_id == Sale.id
        ).join(
            Product, SaleItem.product_id == Product.id
        ).filter(
            and_(
                Sale.sale_date >= start_date,
                Sale.sale_date <= end_date,
                Sale.is_return == False
            )
        ).group_by(
            SaleItem.product_id,
            Product.name,
            Product.sku
        ).all()

        results = []
        for item in sale_items:
            revenue_eur = float(item.total_revenue_eur or 0)
            cogs_eur = float(item.total_cogs_eur or 0)
            profit_eur = revenue_eur - cogs_eur
            margin = (profit_eur / revenue_eur * 100) if revenue_eur > 0 else 0

            results.append({
                'product_id': item.product_id,
                'product_name': item.name,
                'sku': item.sku,
                'quantity_sold': float(item.total_quantity),
                'revenue_eur': float_to_decimal(revenue_eur),
                'revenue_toman': float_to_decimal(item.total_revenue_toman or 0),
                'cogs_eur': float_to_decimal(cogs_eur),
                'profit_eur': float_to_decimal(profit_eur),
                'margin_pct': float_to_decimal(margin)
            })

        return results

    def get_expenses_by_category(self, start_date: date, end_date: date) -> List[Dict]:
        """
        Get expenses breakdown by category

        Args:
            start_date: Start date
            end_date: End date

        Returns:
            List of dicts with category expense details
        """
        expenses = self.db.query(
            Expense.category,
            func.count(Expense.id).label('count'),
            func.sum(Expense.amount_eur).label('total_eur')
        ).filter(
            and_(
                Expense.expense_date >= start_date,
                Expense.expense_date <= end_date
            )
        ).group_by(
            Expense.category
        ).all()

        results = []
        total_amount = sum(float(exp.total_eur or 0) for exp in expenses)

        for exp in expenses:
            amount = float(exp.total_eur or 0)
            percentage = (amount / total_amount * 100) if total_amount > 0 else 0

            results.append({
                'category': exp.category,
                'count': exp.count,
                'amount_eur': float_to_decimal(amount),
                'percentage': float_to_decimal(percentage)
            })

        return results

    def get_monthly_trends(self, year: int) -> List[Dict]:
        """
        Get monthly sales and profit trends for a year

        Args:
            year: Year to analyze

        Returns:
            List of dicts with monthly data
        """
        trends = []

        for month in range(1, 13):
            if month == 12:
                start_date = date(year, month, 1)
                end_date = date(year, month, 31)
            else:
                start_date = date(year, month, 1)
                # Get last day of month
                import calendar
                last_day = calendar.monthrange(year, month)[1]
                end_date = date(year, month, last_day)

            pl = self.calculate_profit_loss(start_date, end_date)

            trends.append({
                'month': month,
                'month_name': start_date.strftime('%B'),
                'revenue_eur': float(pl['eur']['revenue']),
                'cogs_eur': float(pl['eur']['cogs']),
                'expenses_eur': float(pl['eur']['unallocated_expenses']),
                'profit_eur': float(pl['eur']['net_profit']),
                'sales_count': pl['metrics']['number_of_sales']
            })

        return trends

    def get_inventory_value_report(self) -> Dict:
        """
        Get current inventory value report

        Returns:
            Dict with inventory value details
        """
        batches = self.db.query(InventoryBatch).filter(
            InventoryBatch.remaining_quantity > 0
        ).all()

        total_quantity = sum(float(b.remaining_quantity) for b in batches)
        total_value_eur = sum(
            float(b.remaining_quantity) * float(b.end_price_eur)
            for b in batches
        )

        # Group by product
        product_values = {}
        for batch in batches:
            product_id = batch.product_id
            if product_id not in product_values:
                product_values[product_id] = {
                    'product': batch.product,
                    'quantity': 0,
                    'value_eur': 0
                }

            product_values[product_id]['quantity'] += float(batch.remaining_quantity)
            product_values[product_id]['value_eur'] += (
                float(batch.remaining_quantity) * float(batch.end_price_eur)
            )

        return {
            'total_quantity': float_to_decimal(total_quantity),
            'total_value_eur': float_to_decimal(total_value_eur),
            'products': list(product_values.values()),
            'batch_count': len(batches)
        }

    def export_to_dataframe(self, data: List[Dict]) -> pd.DataFrame:
        """
        Convert data to pandas DataFrame for export

        Args:
            data: List of dictionaries

        Returns:
            DataFrame
        """
        return pd.DataFrame(data)

    def get_top_products(self, start_date: date, end_date: date, limit: int = 10) -> List[Dict]:
        """
        Get top selling products by revenue

        Args:
            start_date: Start date
            end_date: End date
            limit: Number of products to return

        Returns:
            List of top products
        """
        products = self.get_sales_by_product(start_date, end_date)
        products.sort(key=lambda x: float(x['revenue_eur']), reverse=True)
        return products[:limit]
