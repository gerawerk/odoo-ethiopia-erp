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
    et_taxable_amount = fields.Monetary(
        string='Taxable Amount (VAT)',
        compute='_compute_et_tax_breakdown',
        store=True,
    )
    et_exempt_amount = fields.Monetary(
        string='Exempt / Non-Taxable Amount',
        compute='_compute_et_tax_breakdown',
        store=True,
    )
    et_vat_amount = fields.Monetary(
        string='VAT Amount (15%)',
        compute='_compute_et_tax_breakdown',
        store=True,
    )

    @api.depends('lines.price_subtotal', 'lines.price_subtotal_incl', 'lines.tax_ids')
    def _compute_et_tax_breakdown(self):
        for order in self:
            taxable = 0.0
            exempt = 0.0
            vat = 0.0
            for line in order.lines:
                has_vat = any(t.amount > 0 for t in line.tax_ids)
                if has_vat:
                    taxable += line.price_subtotal
                    vat += line.price_subtotal_incl - line.price_subtotal
                else:
                    exempt += line.price_subtotal
            order.et_taxable_amount = round(taxable, 2)
            order.et_exempt_amount = round(exempt, 2)
            order.et_vat_amount = round(vat, 2)

    def action_assign_et_fs_number(self):
        for order in self:
            if order.config_id.et_esrm_enabled and not order.et_fs_number:
                order.et_fs_number = order.config_id._next_et_fs_number()

    def action_pos_order_paid(self):
        res = super().action_pos_order_paid()
        self.action_assign_et_fs_number()
        return res

    @api.constrains('et_buyer_tin')
    def _check_et_buyer_tin(self):
        for order in self:
            if order.et_buyer_tin:
                tin = order.et_buyer_tin.strip()
                if len(tin) != 10 or not tin.isdigit():
                    raise ValidationError(_('Buyer TIN must be strictly 10 numeric digits.'))

    @api.depends('partner_id', 'partner_id.tin_number')
    def _compute_et_buyer_tin(self):
        for order in self:
            if order.partner_id and order.partner_id.tin_number:
                order.et_buyer_tin = order.partner_id.tin_number
            elif not order.et_buyer_tin:
                order.et_buyer_tin = False
