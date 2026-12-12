# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class EtPurchaseRequisition(models.Model):
    _name = 'et.purchase.requisition'
    _description = 'Ethiopian Purchase Requisition (PRQ)'
    _order = 'request_date desc, id desc'

    name = fields.Char(string='Requisition No.', required=True, copy=False, default='Draft')
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    requester_id = fields.Many2one(
        'res.users',
        string='Requested By',
        required=True,
        default=lambda self: self.env.user,
    )
    approved_by_id = fields.Many2one('res.users', string='Approved By', readonly=True)
    tender_id = fields.Many2one('et.tender', string='Tender / RFQ', readonly=True, copy=False)
    department_name = fields.Char(string='Department / Unit', required=True)
    request_date = fields.Date(string='Request Date (GC)', required=True, default=fields.Date.context_today)
    required_date = fields.Date(string='Required By Date')
    ethiopian_date = fields.Char(string='Ethiopian Date (EC)', help='e.g. Tahsas 2, 2019 EC')
    procurement_method = fields.Selection(
        [
            ('open_tender', 'Open Tender (ግልጽ ጨረታ)'),
            ('restricted_tender', 'Restricted Tender (ውስን ጨረታ)'),
            ('proforma', 'Proforma / RFQ (ፕሮፎርማ)'),
            ('direct', 'Direct Procurement (ቀጥታ ግዥ)'),
        ],
        string='Procurement Method',
        required=True,
        default='proforma',
    )
    justification = fields.Text(string='Purpose / Justification')
    line_ids = fields.One2many('et.purchase.requisition.line', 'requisition_id', string='Requested Items')
    estimated_total = fields.Monetary(
        string='Estimated Budget',
        compute='_compute_estimated_total',
        store=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('submitted', 'Submitted'),
            ('approved', 'Approved'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    @api.depends('line_ids.estimated_subtotal')
    def _compute_estimated_total(self):
        for req in self:
            req.estimated_total = sum(req.line_ids.mapped('estimated_subtotal'))

    def action_submit(self):
        for req in self:
            if req.state != 'draft':
                raise UserError(_('Only draft requisitions can be submitted.'))
            if not req.line_ids:
                raise UserError(_('Please add at least one requested item before submitting.'))
            if req.name == 'Draft':
                req.name = (
                    self.env['ir.sequence'].next_by_code('l10n_et_purchase_tender.seq_prq')
                    or f'PRQ/{req.id:05d}'
                )
            req.state = 'submitted'

    def action_approve(self):
        for req in self:
            if req.state != 'submitted':
                raise UserError(_('Only submitted requisitions can be approved.'))
            req.write({
                'state': 'approved',
                'approved_by_id': self.env.user.id,
            })

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_create_tender(self):
        self.ensure_one()
        if self.state != 'approved':
            raise UserError(_('Requisition must be approved before creating a tender.'))
        if self.tender_id:
            tender = self.tender_id
        else:
            tender = self.env['et.tender'].create({
                'title': f'{self.name} - {self.department_name}',
                'requisition_id': self.id,
                'company_id': self.company_id.id,
                'procurement_method': self.procurement_method,
                'line_ids': [
                    (0, 0, {
                        'product_id': line.product_id.id,
                        'description': line.description,
                        'uom_id': line.uom_id.id,
                        'quantity': line.quantity,
                        'target_unit_price': line.estimated_unit_price,
                    })
                    for line in self.line_ids
                ],
            })
            self.tender_id = tender
        return {
            'name': _('Procurement Tender'),
            'type': 'ir.actions.act_window',
            'res_model': 'et.tender',
            'view_mode': 'form',
            'res_id': tender.id,
            'target': 'current',
        }


class EtPurchaseRequisitionLine(models.Model):
    _name = 'et.purchase.requisition.line'
    _description = 'Ethiopian Purchase Requisition Line'

    requisition_id = fields.Many2one(
        'et.purchase.requisition',
        string='Requisition',
        required=True,
        ondelete='cascade',
    )
    company_id = fields.Many2one(related='requisition_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(related='requisition_id.currency_id', readonly=True)
    product_id = fields.Many2one('product.product', string='Item / Product', required=True)
    description = fields.Char(string='Specification / Description')
    uom_id = fields.Many2one('uom.uom', string='UoM', compute='_compute_uom', store=True, readonly=False)
    quantity = fields.Float(string='Quantity', required=True, default=1.0)
    estimated_unit_price = fields.Monetary(string='Est. Unit Price', default=0.0)
    estimated_subtotal = fields.Monetary(
        string='Est. Subtotal',
        compute='_compute_estimated_subtotal',
        store=True,
    )

    @api.depends('product_id')
    def _compute_uom(self):
        for line in self:
            if line.product_id and not line.uom_id:
                line.uom_id = line.product_id.uom_id

    @api.depends('quantity', 'estimated_unit_price')
    def _compute_estimated_subtotal(self):
        for line in self:
            line.estimated_subtotal = round(line.quantity * line.estimated_unit_price, 2)
