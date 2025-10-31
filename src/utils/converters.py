"""
Conversion Functions
"""
from decimal import Decimal, ROUND_HALF_UP
from typing import Union
import config


def float_to_decimal(value: Union[float, int, str], precision: int = 4) -> Decimal:
    """
    Convert float to Decimal with specified precision

    Args:
        value: Value to convert
        precision: Number of decimal places

    Returns:
        Decimal value
    """
    if value is None:
        return Decimal('0')

    if isinstance(value, Decimal):
        return value.quantize(Decimal(10) ** -precision, rounding=ROUND_HALF_UP)

    decimal_value = Decimal(str(value))
    return decimal_value.quantize(Decimal(10) ** -precision, rounding=ROUND_HALF_UP)


def decimal_to_float(value: Union[Decimal, float, int]) -> float:
    """
    Convert Decimal to float

    Args:
        value: Value to convert

    Returns:
        Float value
    """
    if value is None:
        return 0.0

    return float(value)


def toman_to_rial(toman: Union[float, Decimal, int]) -> Decimal:
    """
    Convert Toman to Rial

    Args:
        toman: Amount in Toman

    Returns:
        Amount in Rial
    """
    if toman is None:
        return Decimal('0')

    return float_to_decimal(toman) * Decimal(str(config.TOMAN_TO_RIAL_RATIO))


def rial_to_toman(rial: Union[float, Decimal, int]) -> Decimal:
    """
    Convert Rial to Toman

    Args:
        rial: Amount in Rial

    Returns:
        Amount in Toman
    """
    if rial is None:
        return Decimal('0')

    return float_to_decimal(rial) / Decimal(str(config.TOMAN_TO_RIAL_RATIO))


def eur_to_toman(eur: Union[float, Decimal, int], rate: Union[float, Decimal, int]) -> Decimal:
    """
    Convert EUR to Toman using exchange rate

    Args:
        eur: Amount in EUR
        rate: EUR to Toman exchange rate

    Returns:
        Amount in Toman
    """
    if eur is None or rate is None:
        return Decimal('0')

    return float_to_decimal(eur) * float_to_decimal(rate)


def toman_to_eur(toman: Union[float, Decimal, int], rate: Union[float, Decimal, int]) -> Decimal:
    """
    Convert Toman to EUR using exchange rate

    Args:
        toman: Amount in Toman
        rate: EUR to Toman exchange rate

    Returns:
        Amount in EUR
    """
    if toman is None or rate is None or float(rate) == 0:
        return Decimal('0')

    return float_to_decimal(toman) / float_to_decimal(rate)
