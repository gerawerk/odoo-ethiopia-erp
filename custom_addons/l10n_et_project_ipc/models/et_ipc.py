# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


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

    certified_by_id = fields.Many2one('res.users', string='Certified By (Engineer)', readonly=True)
    approved_by_id = fields.Many2one('res.users', string='Approved By', readonly=True)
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

    @api.depends('previous_qty', 'cumulative_qty', 'unit_rate')
    def _compute_amounts(self):
        for line in self:
            cur_qty = max(0.0, line.cumulative_qty - line.previous_qty)
            line.current_qty = cur_qty
            line.previous_amount = round(line.previous_qty * line.unit_rate, 2)
            line.cumulative_amount = round(line.cumulative_qty * line.unit_rate, 2)
            line.current_amount = round(cur_qty * line.unit_rate, 2)
