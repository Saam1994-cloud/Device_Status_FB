"""
Formatting Functions
"""
from datetime import date, datetime
from decimal import Decimal
from typing import Union


def format_currency_eur(amount: Union[float, Decimal, int], symbol: str = "€") -> str:
    """
    Format amount as EUR currency

    Args:
        amount: Amount to format
        symbol: Currency symbol

    Returns:
        Formatted currency string
    """
    if amount is None:
        return f"{symbol}0.00"

    return f"{symbol}{float(amount):,.2f}"


def format_currency_toman(amount: Union[float, Decimal, int], symbol: str = "TMN") -> str:
    """
    Format amount as Toman currency

    Args:
        amount: Amount to format
        symbol: Currency symbol

    Returns:
        Formatted currency string
    """
    if amount is None:
        return f"{float(0):,.0f} {symbol}"

    return f"{float(amount):,.0f} {symbol}"


def format_date(date_value: Union[date, datetime, str], format_str: str = "%Y-%m-%d") -> str:
    """
    Format date

    Args:
        date_value: Date to format
        format_str: Format string

    Returns:
        Formatted date string
    """
    if date_value is None:
        return ""

    if isinstance(date_value, str):
        return date_value

    if isinstance(date_value, datetime):
        return date_value.strftime(format_str)

    if isinstance(date_value, date):
        return date_value.strftime(format_str)

    return str(date_value)


def format_datetime(dt: Union[datetime, str], format_str: str = "%Y-%m-%d %H:%M:%S") -> str:
    """
    Format datetime

    Args:
        dt: Datetime to format
        format_str: Format string

    Returns:
        Formatted datetime string
    """
    if dt is None:
        return ""

    if isinstance(dt, str):
        return dt

    if isinstance(dt, datetime):
        return dt.strftime(format_str)

    return str(dt)


def format_percentage(value: Union[float, Decimal, int], decimals: int = 2) -> str:
    """
    Format value as percentage

    Args:
        value: Value to format (e.g., 0.15 for 15%)
        decimals: Number of decimal places

    Returns:
        Formatted percentage string
    """
    if value is None:
        return "0.00%"

    return f"{float(value):.{decimals}f}%"


def format_number(value: Union[float, Decimal, int], decimals: int = 2) -> str:
    """
    Format number with thousand separators

    Args:
        value: Number to format
        decimals: Number of decimal places

    Returns:
        Formatted number string
    """
    if value is None:
        return "0.00"

    return f"{float(value):,.{decimals}f}"
