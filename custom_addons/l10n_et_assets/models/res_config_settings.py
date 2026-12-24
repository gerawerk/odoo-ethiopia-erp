# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class ResCompany(models.Model):
    _inherit = 'res.company'

    et_asset_journal_id = fields.Many2one(
        'account.journal',
        string='Fixed Asset Depreciation Journal',
        domain="[('type', '=', 'general'), ('company_id', '=', id)]",
    )


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    et_asset_journal_id = fields.Many2one(
        related='company_id.et_asset_journal_id',
        readonly=False,
    )
