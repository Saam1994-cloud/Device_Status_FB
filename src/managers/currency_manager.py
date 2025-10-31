"""
Currency Rate Manager
Handles currency conversions and historical rate lookups
"""
from datetime import date
from decimal import Decimal
from typing import Optional, List, Dict
from sqlalchemy.orm import Session
from sqlalchemy import desc

from src.models import CurrencyRate
from src.utils.validators import validate_date_not_future, validate_positive_number
from src.utils.converters import float_to_decimal


class CurrencyManager:
    """Manager for currency rate operations"""

    def __init__(self, db: Session):
        self.db = db

    def add_rate(self, rate_date: date, eur_to_toman: Decimal, user_id: Optional[int] = None) -> CurrencyRate:
        """
        Add a new currency rate

        Args:
            rate_date: Date of the rate
            eur_to_toman: EUR to Toman exchange rate
            user_id: ID of user creating the rate

        Returns:
            Created CurrencyRate object

        Raises:
            ValueError: If validation fails or date already exists
        """
        # Validate inputs
        validated_date = validate_date_not_future(rate_date, "Rate date")
        validate_positive_number(eur_to_toman, "Exchange rate")

        # Check if rate already exists for this date
        existing = self.db.query(CurrencyRate).filter(
            CurrencyRate.rate_date == validated_date
        ).first()

        if existing:
            raise ValueError(f"Currency rate already exists for {validated_date}")

        # Create new rate
        rate = CurrencyRate(
            rate_date=validated_date,
            eur_to_toman=float_to_decimal(eur_to_toman),
            created_by=user_id
        )

        self.db.add(rate)
        self.db.commit()
        self.db.refresh(rate)

        return rate

    def update_rate(self, rate_id: int, eur_to_toman: Decimal) -> CurrencyRate:
        """
        Update an existing currency rate

        Args:
            rate_id: ID of the rate to update
            eur_to_toman: New exchange rate

        Returns:
            Updated CurrencyRate object

        Raises:
            ValueError: If rate not found or validation fails
        """
        rate = self.db.query(CurrencyRate).filter(CurrencyRate.id == rate_id).first()

        if not rate:
            raise ValueError(f"Currency rate with ID {rate_id} not found")

        validate_positive_number(eur_to_toman, "Exchange rate")

        rate.eur_to_toman = float_to_decimal(eur_to_toman)
        self.db.commit()
        self.db.refresh(rate)

        return rate

    def delete_rate(self, rate_id: int) -> bool:
        """
        Delete a currency rate

        Args:
            rate_id: ID of the rate to delete

        Returns:
            True if deleted successfully

        Raises:
            ValueError: If rate not found or is in use
        """
        rate = self.db.query(CurrencyRate).filter(CurrencyRate.id == rate_id).first()

        if not rate:
            raise ValueError(f"Currency rate with ID {rate_id} not found")

        # Note: In production, check if rate is referenced by transactions
        # For now, we'll allow deletion

        self.db.delete(rate)
        self.db.commit()

        return True

    def get_rate_for_date(self, transaction_date: date) -> Optional[CurrencyRate]:
        """
        Get exchange rate for a specific date using historical lookup
        Finds the most recent rate on or before the transaction date

        Args:
            transaction_date: Date to get rate for

        Returns:
            CurrencyRate object or None if no rate found

        Raises:
            ValueError: If no rate available
        """
        # Find the most recent rate on or before the transaction date
        rate = self.db.query(CurrencyRate).filter(
            CurrencyRate.rate_date <= transaction_date
        ).order_by(
            desc(CurrencyRate.rate_date)
        ).first()

        if not rate:
            raise ValueError(
                f"No currency rate found for date {transaction_date}. "
                f"Please add a rate on or before this date."
            )

        return rate

    def get_rate_value_for_date(self, transaction_date: date) -> Decimal:
        """
        Get exchange rate value for a specific date

        Args:
            transaction_date: Date to get rate for

        Returns:
            Exchange rate as Decimal

        Raises:
            ValueError: If no rate available
        """
        rate = self.get_rate_for_date(transaction_date)
        return float_to_decimal(rate.eur_to_toman)

    def get_all_rates(self, start_date: Optional[date] = None, end_date: Optional[date] = None) -> List[CurrencyRate]:
        """
        Get all currency rates, optionally filtered by date range

        Args:
            start_date: Start of date range (inclusive)
            end_date: End of date range (inclusive)

        Returns:
            List of CurrencyRate objects
        """
        query = self.db.query(CurrencyRate)

        if start_date:
            query = query.filter(CurrencyRate.rate_date >= start_date)

        if end_date:
            query = query.filter(CurrencyRate.rate_date <= end_date)

        return query.order_by(desc(CurrencyRate.rate_date)).all()

    def import_rates_from_list(self, rates_data: List[Dict], user_id: Optional[int] = None) -> Dict[str, int]:
        """
        Bulk import rates from a list of dictionaries

        Args:
            rates_data: List of dicts with 'date' and 'rate' keys
            user_id: ID of user importing rates

        Returns:
            Dict with 'imported' and 'skipped' counts
        """
        imported = 0
        skipped = 0

        for data in rates_data:
            try:
                rate_date = validate_date_not_future(data['date'])
                rate_value = float_to_decimal(data['rate'])

                # Check if exists
                existing = self.db.query(CurrencyRate).filter(
                    CurrencyRate.rate_date == rate_date
                ).first()

                if existing:
                    # Update existing
                    existing.eur_to_toman = rate_value
                    imported += 1
                else:
                    # Create new
                    new_rate = CurrencyRate(
                        rate_date=rate_date,
                        eur_to_toman=rate_value,
                        created_by=user_id
                    )
                    self.db.add(new_rate)
                    imported += 1

            except Exception as e:
                print(f"Error importing rate: {e}")
                skipped += 1

        self.db.commit()

        return {
            'imported': imported,
            'skipped': skipped
        }

    def get_rate_trends(self, days: int = 30) -> List[Dict]:
        """
        Get rate trends for visualization

        Args:
            days: Number of days to look back

        Returns:
            List of dicts with date and rate
        """
        from datetime import timedelta

        end_date = date.today()
        start_date = end_date - timedelta(days=days)

        rates = self.get_all_rates(start_date, end_date)

        return [
            {
                'date': rate.rate_date,
                'rate': float(rate.eur_to_toman)
            }
            for rate in rates
        ]
