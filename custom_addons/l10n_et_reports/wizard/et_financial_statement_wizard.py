# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
import csv
import io

from odoo import api, fields, models

from odoo.addons.l10n_et_calendar.tools.ethiopian_date import get_ethiopian_fiscal_year_bounds

_PNL_ACCOUNT_TYPES = (
    'income',
    'income_other',
    'expense',
    'expense_depreciation',
    'expense_direct_cost',
)
_BS_ACCOUNT_TYPES = (
    'asset_receivable',
    'asset_cash',
    'asset_current',
    'asset_non_current',
    'asset_prepayments',
    'asset_fixed',
    'liability_payable',
    'liability_credit_card',
    'liability_current',
    'liability_non_current',
    'equity',
    'equity_unaffected',
)


class EtFinancialStatementWizard(models.TransientModel):
    _name = 'l10n_et.financial.statement.wizard'
    _description = 'Ethiopian Financial Statements Wizard (Trial Balance, P&L, Balance Sheet)'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    statement_type = fields.Selection(
        [
            ('trial_balance', 'Trial Balance'),
            ('profit_loss', 'Profit & Loss (Income Statement)'),
            ('balance_sheet', 'Balance Sheet (Financial Position)'),
        ],
        string='Statement',
        required=True,
        default='trial_balance',
    )
    date_from = fields.Date(string='Start Date (GC)', required=True)
    date_to = fields.Date(string='End Date (GC)', required=True)
    efy_year = fields.Integer(
        string='EFY Year (e.g. 2019)',
        help='Enter an Ethiopian Fiscal Year to auto-fill Hamle 1 to Sene 30 GC dates.',
    )
    ethiopian_fiscal_year = fields.Char(
        string='Ethiopian Fiscal Year (EFY)',
        help='e.g. EFY 2018 (Hamle 1, 2017 - Sene 30, 2018 EC)',
    )
    csv_file = fields.Binary(string='CSV Export', readonly=True)
    csv_filename = fields.Char(string='Filename', readonly=True)

    @api.onchange('efy_year')
    def _onchange_efy_year(self):
        if self.efy_year and self.efy_year > 1900:
            start_gc, end_gc = get_ethiopian_fiscal_year_bounds(self.efy_year)
            self.date_from = start_gc
            self.date_to = end_gc
            self.ethiopian_fiscal_year = f'EFY {self.efy_year} (Hamle 1 - Sene 30)'

    def _get_report_lines(self):
        self.ensure_one()
        domain = [
            ('company_id', '=', self.company_id.id),
            ('parent_state', '=', 'posted'),
            ('date', '<=', self.date_to),
        ]
        if self.statement_type in ('trial_balance', 'profit_loss'):
            domain.append(('date', '>=', self.date_from))
        if self.statement_type == 'profit_loss':
            domain.append(('account_id.account_type', 'in', _PNL_ACCOUNT_TYPES))
        elif self.statement_type == 'balance_sheet':
            domain.append(('account_id.account_type', 'in', _BS_ACCOUNT_TYPES))

        grouped = self.env['account.move.line'].read_group(
            domain,
            ['account_id', 'debit:sum', 'credit:sum', 'balance:sum'],
            ['account_id'],
        )
        account_ids = [g['account_id'][0] for g in grouped if g.get('account_id')]
        accounts_by_id = {
            acc.id: acc for acc in self.env['account.account'].browse(account_ids)
        }

        lines = []
        for row in grouped:
            if not row.get('account_id'):
                continue
            acc = accounts_by_id.get(row['account_id'][0])
            debit = round(row.get('debit', 0.0) or 0.0, 2)
            credit = round(row.get('credit', 0.0) or 0.0, 2)
            balance = round(row.get('balance', 0.0) or 0.0, 2)
            lines.append({
                'code': acc.code or '',
                'name': acc.name or '',
                'account_type': acc.account_type or '',
                'debit': debit,
                'credit': credit,
                'balance': balance,
            })
        lines.sort(key=lambda item: item['code'])
        return lines

    def _get_report_totals(self, lines=None):
        self.ensure_one()
        rows = lines if lines is not None else self._get_report_lines()
        return {
            'debit': round(sum(r['debit'] for r in rows), 2),
            'credit': round(sum(r['credit'] for r in rows), 2),
            'balance': round(sum(r['balance'] for r in rows), 2),
        }

    def action_print_pdf(self):
        self.ensure_one()
        return self.env.ref(
            'l10n_et_reports.action_report_et_financial_statement'
        ).report_action(self)

    def action_export_csv(self):
        self.ensure_one()
        lines = self._get_report_lines()
        output = io.StringIO()
        writer = csv.writer(output)
        writer.writerow(['Account Code', 'Account Name', 'Type', 'Debit', 'Credit', 'Balance'])
        for line in lines:
            writer.writerow([
                line['code'],
                line['name'],
                line['account_type'],
                f"{line['debit']:.2f}",
                f"{line['credit']:.2f}",
                f"{line['balance']:.2f}",
            ])

        filename = f'et_{self.statement_type}_{self.date_from}_{self.date_to}.csv'
        self.write({
            'csv_file': base64.b64encode(output.getvalue().encode('utf-8')),
            'csv_filename': filename,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
