# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _


class EtStoreDocument(models.Model):
    _inherit = 'et.store.document'

    purchase_order_id = fields.Many2one('purchase.order', string='Purchase Order', copy=False)


class PurchaseOrder(models.Model):
    _inherit = 'purchase.order'

    et_store_document_ids = fields.One2many(
        'et.store.document',
        'purchase_order_id',
        string='Goods Receiving Notes (GRN)',
    )
    et_grn_count = fields.Integer(
        string='GRNs',
        compute='_compute_et_grn_count',
    )

    @api.depends('et_store_document_ids')
    def _compute_et_grn_count(self):
        for order in self:
            order.et_grn_count = len(order.et_store_document_ids)

    def action_create_grn(self):
        self.ensure_one()
        line_vals = [
            (0, 0, {
                'product_id': line.product_id.id,
                'description': line.name or line.product_id.display_name,
                'uom_id': line.product_uom.id,
                'quantity': line.product_qty,
                'unit_cost': line.price_unit,
            })
            for line in self.order_line
            if line.product_id
        ]
        grn = self.env['et.store.document'].create({
            'doc_type': 'grn',
            'company_id': self.company_id.id,
            'partner_id': self.partner_id.id,
            'purchase_order_id': self.id,
            'reference': self.name,
            'line_ids': line_vals,
        })
        return {
            'name': _('Goods Receiving Note (GRN)'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.store.document',
            'view_mode': 'form',
            'res_id': grn.id,
            'target': 'current',
        }

    def action_view_et_grns(self):
        self.ensure_one()
        return {
            'name': _('Goods Receiving Notes (GRN)'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.store.document',
            'view_mode': 'list,form',
            'domain': [('purchase_order_id', '=', self.id)],
            'context': {'default_purchase_order_id': self.id, 'default_doc_type': 'grn'},
        }
