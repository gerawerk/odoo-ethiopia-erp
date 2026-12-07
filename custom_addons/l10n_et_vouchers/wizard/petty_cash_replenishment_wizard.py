# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class PettyCashReplenishmentWizard(models.TransientModel):
    _name = 'et.petty.cash.replenishment.wizard'
    _description = 'Petty Cash Imprest Replenishment Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    date_from = fields.Date(string='Start Date', required=True)
    date_to = fields.Date(string='End Date', required=True)
    imprest_limit = fields.Monetary(string='Imprest Fund Limit', default=10000.0)
    journal_id = fields.Many2one(
        'account.journal',
        string='Replenishment Bank/Cash Journal',
        domain="[('type', 'in', ('bank', 'cash')), ('company_id', '=', company_id)]",
    )
    petty_cash_account_id = fields.Many2one(
        'account.account',
        string='Petty Cash Account',
        help='Account to debit when replenishing the petty cash imprest fund.',
    )
    voucher_ids = fields.Many2many(
        'et.voucher',
        string='Posted Petty Cash Vouchers (PCV)',
        compute='_compute_vouchers_and_totals',
    )
    total_spent = fields.Monetary(
        string='Total PCV Spent',
        compute='_compute_vouchers_and_totals',
    )
    remaining_balance = fields.Monetary(
        string='Remaining Imprest Balance',
        compute='_compute_vouchers_and_totals',
    )
    replenishment_amount = fields.Monetary(
        string='Replenishment Amount',
        compute='_compute_vouchers_and_totals',
    )

    @api.depends('company_id', 'date_from', 'date_to', 'imprest_limit')
    def _compute_vouchers_and_totals(self):
        for wiz in self:
            if not wiz.date_from or not wiz.date_to:
                wiz.voucher_ids = self.env['et.voucher']
                wiz.total_spent = 0.0
                wiz.remaining_balance = wiz.imprest_limit
                wiz.replenishment_amount = 0.0
                continue
            pcvs = self.env['et.voucher'].search([
                ('company_id', '=', wiz.company_id.id),
                ('voucher_type', '=', 'pcv'),
                ('state', '=', 'paid'),
                ('date', '>=', wiz.date_from),
                ('date', '<=', wiz.date_to),
            ], order='date asc, id asc')
            spent = round(sum(pcvs.mapped('amount_total')), 2)
            wiz.voucher_ids = pcvs
            wiz.total_spent = spent
            wiz.remaining_balance = wiz.imprest_limit - spent
            wiz.replenishment_amount = spent

    def action_create_replenishment_bpv(self):
        self.ensure_one()
        if self.replenishment_amount <= 0.0:
            raise UserError(_('No posted Petty Cash Vouchers (PCV) found in the selected period.'))
        if not self.petty_cash_account_id:
            raise UserError(_('Please select the Petty Cash Account to replenish.'))

        vals = {
            'voucher_type': 'bpv',
            'company_id': self.company_id.id,
            'date': fields.Date.today(),
            'narration': (
                f'Petty Cash Imprest Replenishment '
                f'({self.date_from} to {self.date_to}, {len(self.voucher_ids)} PCVs)'
            ),
            'line_ids': [
                (0, 0, {
                    'name': f'Imprest Replenishment ({len(self.voucher_ids)} PCVs)',
                    'account_id': self.petty_cash_account_id.id,
                    'amount': self.replenishment_amount,
                }),
            ],
        }
        if self.journal_id:
            vals['journal_id'] = self.journal_id.id

        voucher = self.env['et.voucher'].create(vals)
        return {
            'name': _('Replenishment Voucher'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.voucher',
            'view_mode': 'form',
            'res_id': voucher.id,
            'target': 'current',
        }
