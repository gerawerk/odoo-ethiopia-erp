# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import fields, models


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
