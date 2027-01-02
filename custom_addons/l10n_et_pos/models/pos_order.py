# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class PosOrder(models.Model):
    _inherit = 'pos.order'

    et_fs_number = fields.Char(string='FS No.', copy=False, readonly=True)
    et_mrc_code = fields.Char(
        string='MRC Code',
        related='config_id.et_mrc_code',
        store=True,
        readonly=True,
    )
    et_buyer_tin = fields.Char(
        string='Buyer TIN',
        size=10,
        compute='_compute_et_buyer_tin',
        store=True,
        readonly=False,
    )

    @api.depends('partner_id', 'partner_id.tin_number')
    def _compute_et_buyer_tin(self):
        for order in self:
            if order.partner_id and order.partner_id.tin_number:
                order.et_buyer_tin = order.partner_id.tin_number
            elif not order.et_buyer_tin:
                order.et_buyer_tin = False
