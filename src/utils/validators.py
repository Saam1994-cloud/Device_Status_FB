"""
Validation Functions
"""
import re
from datetime import date, datetime
from typing import Union
from decimal import Decimal


def validate_positive_number(value: Union[int, float, Decimal], field_name: str = "Value") -> bool:
    """
    Validate that a number is positive

    Args:
        value: The number to validate
        field_name: Name of the field for error messages

    Returns:
        True if valid

    Raises:
        ValueError: If validation fails
    """
    if value is None:
        raise ValueError(f"{field_name} cannot be None")

    numeric_value = float(value)
    if numeric_value <= 0:
        raise ValueError(f"{field_name} must be positive (got {numeric_value})")

    return True


def validate_non_negative_number(value: Union[int, float, Decimal], field_name: str = "Value") -> bool:
    """Validate that a number is non-negative"""
    if value is None:
        raise ValueError(f"{field_name} cannot be None")

    numeric_value = float(value)
    if numeric_value < 0:
        raise ValueError(f"{field_name} must be non-negative (got {numeric_value})")

    return True


def validate_date(date_value: Union[str, date], field_name: str = "Date") -> date:
    """
    Validate and parse date

    Args:
        date_value: Date string (YYYY-MM-DD) or date object
        field_name: Name of the field for error messages

    Returns:
        Validated date object

    Raises:
        ValueError: If date is invalid
    """
    if isinstance(date_value, date):
        return date_value

    if isinstance(date_value, str):
        try:
            return datetime.strptime(date_value, "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"{field_name} must be in YYYY-MM-DD format (got '{date_value}')")

    raise ValueError(f"{field_name} must be a date or string")


def validate_date_not_future(date_value: Union[str, date], field_name: str = "Date") -> date:
    """
    Validate that date is not in the future

    Args:
        date_value: Date to validate
        field_name: Name of the field for error messages

    Returns:
        Validated date object

    Raises:
        ValueError: If date is in the future
    """
    validated_date = validate_date(date_value, field_name)

    if validated_date > date.today():
        raise ValueError(f"{field_name} cannot be in the future (got {validated_date})")

    return validated_date


def validate_email(email: str) -> bool:
    """
    Validate email format

    Args:
        email: Email address to validate

    Returns:
        True if valid

    Raises:
        ValueError: If email is invalid
    """
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValueError(f"Invalid email format: {email}")
    return True


def validate_username(username: str) -> bool:
    """
    Validate username (alphanumeric and underscore only, 3-50 chars)

    Args:
        username: Username to validate

    Returns:
        True if valid

    Raises:
        ValueError: If username is invalid
    """
    if not username:
        raise ValueError("Username cannot be empty")

    if len(username) < 3 or len(username) > 50:
        raise ValueError("Username must be between 3 and 50 characters")

    pattern = r'^[a-zA-Z0-9_]+$'
    if not re.match(pattern, username):
        raise ValueError("Username can only contain letters, numbers, and underscores")

    return True


def validate_quantity(quantity: Union[int, float, Decimal], available: Union[int, float, Decimal] = None) -> bool:
    """
    Validate quantity for sales/purchases

    Args:
        quantity: Quantity to validate
        available: Available quantity (optional, for sales)

    Returns:
        True if valid

    Raises:
        ValueError: If validation fails
    """
    validate_positive_number(quantity, "Quantity")

    if available is not None:
        if float(quantity) > float(available):
            raise ValueError(f"Quantity ({quantity}) exceeds available stock ({available})")

    return True
