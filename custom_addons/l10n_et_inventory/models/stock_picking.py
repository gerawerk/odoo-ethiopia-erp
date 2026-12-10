# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _

_PICKING_DOC_TYPE_MAP = {
    'incoming': 'grn',
    'outgoing': 'siv',
    'internal': 'srv',
}


class StockPicking(models.Model):
    _inherit = 'stock.picking'

    et_store_document_ids = fields.One2many(
        'et.store.document',
        'picking_id',
        string='Ethiopian Store Documents',
    )
    et_store_document_count = fields.Integer(
        string='Store Docs',
        compute='_compute_et_store_document_count',
    )

    @api.depends('et_store_document_ids')
    def _compute_et_store_document_count(self):
        for picking in self:
            picking.et_store_document_count = len(picking.et_store_document_ids)

    def action_create_et_store_document(self):
        self.ensure_one()
        doc_type = _PICKING_DOC_TYPE_MAP.get(self.picking_type_code, 'grn')
        line_vals = [
            (0, 0, {
                'product_id': move.product_id.id,
                'description': move.name or move.product_id.display_name,
                'uom_id': move.product_uom.id,
                'quantity': move.product_uom_qty,
                'unit_cost': move.product_id.standard_price,
            })
            for move in self.move_ids
        ]
        doc = self.env['et.store.document'].create({
            'doc_type': doc_type,
            'company_id': self.company_id.id,
            'warehouse_id': self.picking_type_id.warehouse_id.id,
            'picking_id': self.id,
            'partner_id': self.partner_id.id,
            'reference': self.origin or self.name,
            'line_ids': line_vals,
        })
        return {
            'name': _('Ethiopian Store Document'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.store.document',
            'view_mode': 'form',
            'res_id': doc.id,
            'target': 'current',
        }

    def action_view_et_store_documents(self):
        self.ensure_one()
        return {
            'name': _('Ethiopian Store Documents'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.store.document',
            'view_mode': 'list,form',
            'domain': [('picking_id', '=', self.id)],
            'context': {'default_picking_id': self.id},
        }
