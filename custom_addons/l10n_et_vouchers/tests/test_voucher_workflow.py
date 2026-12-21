# Part of Odoo. See LICENSE file for full copyright and licensing details.

from datetime import date

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestVoucherWorkflow(TransactionCase):
    def test_cpv_four_stage_approval_amharic_and_je_posting(self):
        company = self.env.company
        cash_journal = self.env['account.journal'].search([
            ('company_id', '=', company.id),
            ('type', '=', 'cash'),
        ], limit=1)
        expense_acc = self.env['account.account'].create({
            'name': 'Voucher Workflow Test Expense',
            'code': '6290ET',
            'account_type': 'expense',
        })
        partner = self.env['res.partner'].create({'name': 'Test Utility Vendor'})

        cpv = self.env['et.voucher'].create({
            'voucher_type': 'cpv',
            'journal_id': cash_journal.id,
            'partner_id': partner.id,
            'date': date(2026, 12, 20),
            'narration': 'Office electricity bill',
            'line_ids': [(0, 0, {
                'name': 'Electricity',
                'account_id': expense_acc.id,
                'amount': 3500.0,
            })],
        })
        self.assertAlmostEqual(cpv.amount_total, 3500.0)
        self.assertTrue(cpv.amount_in_words_am)
        self.assertTrue(cpv.amount_in_words_en)

        with self.assertRaises(UserError):
            cpv.action_pay()

        cpv.action_check()
        self.assertEqual(cpv.state, 'checked')
        cpv.action_approve()
        self.assertEqual(cpv.state, 'approved')
        cpv.action_pay()
        self.assertEqual(cpv.state, 'paid')
        self.assertTrue(cpv.name.startswith('CPV/'))
        self.assertTrue(cpv.move_id)
        self.assertEqual(cpv.move_id.state, 'posted')
        self.assertAlmostEqual(
            sum(cpv.move_id.line_ids.mapped('debit')),
            sum(cpv.move_id.line_ids.mapped('credit')),
        )

        pdf_action = cpv.action_print_voucher()
        self.assertEqual(pdf_action['report_name'], 'l10n_et_vouchers.report_et_voucher_template')
