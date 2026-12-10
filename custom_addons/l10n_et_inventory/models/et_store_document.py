# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError

_DOC_SEQUENCE_MAP = {
    'grn': 'l10n_et_inventory.seq_grn',
    'siv': 'l10n_et_inventory.seq_siv',
    'srv': 'l10n_et_inventory.seq_srv',
}


class EtStoreDocument(models.Model):
    _name = 'et.store.document'
    _description = 'Ethiopian Store Document (GRN / SIV / SRV)'
    _order = 'date desc, id desc'

    name = fields.Char(string='Document No.', required=True, copy=False, default='Draft')
    doc_type = fields.Selection(
        [
            ('grn', 'Goods Receiving Note (GRN / የዕቃ መቀበያ)'),
            ('siv', 'Store Issue Voucher (SIV / የዕቃ ማውጫ)'),
            ('srv', 'Store Return Voucher (SRV / የዕቃ መመለሻ)'),
        ],
        string='Document Type',
        required=True,
        default='grn',
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    warehouse_id = fields.Many2one(
        'stock.warehouse',
        string='Warehouse / Store',
        domain="[('company_id', '=', company_id)]",
    )
    picking_id = fields.Many2one(
        'stock.picking',
        string='Stock Transfer Reference',
        domain="[('company_id', '=', company_id)]",
    )
    partner_id = fields.Many2one('res.partner', string='Supplier / Recipient')
    department_name = fields.Char(string='Department / Project')
    date = fields.Date(string='Date (GC)', required=True, default=fields.Date.context_today)
    ethiopian_date = fields.Char(string='Ethiopian Date (EC)', help='e.g. Hidar 25, 2019 EC')
    reference = fields.Char(string='PO / Requisition Ref.')
    notes = fields.Text(string='Remarks')

    prepared_by_id = fields.Many2one(
        'res.users',
        string='Prepared By',
        default=lambda self: self.env.user,
        readonly=True,
    )
    approved_by_id = fields.Many2one('res.users', string='Approved By', readonly=True)
    storekeeper_id = fields.Many2one('res.users', string='Storekeeper', readonly=True)

    line_ids = fields.One2many('et.store.document.line', 'document_id', string='Item Lines')
    total_amount = fields.Monetary(
        string='Total Value',
        compute='_compute_total_amount',
        store=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('approved', 'Approved'),
            ('done', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    @api.depends('line_ids.subtotal')
    def _compute_total_amount(self):
        for doc in self:
            doc.total_amount = sum(doc.line_ids.mapped('subtotal'))

    @api.onchange('picking_id')
    def _onchange_picking_id(self):
        if not self.picking_id:
            return
        picking = self.picking_id
        self.partner_id = picking.partner_id
        self.warehouse_id = picking.picking_type_id.warehouse_id
        self.reference = picking.origin or picking.name
        if not self.line_ids:
            self.line_ids = [
                (0, 0, {
                    'product_id': move.product_id.id,
                    'description': move.name or move.product_id.display_name,
                    'uom_id': move.product_uom.id,
                    'quantity': move.product_uom_qty,
                    'unit_cost': move.product_id.standard_price,
                })
                for move in picking.move_ids
            ]

    def action_approve(self):
        for doc in self:
            if doc.state != 'draft':
                raise UserError(_('Only draft store documents can be approved.'))
            if not doc.line_ids:
                raise UserError(_('Please add at least one item line before approving.'))
            doc.write({
                'state': 'approved',
                'approved_by_id': self.env.user.id,
            })

    def action_done(self):
        for doc in self:
            if doc.state != 'approved':
                raise UserError(_('Only approved store documents can be completed.'))
            if doc.name == 'Draft':
                seq_code = _DOC_SEQUENCE_MAP.get(doc.doc_type, 'l10n_et_inventory.seq_grn')
                doc.name = self.env['ir.sequence'].next_by_code(seq_code) or f'{doc.doc_type.upper()}/{doc.id:05d}'
            doc.write({
                'state': 'done',
                'storekeeper_id': self.env.user.id,
            })

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_print_document(self):
        self.ensure_one()
        return self.env.ref('l10n_et_inventory.action_report_et_store_document').report_action(self)


class EtStoreDocumentLine(models.Model):
    _name = 'et.store.document.line'
    _description = 'Ethiopian Store Document Line'

    document_id = fields.Many2one('et.store.document', string='Store Document', required=True, ondelete='cascade')
    company_id = fields.Many2one(related='document_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(related='document_id.currency_id', readonly=True)
    product_id = fields.Many2one('product.product', string='Item / Product', required=True)
    description = fields.Char(string='Description')
    uom_id = fields.Many2one('uom.uom', string='UoM', compute='_compute_uom', store=True, readonly=False)
    bin_location = fields.Char(string='Bin / Shelf Card No.')
    quantity = fields.Float(string='Quantity', required=True, default=1.0)
    unit_cost = fields.Monetary(string='Unit Cost', default=0.0)
    subtotal = fields.Monetary(string='Total', compute='_compute_subtotal', store=True)

    @api.depends('product_id')
    def _compute_uom(self):
        for line in self:
            if line.product_id and not line.uom_id:
                line.uom_id = line.product_id.uom_id

    @api.depends('quantity', 'unit_cost')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = round(line.quantity * line.unit_cost, 2)
