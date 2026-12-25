# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class EtAssetPool(models.Model):
    _name = 'et.asset.pool'
    _description = 'Ethiopian Diminishing-Value Asset Pool (Reg. 410/2017)'
    _order = 'fiscal_year desc, id desc'

    name = fields.Char(string='Pool Reference', required=True)
    fiscal_year = fields.Char(string='Ethiopian Fiscal Year (EFY)', required=True, default='EFY 2019')
    category_id = fields.Many2one(
        'et.asset.category',
        string='Diminishing-Value Category',
        required=True,
        domain="[('depreciation_method', '=', 'diminishing')]",
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    annual_rate = fields.Float(related='category_id.annual_rate', string='Pool Rate (%)', readonly=True)

    opening_balance = fields.Monetary(string='Opening Pool WDV', default=0.0)
    additions_amount = fields.Monetary(string='Additions in Year', default=0.0)
    disposals_proceeds = fields.Monetary(string='Disposal Proceeds', default=0.0)
    asset_ids = fields.One2many('et.asset', 'pool_id', string='Pooled Assets')

    depreciable_pool_base = fields.Monetary(
        string='Depreciable Pool Base',
        compute='_compute_pool_depreciation',
        store=True,
    )
    depreciation_amount = fields.Monetary(
        string='Annual Pool Depreciation',
        compute='_compute_pool_depreciation',
        store=True,
    )
    closing_balance = fields.Monetary(
        string='Closing Pool WDV',
        compute='_compute_pool_depreciation',
        store=True,
    )
    state = fields.Selection(
        [('draft', 'Draft'), ('closed', 'Closed')],
        string='Status',
        default='draft',
        required=True,
    )

    @api.constrains('category_id')
    def _check_diminishing_category(self):
        for pool in self:
            if pool.category_id.depreciation_method != 'diminishing':
                raise ValidationError(_('Asset pools only apply to Diminishing Value categories.'))

    @api.depends('opening_balance', 'additions_amount', 'disposals_proceeds', 'annual_rate')
    def _compute_pool_depreciation(self):
        for pool in self:
            base = max(0.0, round(pool.opening_balance + pool.additions_amount - pool.disposals_proceeds, 2))
            dep = round(base * (pool.annual_rate / 100.0), 2)
            pool.depreciable_pool_base = base
            pool.depreciation_amount = dep
            pool.closing_balance = round(base - dep, 2)

    def action_refresh_from_assets(self):
        for pool in self:
            if pool.state != 'draft':
                raise UserError(_('Cannot refresh a closed pool.'))
            active_additions = sum(pool.asset_ids.filtered(lambda a: a.state in ('draft', 'running')).mapped('acquisition_cost'))
            disposed_proceeds = sum(pool.asset_ids.filtered(lambda a: a.state == 'disposed').mapped('disposal_proceeds'))
            pool.write({
                'additions_amount': round(active_additions, 2),
                'disposals_proceeds': round(disposed_proceeds, 2),
            })

    def action_close_pool(self):
        for pool in self:
            if pool.state != 'draft':
                raise UserError(_('Only draft pools can be closed.'))
            pool.state = 'closed'

    def action_print_pool(self):
        self.ensure_one()
        return self.env.ref('l10n_et_assets.action_report_et_asset_pool').report_action(self)
