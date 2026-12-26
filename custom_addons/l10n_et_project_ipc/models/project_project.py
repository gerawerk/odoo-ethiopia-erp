# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


class ProjectProject(models.Model):
    _inherit = 'project.project'

    et_is_construction = fields.Boolean(string='Ethiopian Construction Contract')
    et_contract_sum = fields.Monetary(string='Contract Sum (Excl. VAT)', currency_field='currency_id')
    et_retention_pct = fields.Float(string='Retention (%)', default=5.0)
    et_retention_cap_pct = fields.Float(string='Retention Cap (% of Contract)', default=5.0)
    et_advance_pct = fields.Float(string='Advance Payment Recovery (%)', default=20.0)
    et_advance_amount = fields.Monetary(string='Total Advance Paid', currency_field='currency_id')
    et_advance_guarantee_ref = fields.Char(string='Advance Payment Guarantee Ref.')
    et_advance_guarantee_expiry = fields.Date(string='Advance Guarantee Expiry')
    et_wht_rate = fields.Float(string='Construction WHT (%)', default=3.0)
    et_boq_line_ids = fields.One2many('et.boq.line', 'project_id', string='Bill of Quantities (BoQ)')
    et_boq_total_amount = fields.Monetary(
        string='BoQ Total Value',
        currency_field='currency_id',
        compute='_compute_et_boq_totals',
    )
    et_boq_executed_amount = fields.Monetary(
        string='Cumulative Executed Value',
        currency_field='currency_id',
        compute='_compute_et_boq_totals',
    )

    @api.depends('et_boq_line_ids.contract_amount', 'et_boq_line_ids.executed_amount')
    def _compute_et_boq_totals(self):
        for proj in self:
            proj.et_boq_total_amount = round(sum(proj.et_boq_line_ids.mapped('contract_amount')), 2)
            proj.et_boq_executed_amount = round(sum(proj.et_boq_line_ids.mapped('executed_amount')), 2)

    @api.constrains('et_retention_pct', 'et_retention_cap_pct', 'et_advance_pct', 'et_wht_rate')
    def _check_et_contract_percentages(self):
        for proj in self:
            for val in (proj.et_retention_pct, proj.et_retention_cap_pct, proj.et_advance_pct, proj.et_wht_rate):
                if val < 0 or val > 100:
                    raise ValidationError(_('Contract percentages must be between 0% and 100%.'))
