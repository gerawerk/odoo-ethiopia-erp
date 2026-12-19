# Part of Odoo. See LICENSE file for full copyright and licensing details.

from datetime import date

from odoo.tests.common import TransactionCase


class TestEtFinancialStatements(TransactionCase):
    def test_trial_balance_and_pnl_lines(self):
        company = self.env.company
        journal = self.env['account.journal'].search([
            ('company_id', '=', company.id),
            ('type', '=', 'general'),
        ], limit=1)
        cash_acc = self.env['account.account'].create({
            'name': 'ET Test Cash',
            'code': '1010ET',
            'account_type': 'asset_cash',
        })
        rev_acc = self.env['account.account'].create({
            'name': 'ET Test Revenue',
            'code': '4010ET',
            'account_type': 'income',
        })
        move = self.env['account.move'].create({
            'move_type': 'entry',
            'journal_id': journal.id,
            'date': date(2026, 11, 15),
            'line_ids': [
                (0, 0, {'name': 'Cash In', 'account_id': cash_acc.id, 'debit': 5000.0, 'credit': 0.0}),
                (0, 0, {'name': 'Sales Rev', 'account_id': rev_acc.id, 'debit': 0.0, 'credit': 5000.0}),
            ],
        })
        move.action_post()

        tb_wizard = self.env['l10n_et.financial.statement.wizard'].create({
            'statement_type': 'trial_balance',
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
            'ethiopian_fiscal_year': 'EFY 2019',
        })
        tb_codes = {line['code'] for line in tb_wizard._get_report_lines()}
        self.assertIn('1010ET', tb_codes)
        self.assertIn('4010ET', tb_codes)

        pnl_wizard = self.env['l10n_et.financial.statement.wizard'].create({
            'statement_type': 'profit_loss',
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
        })
        pnl_codes = {line['code'] for line in pnl_wizard._get_report_lines()}
        self.assertIn('4010ET', pnl_codes)
        self.assertNotIn('1010ET', pnl_codes)

        pdf_action = tb_wizard.action_print_pdf()
        self.assertEqual(
            pdf_action['report_name'],
            'l10n_et_reports.report_et_financial_statement',
        )

    def test_efy_year_onchange_populates_bounds(self):
        wiz = self.env['l10n_et.financial.statement.wizard'].new({
            'statement_type': 'balance_sheet',
            'efy_year': 2019,
        })
        wiz._onchange_efy_year()
        self.assertTrue(wiz.date_from)
        self.assertTrue(wiz.date_to)
        self.assertLess(wiz.date_from, wiz.date_to)
        self.assertIn('EFY 2019', wiz.ethiopian_fiscal_year)

    def test_report_totals_summary(self):
        wiz = self.env['l10n_et.financial.statement.wizard'].new({
            'statement_type': 'trial_balance',
        })
        sample_lines = [
            {'code': '1010', 'name': 'Cash', 'debit': 5000.0, 'credit': 0.0, 'balance': 5000.0},
            {'code': '4010', 'name': 'Revenue', 'debit': 0.0, 'credit': 5000.0, 'balance': -5000.0},
        ]
        totals = wiz._get_report_totals(sample_lines)
        self.assertAlmostEqual(totals['debit'], 5000.0)
        self.assertAlmostEqual(totals['credit'], 5000.0)
        self.assertAlmostEqual(totals['balance'], 0.0)
