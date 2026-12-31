# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError, ValidationError


class EtIpc(models.Model):
    _name = 'et.ipc'
    _description = 'Ethiopian Construction Interim Payment Certificate (IPC)'
    _order = 'date desc, id desc'

    name = fields.Char(string='IPC No.', required=True, copy=False, default='Draft')
    project_id = fields.Many2one('project.project', string='Project', required=True)
    company_id = fields.Many2one(related='project_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(related='project_id.currency_id', readonly=True)
    partner_id = fields.Many2one('res.partner', string='Contractor / Client')
    date = fields.Date(string='Certificate Date (GC)', required=True, default=fields.Date.context_today)
    ethiopian_date = fields.Char(string='Certificate Date (EC)', help='e.g. Tahsas 15, 2019 EC')
    period_from = fields.Date(string='Period From')
    period_to = fields.Date(string='Period To')

    line_ids = fields.One2many('et.ipc.line', 'ipc_id', string='Valuation Lines')
    cumulative_gross = fields.Monetary(string='Cumulative Executed', compute='_compute_valuation', store=True)
    previous_cumulative = fields.Monetary(string='Previous Certified', compute='_compute_valuation', store=True)
    current_gross = fields.Monetary(string='Current Gross Valuation', compute='_compute_valuation', store=True)
    retention_deduction = fields.Monetary(
        string='Retention Deduction',
        compute='_compute_deductions',
        store=True,
    )
    advance_recovery = fields.Monetary(
        string='Advance Payment Recovery',
        compute='_compute_deductions',
        store=True,
    )
    net_before_tax = fields.Monetary(
        string='Net Before Tax',
        compute='_compute_taxes_and_net',
        store=True,
    )
    vat_amount = fields.Monetary(
        string='VAT (15%)',
        compute='_compute_taxes_and_net',
        store=True,
    )
    wht_amount = fields.Monetary(
        string='Withholding Tax (WHT)',
        compute='_compute_taxes_and_net',
        store=True,
    )
    net_payable = fields.Monetary(
        string='Net Payment Certified',
        compute='_compute_taxes_and_net',
        store=True,
    )

    certified_by_id = fields.Many2one('res.users', string='Certified By (Engineer)', readonly=True)
    approved_by_id = fields.Many2one('res.users', string='Approved By', readonly=True)
    move_id = fields.Many2one('account.move', string='Vendor Bill / Invoice', readonly=True, copy=False)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('certified', 'Engineer Certified'),
            ('approved', 'Approved'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    @api.depends('line_ids.cumulative_amount', 'line_ids.previous_amount')
    def _compute_valuation(self):
        for ipc in self:
            cum = round(sum(ipc.line_ids.mapped('cumulative_amount')), 2)
            prev = round(sum(ipc.line_ids.mapped('previous_amount')), 2)
            ipc.cumulative_gross = cum
            ipc.previous_cumulative = prev
            ipc.current_gross = round(cum - prev, 2)

    @api.depends(
        'current_gross',
        'project_id.et_contract_sum',
        'project_id.et_retention_pct',
        'project_id.et_retention_cap_pct',
        'project_id.et_advance_pct',
        'project_id.et_advance_amount',
    )
    def _compute_deductions(self):
        for ipc in self:
            proj = ipc.project_id
            gross = max(0.0, ipc.current_gross)
            prior_ipcs = self.search([
                ('project_id', '=', proj.id),
                ('state', 'in', ('certified', 'approved')),
                ('id', '!=', ipc.id),
            ])

            ret = round(gross * (proj.et_retention_pct / 100.0), 2)
            if proj.et_contract_sum > 0 and proj.et_retention_cap_pct > 0:
                cap = round(proj.et_contract_sum * (proj.et_retention_cap_pct / 100.0), 2)
                prior_ret = sum(prior_ipcs.mapped('retention_deduction'))
                ret = min(ret, max(0.0, round(cap - prior_ret, 2)))
            ipc.retention_deduction = ret

            adv = round(gross * (proj.et_advance_pct / 100.0), 2)
            if proj.et_advance_amount > 0:
                prior_adv = sum(prior_ipcs.mapped('advance_recovery'))
                adv = min(adv, max(0.0, round(proj.et_advance_amount - prior_adv, 2)))
            else:
                adv = 0.0
            ipc.advance_recovery = adv

    @api.depends(
        'current_gross',
        'retention_deduction',
        'advance_recovery',
        'project_id.et_wht_rate',
        'partner_id.tin_number',
        'partner_id.is_vat_registered',
    )
    def _compute_taxes_and_net(self):
        for ipc in self:
            net_base = max(0.0, round(ipc.current_gross - ipc.retention_deduction - ipc.advance_recovery, 2))
            vat = round(net_base * 0.15, 2) if (not ipc.partner_id or ipc.partner_id.is_vat_registered) else 0.0
            # Punitive 30% WHT if partner is set without a 10-digit Ethiopian TIN
            if ipc.partner_id and not ipc.partner_id.tin_number:
                wht_rate = 30.0
            else:
                wht_rate = ipc.project_id.et_wht_rate or 0.0
            wht = round(net_base * (wht_rate / 100.0), 2)
            ipc.net_before_tax = net_base
            ipc.vat_amount = vat
            ipc.wht_amount = wht
            ipc.net_payable = round(net_base + vat - wht, 2)

    def action_load_boq(self):
        for ipc in self:
            if ipc.state != 'draft':
                raise UserError(_('Can only load BoQ lines on a draft IPC.'))
            prev_ipcs = self.search([
                ('project_id', '=', ipc.project_id.id),
                ('state', 'in', ('certified', 'approved')),
                ('id', '!=', ipc.id),
            ])
            prev_qty_by_boq = {}
            for prev_ipc in prev_ipcs:
                for pl in prev_ipc.line_ids:
                    prev_qty_by_boq[pl.boq_line_id.id] = max(
                        prev_qty_by_boq.get(pl.boq_line_id.id, 0.0),
                        pl.cumulative_qty,
                    )
            ipc.line_ids.unlink()
            ipc.line_ids = [
                (0, 0, {
                    'boq_line_id': boq.id,
                    'previous_qty': prev_qty_by_boq.get(boq.id, 0.0),
                    'cumulative_qty': boq.executed_qty,
                })
                for boq in ipc.project_id.et_boq_line_ids
            ]

    def action_certify(self):
        for ipc in self:
            if ipc.state != 'draft':
                raise UserError(_('Only draft IPCs can be certified.'))
            if not ipc.line_ids:
                raise UserError(_('Please load BoQ lines before certifying.'))
            if ipc.name == 'Draft':
                ipc.name = (
                    self.env['ir.sequence'].next_by_code('l10n_et_project_ipc.seq_ipc')
                    or f'IPC/{ipc.id:05d}'
                )
            ipc.write({'state': 'certified', 'certified_by_id': self.env.user.id})

    def action_approve(self):
        for ipc in self:
            if ipc.state != 'certified':
                raise UserError(_('Only engineer-certified IPCs can be approved.'))
            ipc.write({'state': 'approved', 'approved_by_id': self.env.user.id})

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_print_ipc(self):
        self.ensure_one()
        return self.env.ref('l10n_et_project_ipc.action_report_et_ipc').report_action(self)

    def action_create_bill(self):
        self.ensure_one()
        if self.state != 'approved':
            raise UserError(_('IPC must be approved before creating a Vendor Bill.'))
        if not self.partner_id:
            raise UserError(_('Please select a Contractor / Partner before creating a Vendor Bill.'))
        if self.move_id:
            bill = self.move_id
        else:
            journal = self.env['account.journal'].search([
                ('company_id', '=', self.company_id.id),
                ('type', '=', 'purchase'),
            ], limit=1)
            if not journal:
                raise UserError(_('Please configure a Purchase Journal for this company.'))
            bill = self.env['account.move'].create({
                'move_type': 'in_invoice',
                'partner_id': self.partner_id.id,
                'company_id': self.company_id.id,
                'journal_id': journal.id,
                'invoice_date': self.date,
                'ref': self.name,
                'invoice_line_ids': [(0, 0, {
                    'name': f'{self.name} - {self.project_id.name} (Net Certified Before Tax)',
                    'quantity': 1.0,
                    'price_unit': self.net_before_tax,
                })],
            })
            self.move_id = bill
        return {
            'name': _('IPC Vendor Bill'),
            'type': 'ir.actions.act_window',
            'res_model': 'account.move',
            'view_mode': 'form',
            'res_id': bill.id,
            'target': 'current',
        }


class EtIpcLine(models.Model):
    _name = 'et.ipc.line'
    _description = 'Ethiopian IPC Valuation Line'
    _order = 'id asc'

    ipc_id = fields.Many2one('et.ipc', string='IPC', required=True, ondelete='cascade')
    currency_id = fields.Many2one(related='ipc_id.currency_id', readonly=True)
    boq_line_id = fields.Many2one('et.boq.line', string='BoQ Item', required=True)
    unit_rate = fields.Monetary(related='boq_line_id.unit_rate', readonly=True)
    previous_qty = fields.Float(string='Previous Qty', default=0.0)
    cumulative_qty = fields.Float(string='Cumulative Qty (To Date)', default=0.0)
    current_qty = fields.Float(string='Current Period Qty', compute='_compute_amounts', store=True)
    previous_amount = fields.Monetary(string='Previous Amount', compute='_compute_amounts', store=True)
    cumulative_amount = fields.Monetary(string='Cumulative Amount', compute='_compute_amounts', store=True)
    current_amount = fields.Monetary(string='Current Period Amount', compute='_compute_amounts', store=True)

    @api.constrains('previous_qty', 'cumulative_qty')
    def _check_quantities(self):
        for line in self:
            if line.previous_qty < 0 or line.cumulative_qty < 0:
                raise ValidationError(_('IPC quantities cannot be negative.'))
            if line.cumulative_qty < line.previous_qty:
                raise ValidationError(_('Cumulative quantity cannot be less than previous certified quantity.'))

    @api.depends('previous_qty', 'cumulative_qty', 'unit_rate')
    def _compute_amounts(self):
        for line in self:
            cur_qty = max(0.0, line.cumulative_qty - line.previous_qty)
            line.current_qty = cur_qty
            line.previous_amount = round(line.previous_qty * line.unit_rate, 2)
            line.cumulative_amount = round(line.cumulative_qty * line.unit_rate, 2)
            line.current_amount = round(cur_qty * line.unit_rate, 2)
