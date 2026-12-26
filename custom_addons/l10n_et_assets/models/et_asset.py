# Part of Odoo. See LICENSE file for full copyright and licensing details.

from dateutil.relativedelta import relativedelta

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class EtAsset(models.Model):
    _name = 'et.asset'
    _description = 'Ethiopian Fixed Asset Register'
    _order = 'acquisition_date desc, id desc'

    name = fields.Char(string='Asset Name', required=True)
    code = fields.Char(string='Asset Tag', required=True, copy=False, default='Draft')
    category_id = fields.Many2one('et.asset.category', string='Asset Category', required=True)
    pool_id = fields.Many2one('et.asset.pool', string='Asset Pool')
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    acquisition_date = fields.Date(string='Acquisition Date (GC)', required=True, default=fields.Date.context_today)
    ethiopian_acquisition_date = fields.Char(string='Acquisition Date (EC)')
    acquisition_cost = fields.Monetary(string='Original Cost', required=True, default=0.0)
    salvage_value = fields.Monetary(string='Salvage Value', default=0.0)
    business_use_pct = fields.Float(
        string='Business Use (%)',
        default=100.0,
        help='For buildings/mixed-use assets, depreciation is restricted to business-use %.',
    )
    depreciable_base = fields.Monetary(
        string='Depreciable Base',
        compute='_compute_values',
        store=True,
    )
    accumulated_depreciation = fields.Monetary(
        string='Accumulated Depreciation',
        compute='_compute_values',
        store=True,
    )
    book_value = fields.Monetary(
        string='Net Book Value',
        compute='_compute_values',
        store=True,
    )
    schedule_years = fields.Integer(string='Schedule Years', default=5)
    depreciation_line_ids = fields.One2many(
        'et.asset.depreciation.line',
        'asset_id',
        string='Depreciation Schedule',
    )
    disposal_date = fields.Date(string='Disposal Date')
    disposal_proceeds = fields.Monetary(string='Disposal Proceeds', default=0.0)
    disposal_gain_loss = fields.Monetary(
        string='Disposal Gain / (Loss)',
        compute='_compute_disposal_gain_loss',
        store=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('running', 'Active / Depreciating'),
            ('disposed', 'Disposed'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    @api.constrains('business_use_pct', 'acquisition_cost', 'salvage_value')
    def _check_amounts(self):
        for asset in self:
            if asset.business_use_pct <= 0 or asset.business_use_pct > 100:
                raise ValidationError(_('Business Use (%) must be between 0 and 100.'))
            if asset.acquisition_cost < 0 or asset.salvage_value < 0:
                raise ValidationError(_('Asset cost and salvage value cannot be negative.'))
            if asset.salvage_value > asset.acquisition_cost:
                raise ValidationError(_('Salvage value cannot exceed original acquisition cost.'))

    @api.depends(
        'acquisition_cost',
        'salvage_value',
        'business_use_pct',
        'depreciation_line_ids.amount',
        'depreciation_line_ids.state',
    )
    def _compute_values(self):
        for asset in self:
            eligible_cost = asset.acquisition_cost * (asset.business_use_pct / 100.0)
            base = max(0.0, round(eligible_cost - asset.salvage_value, 2))
            posted_dep = round(
                sum(l.amount for l in asset.depreciation_line_ids if l.state == 'posted'),
                2,
            )
            asset.depreciable_base = base
            asset.accumulated_depreciation = posted_dep
            asset.book_value = max(0.0, round(eligible_cost - posted_dep, 2))

    @api.depends('disposal_proceeds', 'book_value', 'state')
    def _compute_disposal_gain_loss(self):
        for asset in self:
            if asset.state == 'disposed' or asset.disposal_proceeds:
                asset.disposal_gain_loss = round(asset.disposal_proceeds - asset.book_value, 2)
            else:
                asset.disposal_gain_loss = 0.0

    def action_compute_depreciation(self):
        for asset in self:
            if asset.state == 'disposed':
                raise UserError(_('Cannot recompute depreciation for a disposed asset.'))
            asset.depreciation_line_ids.filtered(lambda l: l.state == 'draft').unlink()

            rate = asset.category_id.annual_rate / 100.0
            method = asset.category_id.depreciation_method
            eligible_cost = asset.acquisition_cost * (asset.business_use_pct / 100.0)
            remaining = max(0.0, round(eligible_cost - asset.salvage_value, 2))
            cum = 0.0
            lines = []
            years = max(1, asset.schedule_years)

            for seq in range(1, years + 1):
                if remaining <= 0.0:
                    break
                dep = round(asset.depreciable_base * rate, 2) if method == 'straight_line' else round(remaining * rate, 2)
                dep = min(dep, remaining)
                cum = round(cum + dep, 2)
                remaining = round(remaining - dep, 2)
                lines.append((0, 0, {
                    'sequence': seq,
                    'depreciation_date': asset.acquisition_date + relativedelta(years=seq),
                    'amount': dep,
                    'accumulated_amount': cum,
                    'remaining_value': remaining,
                }))
            asset.depreciation_line_ids = lines

    def action_validate(self):
        for asset in self:
            if asset.state != 'draft':
                raise UserError(_('Only draft assets can be activated.'))
            if asset.code == 'Draft':
                asset.code = (
                    self.env['ir.sequence'].next_by_code('l10n_et_assets.seq_asset')
                    or f'AST/{asset.id:05d}'
                )
            if not asset.depreciation_line_ids:
                asset.action_compute_depreciation()
            asset.state = 'running'

    def action_dispose(self):
        for asset in self:
            if asset.state != 'running':
                raise UserError(_('Only active assets can be disposed.'))
            if not asset.disposal_date:
                asset.disposal_date = fields.Date.context_today(asset)
            asset.depreciation_line_ids.filtered(lambda l: l.state == 'draft').unlink()
            asset.state = 'disposed'

    def action_post_next_depreciation(self):
        for asset in self:
            if asset.state != 'running':
                raise UserError(_('Only active assets can post depreciation.'))
            next_line = asset.depreciation_line_ids.filtered(lambda l: l.state == 'draft')[:1]
            if not next_line:
                raise UserError(_('No scheduled depreciation lines left to post.'))
            next_line.action_post_depreciation()

    def action_print_asset(self):
        self.ensure_one()
        return self.env.ref('l10n_et_assets.action_report_et_asset').report_action(self)


class EtAssetDepreciationLine(models.Model):
    _name = 'et.asset.depreciation.line'
    _description = 'Ethiopian Fixed Asset Depreciation Schedule Line'
    _order = 'sequence asc, id asc'

    asset_id = fields.Many2one('et.asset', string='Asset', required=True, ondelete='cascade')
    company_id = fields.Many2one(related='asset_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(related='asset_id.currency_id', readonly=True)
    sequence = fields.Integer(string='Year #', required=True, default=1)
    depreciation_date = fields.Date(string='Depreciation Date', required=True)
    amount = fields.Monetary(string='Depreciation Amount', required=True)
    accumulated_amount = fields.Monetary(string='Cumulative Depreciation', readonly=True)
    remaining_value = fields.Monetary(string='Remaining Value', readonly=True)
    move_id = fields.Many2one('account.move', string='Journal Entry', readonly=True, copy=False)
    state = fields.Selection(
        [('draft', 'Scheduled'), ('posted', 'Posted')],
        string='Status',
        default='draft',
        required=True,
    )

    def action_post_depreciation(self):
        for line in self:
            if line.state != 'draft':
                raise UserError(_('Only scheduled depreciation lines can be posted.'))
            asset = line.asset_id
            cat = asset.category_id
            journal = asset.company_id.et_asset_journal_id or self.env['account.journal'].search([
                ('company_id', '=', asset.company_id.id),
                ('type', '=', 'general'),
            ], limit=1)
            if not journal:
                raise UserError(_('Please configure a Miscellaneous Journal for asset depreciation.'))
            if not cat.expense_account_id or not cat.depreciation_account_id:
                raise UserError(_('Please configure Depreciation Expense & Accumulated Depreciation accounts on "%s".', cat.name))

            move = self.env['account.move'].create({
                'move_type': 'entry',
                'journal_id': journal.id,
                'date': line.depreciation_date,
                'ref': f'{asset.code} - Year {line.sequence}',
                'line_ids': [
                    (0, 0, {
                        'name': f'{asset.name} Depreciation (Year {line.sequence})',
                        'account_id': cat.expense_account_id.id,
                        'debit': line.amount,
                        'credit': 0.0,
                    }),
                    (0, 0, {
                        'name': f'{asset.name} Accumulated Depreciation (Year {line.sequence})',
                        'account_id': cat.depreciation_account_id.id,
                        'debit': 0.0,
                        'credit': line.amount,
                    }),
                ],
            })
            move.action_post()
            line.write({'move_id': move.id, 'state': 'posted'})
