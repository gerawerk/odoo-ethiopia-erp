# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EtAssetCategory(models.Model):
    _name = 'et.asset.category'
    _description = 'Ethiopian Tax Depreciation Asset Category (Reg. 410/2017)'
    _order = 'code asc, id asc'

    name = fields.Char(string='Category Name', required=True)
    code = fields.Char(string='Code', required=True)
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        default=lambda self: self.env.company,
    )
    depreciation_method = fields.Selection(
        [
            ('straight_line', 'Straight-Line'),
            ('diminishing', 'Diminishing Value (Reducing Balance)'),
        ],
        string='Depreciation Method',
        required=True,
        default='diminishing',
    )
    annual_rate = fields.Float(
        string='Annual Rate (%)',
        required=True,
        default=20.0,
        help='Statutory annual depreciation rate per Regulation No. 410/2017.',
    )
    is_building = fields.Boolean(
        string='Building / Structural Improvement',
        help='Buildings must use Straight-Line (5%) under Regulation No. 410/2017.',
    )
    asset_account_id = fields.Many2one('account.account', string='Fixed Asset Account')
    depreciation_account_id = fields.Many2one('account.account', string='Accumulated Depreciation Account')
    expense_account_id = fields.Many2one('account.account', string='Depreciation Expense Account')

    @api.constrains('annual_rate', 'is_building', 'depreciation_method')
    def _check_statutory_rules(self):
        for cat in self:
            if cat.annual_rate <= 0 or cat.annual_rate > 100:
                raise ValidationError(_('Annual depreciation rate must be between 0% and 100%.'))
            if cat.is_building and cat.depreciation_method != 'straight_line':
                raise ValidationError(_('Buildings & structural improvements must use the Straight-Line method.'))
