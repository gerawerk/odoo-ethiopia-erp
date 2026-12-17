# Part of Odoo. See LICENSE file for full copyright and licensing details.

from datetime import timedelta

from odoo import api, fields, models


class FleetVehicle(models.Model):
    _inherit = 'fleet.vehicle'

    et_plate_code = fields.Selection(
        [
            ('1', 'Code 1 (Taxi)'),
            ('2', 'Code 2 (Private)'),
            ('3', 'Code 3 (Commercial)'),
            ('4', 'Code 4 (Government)'),
            ('5', 'Code 5 (NGO / Aid)'),
            ('UN', 'UN / Diplomatic'),
        ],
        string='ET Plate Code',
    )
    et_bolo_expiry_date = fields.Date(string='Bolo Inspection Expiry')
    et_insurance_expiry_date = fields.Date(string='Third-Party Insurance Expiry')
    et_libre_number = fields.Char(string='Libre / Registration No.')
    et_compliance_status = fields.Selection(
        [
            ('valid', 'Compliant'),
            ('expiring_soon', 'Expiring Soon (<= 30d)'),
            ('expired', 'Expired'),
        ],
        string='ET Compliance Status',
        compute='_compute_et_compliance_status',
    )

    @api.depends('et_bolo_expiry_date', 'et_insurance_expiry_date')
    def _compute_et_compliance_status(self):
        today = fields.Date.context_today(self)
        soon_limit = today + timedelta(days=30)
        for vehicle in self:
            dates = [d for d in (vehicle.et_bolo_expiry_date, vehicle.et_insurance_expiry_date) if d]
            if not dates:
                vehicle.et_compliance_status = 'valid'
                continue
            earliest = min(dates)
            if earliest < today:
                vehicle.et_compliance_status = 'expired'
            elif earliest <= soon_limit:
                vehicle.et_compliance_status = 'expiring_soon'
            else:
                vehicle.et_compliance_status = 'valid'
