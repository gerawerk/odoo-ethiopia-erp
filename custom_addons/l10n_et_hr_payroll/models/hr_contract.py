# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class HrContract(models.Model):
    _inherit = 'hr.contract'

    et_transport_allowance = fields.Monetary(
        string='Transport Allowance',
        help='Monthly transport allowance (tax-exempt up to statutory cap).',
    )
    et_transport_exempt_limit = fields.Monetary(
        string='Tax-Exempt Transport Cap',
        default=600.0,
        help='Portion of transport allowance exempt from Ethiopian PAYE.',
    )
    et_housing_allowance = fields.Monetary(
        string='Housing Allowance',
        help='Taxable monthly housing allowance.',
    )
    et_position_allowance = fields.Monetary(
        string='Position / Responsibility Allowance',
        help='Taxable monthly position allowance.',
    )
    et_pension_applicable = fields.Boolean(
        string='Pension Applicable (7% / 11%)',
        default=True,
    )
