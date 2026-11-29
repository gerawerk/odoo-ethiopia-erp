# -*- coding: utf-8 -*-
"""
Ethiopian (Ge'ez) 13-Month Calendar Conversion & Fiscal Period Engine
Complying with Ministry of Revenues (MOR) and Ethiopian Accounting Standards.
"""

from datetime import date, datetime
from typing import Tuple, Union, Optional


ETHIOPIAN_MONTHS_AM = {
    1: 'መስከረም',
    2: 'ጥቅምት',
    3: 'ኅዳር',
    4: 'ታኅሣሥ',
    5: 'ጥር',
    6: 'የካቲት',
    7: 'መጋቢት',
    8: 'ሚያዝያ',
    9: 'ግንቦት',
    10: 'ሰኔ',
    11: 'ሐምሌ',
    12: 'ነሐሴ',
    13: 'ጳጉሜን',
}

ETHIOPIAN_MONTHS_EN = {
    1: 'Meskerem',
    2: 'Tikimt',
    3: 'Hidar',
    4: 'Tahsas',
    5: 'Tir',
    6: 'Yekatit',
    7: 'Megabit',
    8: 'Miyazya',
    9: 'Ginbot',
    10: 'Sene',
    11: 'Hamle',
    12: 'Nehase',
    13: 'Pagume',
}


def is_ethiopian_leap_year(et_year: int) -> bool:
    """Return True if the given Ethiopian year has 6 days in Pagume (leap year)."""
    return (et_year % 4) == 3


def gregorian_to_jdn(year: int, month: int, day: int) -> int:
    """Convert Gregorian Calendar date (Y, M, D) to Julian Day Number (JDN)."""
    a = (14 - month) // 12
    y = year + 4800 - a
    m = month + 12 * a - 3
    return day + (153 * m + 2) // 5 + 365 * y + y // 4 - y // 100 + y // 400 - 32045


def jdn_to_gregorian(jdn: int) -> Tuple[int, int, int]:
    """Convert Julian Day Number (JDN) to Gregorian Calendar date (Y, M, D)."""
    a = jdn + 32044
    b = (4 * a + 3) // 146097
    c = a - (146097 * b) // 4
    d = (4 * c + 3) // 1461
    e = c - (1461 * d) // 4
    m = (5 * e + 2) // 153
    day = e - (153 * m + 2) // 5 + 1
    month = m + 3 - 12 * (m // 10)
    year = 100 * b + d - 4800 + m // 10
    return year, month, day


def jdn_to_ethiopian(jdn: int) -> Tuple[int, int, int]:
    """Convert Julian Day Number (JDN) to Ethiopian Calendar date (Y, M, D)."""
    r = (jdn - 1723856) % 1461
    n = (r % 365) + 365 * (r // 1460)
    year = 4 * ((jdn - 1723856) // 1461) + (r // 365) - (r // 1460)
    month = (n // 30) + 1
    day = (n % 30) + 1
    return year, month, day


def ethiopian_to_jdn(year: int, month: int, day: int) -> int:
    """Convert Ethiopian Calendar date (Y, M, D) to Julian Day Number (JDN)."""
    return (1723856 + 365) + 365 * (year - 1) + (year // 4) + 30 * (month - 1) + day - 1


def _parse_date(dt: Union[date, datetime, str]) -> date:
    """Ensure input is converted to a standard datetime.date object."""
    if isinstance(dt, datetime):
        return dt.date()
    elif isinstance(dt, date):
        return dt
    elif isinstance(dt, str):
        return datetime.strptime(dt[:10], '%Y-%m-%d').date()
    raise ValueError(f"Cannot parse date from type {type(dt)}: {dt}")


def gregorian_to_ethiopian(dt: Union[date, datetime, str]) -> Tuple[int, int, int]:
    """
    Convert a Gregorian date to Ethiopian (Ge'ez) Calendar date.
    Returns: (et_year, et_month, et_day)
    """
    d = _parse_date(dt)
    jdn = gregorian_to_jdn(d.year, d.month, d.day)
    return jdn_to_ethiopian(jdn)


def ethiopian_to_gregorian(year: int, month: int, day: int) -> date:
    """
    Convert an Ethiopian (Ge'ez) Calendar date to a Gregorian date.
    Returns: datetime.date
    """
    if month < 1 or month > 13:
        raise ValueError(f"Invalid Ethiopian month: {month}. Must be 1 to 13.")
    
    max_days = 30
    if month == 13:
        max_days = 6 if is_ethiopian_leap_year(year) else 5
    
    if day < 1 or day > max_days:
        raise ValueError(
            f"Invalid Ethiopian day {day} for month {month} in year {year}. "
            f"Maximum allowable days is {max_days}."
        )

    jdn = ethiopian_to_jdn(year, month, day)
    gy, gm, gd = jdn_to_gregorian(jdn)
    return date(gy, gm, gd)


def format_ethiopian_date(dt: Optional[Union[date, datetime, str]], lang: str = 'am') -> str:
    """
    Format a Gregorian date into official Ethiopian date string.
    lang='am': 'ኅዳር 20, 2019 ዓ.ም.'
    lang='en': 'Hidar 20, 2019 E.C.'
    """
    if not dt:
        return ''
    et_year, et_month, et_day = gregorian_to_ethiopian(dt)
    if lang == 'en':
        month_name = ETHIOPIAN_MONTHS_EN.get(et_month, f"Month {et_month}")
        return f"{month_name} {et_day}, {et_year} E.C."
    else:
        month_name = ETHIOPIAN_MONTHS_AM.get(et_month, f"ወር {et_month}")
        return f"{month_name} {et_day}, {et_year} ዓ.ም."


def format_dual_date(dt: Optional[Union[date, datetime, str]], lang: str = 'am') -> str:
    """
    Return dual Gregorian and Ethiopian formatted date representation.
    Example: '2026-11-29 (ኅዳር 20, 2019 ዓ.ም.)'
    """
    if not dt:
        return ''
    d = _parse_date(dt)
    et_str = format_ethiopian_date(d, lang=lang)
    return f"{d.strftime('%Y-%m-%d')} ({et_str})"


def get_ethiopian_fiscal_year(dt: Union[date, datetime, str]) -> Tuple[int, str, str]:
    """
    Compute the Ethiopian Fiscal Year (EFY) for a given date.
    Under Ethiopian statutory accounting:
      - The Fiscal Year runs from Hamle 1 (Month 11) to Sene 30 (Month 10) of next year.
      - Hamle 1, 2018 E.C. – Sene 30, 2019 E.C. is EFY 2019.
    
    Returns:
      (fiscal_year_number, fiscal_quarter, fiscal_year_display)
      e.g. (2019, 'Q2', '2019 EFY')
    """
    et_year, et_month, et_day = gregorian_to_ethiopian(dt)
    
    if et_month >= 11:
        # Hamle (11), Nehase (12), Pagume (13) belong to next EFY
        fiscal_year = et_year + 1
        quarter = 'Q1'
    elif et_month == 1:
        # Meskerem (1) completes Q1 of current EFY
        fiscal_year = et_year
        quarter = 'Q1'
    elif et_month in (2, 3, 4):
        # Tikimt, Hidar, Tahsas
        fiscal_year = et_year
        quarter = 'Q2'
    elif et_month in (5, 6, 7):
        # Tir, Yekatit, Megabit
        fiscal_year = et_year
        quarter = 'Q3'
    else:
        # Miyazya (8), Ginbot (9), Sene (10)
        fiscal_year = et_year
        quarter = 'Q4'

    return fiscal_year, quarter, f"{fiscal_year} EFY"


def get_ethiopian_fiscal_year_bounds(fiscal_year: int) -> Tuple[date, date]:
    """
    Return the Gregorian start and end date for a given Ethiopian Fiscal Year.
    Start: Hamle 1, (fiscal_year - 1) E.C.
    End:   Sene 30, fiscal_year E.C.
    """
    start_gc = ethiopian_to_gregorian(fiscal_year - 1, 11, 1)
    end_gc = ethiopian_to_gregorian(fiscal_year, 10, 30)
    return start_gc, end_gc
