"""
Currency Rate Model
"""
from sqlalchemy import Column, Integer, Numeric, Date, DateTime, CheckConstraint
from sqlalchemy.sql import func
from .base import Base
from datetime import date


class CurrencyRate(Base):
    __tablename__ = "currency_rates"

    id = Column(Integer, primary_key=True, autoincrement=True)
    rate_date = Column(Date, unique=True, nullable=False, index=True)
    eur_to_toman = Column(Numeric(15, 4), nullable=False)  # Euro to Toman rate
    created_at = Column(DateTime, server_default=func.now(), nullable=False)
    created_by = Column(Integer, nullable=True)  # User ID

    __table_args__ = (
        CheckConstraint('eur_to_toman > 0', name='check_positive_rate'),
    )

    def __repr__(self):
        return f"<CurrencyRate(date={self.rate_date}, rate={self.eur_to_toman})>"

    @staticmethod
    def validate_date(rate_date: date) -> bool:
        """Validate that date is not in the future"""
        return rate_date <= date.today()
