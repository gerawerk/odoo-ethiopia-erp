# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class EtTender(models.Model):
    _name = 'et.tender'
    _description = 'Ethiopian Procurement Tender & Bid Evaluation'
    _order = 'publish_date desc, id desc'

    name = fields.Char(string='Tender Ref.', required=True, copy=False, default='Draft')
    title = fields.Char(string='Tender Title', required=True)
    requisition_id = fields.Many2one('et.purchase.requisition', string='Source Requisition (PRQ)')
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    procurement_method = fields.Selection(
        [
            ('open_tender', 'Open Tender (ግልጽ ጨረታ)'),
            ('restricted_tender', 'Restricted Tender (ውስን ጨረታ)'),
            ('proforma', 'Proforma / RFQ (ፕሮፎርማ)'),
            ('direct', 'Direct Procurement (ቀጥታ ግዥ)'),
        ],
        string='Procurement Method',
        required=True,
        default='open_tender',
    )
    publish_date = fields.Date(string='Publish Date (GC)', default=fields.Date.context_today)
    closing_date = fields.Date(string='Bid Closing Date (GC)')
    ethiopian_closing_date = fields.Char(string='Bid Closing Date (EC)')
    line_ids = fields.One2many('et.tender.line', 'tender_id', string='Tender Items')
    bid_ids = fields.One2many('et.tender.bid', 'tender_id', string='Supplier Bids')
    purchase_order_id = fields.Many2one('purchase.order', string='Awarded Purchase Order', readonly=True, copy=False)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('open', 'Open for Bidding'),
            ('evaluation', 'Under Evaluation'),
            ('awarded', 'Awarded'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    def action_publish(self):
        for tender in self:
            if tender.state != 'draft':
                raise UserError(_('Only draft tenders can be published.'))
            if not tender.line_ids:
                raise UserError(_('Please add at least one item line before publishing.'))
            if tender.name == 'Draft':
                tender.name = (
                    self.env['ir.sequence'].next_by_code('l10n_et_purchase_tender.seq_tnd')
                    or f'TND/{tender.id:05d}'
                )
            tender.state = 'open'

    def action_start_evaluation(self):
        for tender in self:
            if tender.state != 'open':
                raise UserError(_('Only open tenders can enter evaluation.'))
            if not tender.bid_ids:
                raise UserError(_('Please record at least one supplier bid before evaluation.'))
            tender.state = 'evaluation'

    def action_award(self):
        for tender in self:
            if tender.state != 'evaluation':
                raise UserError(_('Tender must be under evaluation before awarding.'))
            qualified = tender.bid_ids.filtered(lambda b: b.state in ('submitted', 'qualified'))
            if not qualified:
                raise UserError(_('No qualified supplier bids available to award.'))
            winner = qualified.filtered('is_winner')[:1] or qualified.sorted(
                key=lambda b: b.total_score,
                reverse=True,
            )[:1]
            if not winner.partner_id.tin_number:
                raise UserError(_('Winning supplier "%s" must have a valid 10-digit Ethiopian TIN.', winner.partner_id.name))

            po_lines = []
            if winner.line_ids:
                for bl in winner.line_ids:
                    po_lines.append((0, 0, {
                        'product_id': bl.product_id.id,
                        'name': bl.product_id.display_name,
                        'product_qty': bl.quantity,
                        'product_uom': bl.uom_id.id or bl.product_id.uom_po_id.id,
                        'price_unit': bl.unit_price,
                    }))
            else:
                for tl in tender.line_ids:
                    po_lines.append((0, 0, {
                        'product_id': tl.product_id.id,
                        'name': tl.description or tl.product_id.display_name,
                        'product_qty': tl.quantity,
                        'product_uom': tl.uom_id.id or tl.product_id.uom_po_id.id,
                        'price_unit': tl.target_unit_price,
                    }))

            po = self.env['purchase.order'].create({
                'partner_id': winner.partner_id.id,
                'company_id': tender.company_id.id,
                'origin': tender.name,
                'order_line': po_lines,
            })
            winner.write({'state': 'awarded', 'is_winner': True})
            (tender.bid_ids - winner).write({'state': 'rejected', 'is_winner': False})
            tender.write({'state': 'awarded', 'purchase_order_id': po.id})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_print_bid_comparison(self):
        self.ensure_one()
        return self.env.ref(
            'l10n_et_purchase_tender.action_report_et_bid_comparison'
        ).report_action(self)


class EtTenderLine(models.Model):
    _name = 'et.tender.line'
    _description = 'Ethiopian Tender Item Line'

    tender_id = fields.Many2one('et.tender', string='Tender', required=True, ondelete='cascade')
    product_id = fields.Many2one('product.product', string='Item / Product', required=True)
    description = fields.Char(string='Specification')
    uom_id = fields.Many2one('uom.uom', string='UoM', compute='_compute_uom', store=True, readonly=False)
    quantity = fields.Float(string='Quantity', required=True, default=1.0)
    target_unit_price = fields.Monetary(string='Est. Unit Price', currency_field='currency_id')
    currency_id = fields.Many2one(related='tender_id.currency_id', readonly=True)

    @api.depends('product_id')
    def _compute_uom(self):
        for line in self:
            if line.product_id and not line.uom_id:
                line.uom_id = line.product_id.uom_po_id or line.product_id.uom_id


class EtTenderBid(models.Model):
    _name = 'et.tender.bid'
    _description = 'Supplier Bid Submission'
    _order = 'total_score desc, id asc'

    tender_id = fields.Many2one('et.tender', string='Tender', required=True, ondelete='cascade')
    company_id = fields.Many2one(related='tender_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(related='tender_id.currency_id', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Supplier', required=True)
    tin_number = fields.Char(related='partner_id.tin_number', string='TIN', readonly=True)
    is_vat_registered = fields.Boolean(related='partner_id.is_vat_registered', string='VAT Reg.', readonly=True)

    bid_bond_amount = fields.Monetary(string='Bid Bond / CPO Amount')
    bid_bond_ref = fields.Char(string='CPO / Guarantee Ref.')
    bid_bond_expiry = fields.Date(string='Bid Bond Expiry')

    technical_score = fields.Float(string='Technical Score (0-100)', default=0.0)
    financial_score = fields.Float(string='Financial Score (0-100)', default=0.0)
    total_score = fields.Float(string='Total Score', compute='_compute_scores_and_total', store=True)
    quoted_total = fields.Monetary(string='Quoted Total', compute='_compute_scores_and_total', store=True)
    is_winner = fields.Boolean(string='Selected Winner')

    line_ids = fields.One2many('et.tender.bid.line', 'bid_id', string='Quoted Prices')
    state = fields.Selection(
        [
            ('submitted', 'Submitted'),
            ('qualified', 'Technically Qualified'),
            ('awarded', 'Awarded'),
            ('rejected', 'Rejected'),
        ],
        string='Status',
        default='submitted',
        required=True,
    )

    @api.depends('technical_score', 'financial_score', 'line_ids.subtotal')
    def _compute_scores_and_total(self):
        for bid in self:
            bid.total_score = round(bid.technical_score + bid.financial_score, 2)
            bid.quoted_total = sum(bid.line_ids.mapped('subtotal'))


class EtTenderBidLine(models.Model):
    _name = 'et.tender.bid.line'
    _description = 'Supplier Bid Line'

    bid_id = fields.Many2one('et.tender.bid', string='Bid', required=True, ondelete='cascade')
    currency_id = fields.Many2one(related='bid_id.currency_id', readonly=True)
    product_id = fields.Many2one('product.product', string='Item / Product', required=True)
    uom_id = fields.Many2one('uom.uom', string='UoM', compute='_compute_uom', store=True, readonly=False)
    quantity = fields.Float(string='Quantity', required=True, default=1.0)
    unit_price = fields.Monetary(string='Quoted Unit Price', required=True, default=0.0)
    subtotal = fields.Monetary(string='Subtotal', compute='_compute_subtotal', store=True)

    @api.depends('product_id')
    def _compute_uom(self):
        for line in self:
            if line.product_id and not line.uom_id:
                line.uom_id = line.product_id.uom_po_id or line.product_id.uom_id

    @api.depends('quantity', 'unit_price')
    def _compute_subtotal(self):
        for line in self:
            line.subtotal = round(line.quantity * line.unit_price, 2)
