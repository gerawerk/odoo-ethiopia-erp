# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class EtBoqLine(models.Model):
    _name = 'et.boq.line'
    _description = 'Ethiopian Construction Bill of Quantities (BoQ) Line'
    _order = 'sequence asc, id asc'

    sequence = fields.Integer(string='Item No.', default=10)
    project_id = fields.Many2one('project.project', string='Project', required=True, ondelete='cascade')
    company_id = fields.Many2one(related='project_id.company_id', store=True, readonly=True)
    currency_id = fields.Many2one(related='project_id.currency_id', readonly=True)
    code = fields.Char(string='BoQ Code')
    name = fields.Char(string='Work Description', required=True)
    uom_id = fields.Many2one('uom.uom', string='Unit')
    contract_qty = fields.Float(string='Contract Qty', required=True, default=1.0)
    unit_rate = fields.Monetary(string='Unit Rate', required=True, default=0.0)
    contract_amount = fields.Monetary(string='Contract Amount', compute='_compute_amounts', store=True)
    executed_qty = fields.Float(string='Executed Qty (To Date)', default=0.0)
    executed_amount = fields.Monetary(string='Executed Value', compute='_compute_amounts', store=True)
    completion_pct = fields.Float(string='Completion (%)', compute='_compute_amounts', store=True)

    @api.constrains('contract_qty', 'executed_qty', 'unit_rate')
    def _check_quantities(self):
        for line in self:
            if line.contract_qty < 0 or line.executed_qty < 0 or line.unit_rate < 0:
                raise ValidationError(_('BoQ quantities and unit rates cannot be negative.'))

    @api.depends('contract_qty', 'executed_qty', 'unit_rate')
    def _compute_amounts(self):
        for line in self:
            contract_amt = round(line.contract_qty * line.unit_rate, 2)
            exec_amt = round(line.executed_qty * line.unit_rate, 2)
            line.contract_amount = contract_amt
            line.executed_amount = exec_amt
            line.completion_pct = round((line.executed_qty / line.contract_qty) * 100.0, 2) if line.contract_qty > 0 else 0.0
