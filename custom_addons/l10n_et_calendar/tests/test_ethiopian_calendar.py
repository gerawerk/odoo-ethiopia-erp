# -*- coding: utf-8 -*-
from datetime import date
from odoo.tests.common import TransactionCase
from odoo.addons.l10n_et_calendar.tools import ethiopian_date


class TestEthiopianCalendarEngine(TransactionCase):

    def test_01_gregorian_to_ethiopian_known_dates(self):
        """Verify Gregorian to Ethiopian conversions against known historical dates."""
        test_cases = [
            (date(2026, 9, 11), (2019, 1, 1)),   # Meskerem 1, 2019 E.C.
            (date(2026, 11, 29), (2019, 3, 20)), # Hidar 20, 2019 E.C.
            (date(2023, 9, 11), (2015, 13, 6)),  # Pagume 6, 2015 E.C. (Leap Year)
            (date(2023, 9, 12), (2016, 1, 1)),   # Meskerem 1, 2016 E.C.
            (date(2024, 9, 10), (2016, 13, 5)),  # Pagume 5, 2016 E.C. (Non-leap)
            (date(2024, 9, 11), (2017, 1, 1)),   # Meskerem 1, 2017 E.C.
            (date(2020, 1, 1), (2012, 4, 22)),   # Tahsas 22, 2012 E.C.
        ]
        for gc_date, expected_et in test_cases:
            result_et = ethiopian_date.gregorian_to_ethiopian(gc_date)
            self.assertEqual(
                result_et, expected_et,
                f"Failed conversion for {gc_date}: Expected {expected_et}, got {result_et}"
            )

    def test_02_ethiopian_to_gregorian_roundtrip(self):
        """Verify Ethiopian to Gregorian roundtrip conversion."""
        test_cases = [
            (2019, 1, 1, date(2026, 9, 11)),
            (2019, 3, 20, date(2026, 11, 29)),
            (2015, 13, 6, date(2023, 9, 11)),
            (2016, 1, 1, date(2023, 9, 12)),
            (2016, 13, 5, date(2024, 9, 10)),
        ]
        for ey, em, ed, expected_gc in test_cases:
            result_gc = ethiopian_date.ethiopian_to_gregorian(ey, em, ed)
            self.assertEqual(
                result_gc, expected_gc,
                f"Failed reverse conversion for {ey}-{em}-{ed}: Expected {expected_gc}, got {result_gc}"
            )

    def test_03_leap_year_logic(self):
        """Verify Ethiopian 4-year leap year cycle."""
        self.assertTrue(ethiopian_date.is_ethiopian_leap_year(2015))
        self.assertFalse(ethiopian_date.is_ethiopian_leap_year(2016))
        self.assertFalse(ethiopian_date.is_ethiopian_leap_year(2017))
        self.assertFalse(ethiopian_date.is_ethiopian_leap_year(2018))
        self.assertTrue(ethiopian_date.is_ethiopian_leap_year(2019))

    def test_04_date_formatting(self):
        """Verify official Amharic and English date string formats."""
        d = date(2026, 11, 29)
        self.assertEqual(
            ethiopian_date.format_ethiopian_date(d, lang='am'),
            'ኅዳር 20, 2019 ዓ.ም.'
        )
        self.assertEqual(
            ethiopian_date.format_ethiopian_date(d, lang='en'),
            'Hidar 20, 2019 E.C.'
        )
        self.assertEqual(
            ethiopian_date.format_dual_date(d, lang='am'),
            '2026-11-29 (ኅዳር 20, 2019 ዓ.ም.)'
        )

    def test_05_ethiopian_fiscal_year(self):
        """Verify Ethiopian statutory fiscal year (Hamle 1 - Sene 30) calculations."""
        # Hamle 1, 2018 (2026-07-08) -> EFY 2019, Q1
        fy, q, code = ethiopian_date.get_ethiopian_fiscal_year(date(2026, 7, 8))
        self.assertEqual(fy, 2019)
        self.assertEqual(q, 'Q1')
        self.assertEqual(code, '2019 EFY')

        # Hidar 20, 2019 (2026-11-29) -> EFY 2019, Q2
        fy, q, code = ethiopian_date.get_ethiopian_fiscal_year(date(2026, 11, 29))
        self.assertEqual(fy, 2019)
        self.assertEqual(q, 'Q2')
        self.assertEqual(code, '2019 EFY')

        # Sene 30, 2019 (2027-07-07) -> EFY 2019, Q4
        fy, q, code = ethiopian_date.get_ethiopian_fiscal_year(date(2027, 7, 7))
        self.assertEqual(fy, 2019)
        self.assertEqual(q, 'Q4')
        self.assertEqual(code, '2019 EFY')

    def test_06_invalid_dates_validation(self):
        """Verify that out-of-range Ethiopian dates raise ValueError."""
        with self.assertRaises(ValueError):
            ethiopian_date.ethiopian_to_gregorian(2019, 14, 1)  # Month 14 invalid
        with self.assertRaises(ValueError):
            ethiopian_date.ethiopian_to_gregorian(2016, 13, 6)  # Non-leap year Pagume only has 5 days
