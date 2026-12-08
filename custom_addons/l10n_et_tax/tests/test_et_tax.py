# Part of Odoo. See LICENSE file for full copyright and licensing details.

from datetime import date

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase

from ..tools.amount_to_text_am import amount_to_amharic


class TestEthiopianTax(TransactionCase):
    def test_tin_validation_strict_10_digits(self):
        partner = self.env['res.partner'].create({
            'name': 'Valid Ethiopian Vendor',
            'tin_number': '0012345678',
        })
        self.assertEqual(partner.tin_number, '0012345678')

        for invalid_tin in ('123456789', '12345678901', '12345ABCDE'):
            with self.assertRaises(ValidationError):
                self.env['res.partner'].create({
                    'name': 'Invalid TIN Vendor',
                    'tin_number': invalid_tin,
                })

    def test_wht_thresholds_and_amharic_words(self):
        vendor = self.env['res.partner'].create({
            'name': 'WHT Service Vendor',
            'tin_number': '1122334455',
        })
        journal = self.env['account.journal'].search([
            ('company_id', '=', self.env.company.id),
            ('type', '=', 'purchase'),
        ], limit=1)
        expense_acc = self.env['account.account'].create({
            'name': 'Tax Test Expense',
            'code': '6300ET',
            'account_type': 'expense',
        })

        service_bill = self.env['account.move'].create({
            'move_type': 'in_invoice',
            'partner_id': vendor.id,
            'journal_id': journal.id,
            'invoice_date': date(2026, 12, 1),
            'wht_type': 'services',
            'invoice_line_ids': [(0, 0, {
                'name': 'IT Consulting',
                'account_id': expense_acc.id,
                'quantity': 1.0,
                'price_unit': 4000.0,
            })],
        })
        self.assertTrue(service_bill.wht_threshold_exceeded)
        self.assertAlmostEqual(service_bill.wht_threshold, 3000.0)

        goods_bill = self.env['account.move'].create({
            'move_type': 'in_invoice',
            'partner_id': vendor.id,
            'journal_id': journal.id,
            'invoice_date': date(2026, 12, 1),
            'wht_type': 'goods',
            'invoice_line_ids': [(0, 0, {
                'name': 'Office Desk',
                'account_id': expense_acc.id,
                'quantity': 1.0,
                'price_unit': 5000.0,
            })],
        })
        self.assertFalse(goods_bill.wht_threshold_exceeded)
        self.assertAlmostEqual(goods_bill.wht_threshold, 10000.0)

        self.assertTrue(amount_to_amharic(1250.50))
