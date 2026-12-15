# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models, _
from odoo.exceptions import UserError


class EtFuelCoupon(models.Model):
    _name = 'et.fuel.coupon'
    _description = 'Ethiopian Fleet Fuel Coupon'
    _order = 'date desc, id desc'

    name = fields.Char(string='Coupon No.', required=True, copy=False, default='Draft')
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    vehicle_id = fields.Many2one('fleet.vehicle', string='Vehicle', required=True)
    driver_id = fields.Many2one('res.partner', string='Driver', related='vehicle_id.driver_id', store=True, readonly=False)
    date = fields.Date(string='Date (GC)', required=True, default=fields.Date.context_today)
    ethiopian_date = fields.Char(string='Date (EC)', help='e.g. Tahsas 5, 2019 EC')
    fuel_type = fields.Selection(
        [
            ('benzene', 'Benzene (ቤንዚን)'),
            ('diesel', 'Diesel / Naphtha (ናፍታ)'),
        ],
        string='Fuel Type',
        required=True,
        default='diesel',
    )
    station_name = fields.Char(string='Fuel Station (NOC / Total / Yetebaberut)')
    odometer_km = fields.Float(string='Odometer (km)')
    liters = fields.Float(string='Liters', required=True, default=1.0)
    unit_price = fields.Monetary(string='Price / Liter', required=True, default=0.0)
    total_amount = fields.Monetary(string='Total Amount', compute='_compute_total_amount', store=True)
    approved_by_id = fields.Many2one('res.users', string='Approved By', readonly=True)
    state = fields.Selection(
        [
            ('draft', 'Draft'),
            ('approved', 'Approved'),
            ('issued', 'Issued'),
            ('cancelled', 'Cancelled'),
        ],
        string='Status',
        default='draft',
        required=True,
    )

    @api.depends('liters', 'unit_price')
    def _compute_total_amount(self):
        for coupon in self:
            coupon.total_amount = round(coupon.liters * coupon.unit_price, 2)

    def action_approve(self):
        for coupon in self:
            if coupon.state != 'draft':
                raise UserError(_('Only draft fuel coupons can be approved.'))
            if coupon.liters <= 0:
                raise UserError(_('Fuel liters must be greater than zero.'))
            coupon.write({
                'state': 'approved',
                'approved_by_id': self.env.user.id,
            })

    def action_issue(self):
        for coupon in self:
            if coupon.state != 'approved':
                raise UserError(_('Only approved fuel coupons can be issued.'))
            if coupon.name == 'Draft':
                coupon.name = (
                    self.env['ir.sequence'].next_by_code('l10n_et_fleet.seq_fuel')
                    or f'FUEL/{coupon.id:05d}'
                )
            coupon.state = 'issued'

    def action_cancel(self):
        self.write({'state': 'cancelled'})

    def action_draft(self):
        self.write({'state': 'draft'})

    def action_print_coupon(self):
        self.ensure_one()
        return self.env.ref('l10n_et_fleet.action_report_et_fuel_coupon').report_action(self)
