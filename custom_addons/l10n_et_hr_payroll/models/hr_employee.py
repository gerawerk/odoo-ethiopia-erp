# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


class HrEmployee(models.Model):
    _inherit = 'hr.employee'

    et_tin = fields.Char(
        string='Employee TIN',
        groups='hr.group_hr_user',
        help='10-digit Ethiopian Taxpayer Identification Number.',
    )
    et_pension_number = fields.Char(
        string='Pension ID',
        groups='hr.group_hr_user',
        help='Ethiopian Social Security / Pension registration number.',
    )
    et_cost_sharing_active = fields.Boolean(
        string='Cost Sharing Deduction',
        groups='hr.group_hr_user',
        help='Enable higher-education cost-sharing salary deduction (10% of gross).',
    )
