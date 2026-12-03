# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    et_payroll_journal_id = fields.Many2one(
        'account.journal',
        string='Ethiopian Payroll Journal',
        domain="[('type', '=', 'general'), ('company_id', '=', id)]",
    )
    et_payroll_expense_account_id = fields.Many2one(
        'account.account',
        string='Salary & Pension Expense Account',
    )
    et_payroll_paye_account_id = fields.Many2one(
        'account.account',
        string='PAYE Income Tax Payable Account',
    )
    et_payroll_pension_account_id = fields.Many2one(
        'account.account',
        string='Pension Payable Account (7% + 11%)',
    )
    et_payroll_net_payable_account_id = fields.Many2one(
        'account.account',
        string='Net Salaries Payable Account',
    )


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    et_payroll_journal_id = fields.Many2one(
        related='company_id.et_payroll_journal_id',
        readonly=False,
    )
    et_payroll_expense_account_id = fields.Many2one(
        related='company_id.et_payroll_expense_account_id',
        readonly=False,
    )
    et_payroll_paye_account_id = fields.Many2one(
        related='company_id.et_payroll_paye_account_id',
        readonly=False,
    )
    et_payroll_pension_account_id = fields.Many2one(
        related='company_id.et_payroll_pension_account_id',
        readonly=False,
    )
    et_payroll_net_payable_account_id = fields.Many2one(
        related='company_id.et_payroll_net_payable_account_id',
        readonly=False,
    )
