# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class EtVehicleTrip(models.Model):
    _name = 'et.vehicle.trip'
    _description = 'Ethiopian Vehicle Trip Logbook'
    _order = 'date desc, id desc'

    name = fields.Char(string='Trip No.', required=True, copy=False, default='Draft')
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle', required=True)
    driver_id = fields.Many2one(
        'res.partner',
        string='Driver',
        related='vehicle_id.driver_id',
        store=True,
        readonly=False,
    )
    fuel_coupon_id = fields.Many2one(
        'et.fuel.coupon',
        string='Fuel Coupon',
        domain="[('vehicle_id', '=', vehicle_id), ('state', '=', 'issued')]",
    )
    date = fields.Date(string='Trip Date (GC)', required=True, default=fields.Date.context_today)
    ethiopian_date = fields.Char(string='Trip Date (EC)', help='e.g. Tahsas 5, 2019 EC')
    origin_location = fields.Char(string='Origin', required=True)
    destination_location = fields.Char(string='Destination', required=True)
    purpose = fields.Char(string='Purpose / Mission')

    start_odometer = fields.Float(string='Start Odometer (km)', required=True, default=0.0)
    end_odometer = fields.Float(string='End Odometer (km)', required=True, default=0.0)
    distance_km = fields.Float(string='Distance (km)', compute='_compute_distance_and_efficiency', store=True)
    fuel_efficiency_km_per_l = fields.Float(
        string='Efficiency (km/L)',
        compute='_compute_distance_and_efficiency',
        store=True,
    )
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('done', 'Completed'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    @api.depends('start_odometer', 'end_odometer', 'fuel_coupon_id.liters')
    def _compute_distance_and_efficiency(self):
        for trip in self:
            dist = max(0.0, trip.end_odometer - trip.start_odometer)
            trip.distance_km = round(dist, 2)
            liters = trip.fuel_coupon_id.liters if trip.fuel_coupon_id else 0.0
            trip.fuel_efficiency_km_per_l = round(dist / liters, 2) if liters > 0.0 else 0.0

    def action_done(self):
        for trip in self:
            if trip.state != 'draft':
                raise UserError(_('Only draft trips can be completed.'))
            if trip.end_odometer < trip.start_odometer:
                raise UserError(_('End odometer cannot be less than start odometer.'))
            if trip.name == 'Draft':
                trip.name = (
                    self.env['ir.sequence'].next_by_code('l10n_et_fleet.seq_trip')
                    or f'TRIP/{trip.id:05d}'
                )
            trip.state = 'done'

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_print_trip(self):
        self.ensure_one()
        return self.env.ref('l10n_et_fleet.action_report_et_vehicle_trip').report_action(self)
