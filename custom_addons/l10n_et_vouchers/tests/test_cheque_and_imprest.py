# Part of Odoo. See LICENSE file for full copyright and licensing details.

from datetime import date

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestChequeAndImprest(TransactionCase):
    def test_print_cheque_only_allowed_for_bpv(self):
        company = self.env.company
        journal = self.env['account.journal'].search([
            ('company_id', '=', company.id),
            ('type', 'in', ('bank', 'cash')),
        ], limit=1)
        expense_acc = self.env['account.account'].create({
            'name': 'Voucher Test Expense',
            'code': '6200ET',
            'account_type': 'expense',
        })
        cpv = self.env['et.voucher'].create({
            'voucher_type': 'cpv',
            'journal_id': journal.id,
            'date': date(2026, 12, 1),
            'line_ids': [(0, 0, {'name': 'Office supplies', 'account_id': expense_acc.id, 'amount': 500.0})],
        })
        with self.assertRaises(UserError):
            cpv.action_print_cheque()

        bpv = self.env['et.voucher'].create({
            'voucher_type': 'bpv',
            'journal_id': journal.id,
            'date': date(2026, 12, 1),
            'cheque_number': 'CHQ-001122',
            'line_ids': [(0, 0, {'name': 'Vendor payment', 'account_id': expense_acc.id, 'amount': 2500.0})],
        })
        action = bpv.action_print_cheque()
        self.assertEqual(action['report_name'], 'l10n_et_vouchers.report_et_cheque_template')

    def test_petty_cash_imprest_replenishment_wizard(self):
        company = self.env.company
        cash_journal = self.env['account.journal'].search([
            ('company_id', '=', company.id),
            ('type', '=', 'cash'),
        ], limit=1)
        petty_acc = self.env['account.account'].create({
            'name': 'Petty Cash Imprest Test',
            'code': '1020ET',
            'account_type': 'asset_cash',
        })
        exp_acc = self.env['account.account'].create({
            'name': 'Petty Expense Test',
            'code': '6210ET',
            'account_type': 'expense',
        })
        pcv = self.env['et.voucher'].create({
            'voucher_type': 'pcv',
            'journal_id': cash_journal.id,
            'date': date(2026, 12, 2),
            'state': 'paid',
            'line_ids': [(0, 0, {'name': 'Stationery', 'account_id': exp_acc.id, 'amount': 1200.0})],
        })

        wiz = self.env['et.petty.cash.replenishment.wizard'].create({
            'date_from': date(2026, 12, 1),
            'date_to': date(2026, 12, 31),
            'imprest_limit': 10000.0,
            'petty_cash_account_id': petty_acc.id,
        })
        self.assertIn(pcv, wiz.voucher_ids)
        self.assertAlmostEqual(wiz.total_spent, 1200.0)
        self.assertAlmostEqual(wiz.remaining_balance, 8800.0)
        self.assertAlmostEqual(wiz.replenishment_amount, 1200.0)

        res = wiz.action_create_replenishment_bpv()
        self.assertEqual(res['res_model'], 'et.voucher')
        bpv = self.env['et.voucher'].browse(res['res_id'])
        self.assertEqual(bpv.voucher_type, 'bpv')
        self.assertAlmostEqual(bpv.amount_total, 1200.0)
