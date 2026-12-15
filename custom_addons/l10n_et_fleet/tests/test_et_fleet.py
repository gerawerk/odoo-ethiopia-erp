# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestEtFleet(TransactionCase):
    def test_fuel_coupon_and_trip_logbook_efficiency(self):
        brand = self.env['fleet.vehicle.model.brand'].create({'name': 'Toyota'})
        model = self.env['fleet.vehicle.model'].create({'name': 'Hilux', 'brand_id': brand.id})
        vehicle = self.env['fleet.vehicle'].create({
            'model_id': model.id,
            'license_plate': 'ET-3-A12345',
            'et_plate_code': '3',
        })

        coupon = self.env['et.fuel.coupon'].create({
            'vehicle_id': vehicle.id,
            'fuel_type': 'diesel',
            'liters': 40.0,
            'unit_price': 95.0,
            'odometer_km': 10000.0,
        })
        self.assertAlmostEqual(coupon.total_amount, 3800.0)
        coupon.action_approve()
        coupon.action_issue()
        self.assertEqual(coupon.state, 'issued')
        self.assertTrue(coupon.name.startswith('FUEL/'))

        trip = self.env['et.vehicle.trip'].create({
            'vehicle_id': vehicle.id,
            'fuel_coupon_id': coupon.id,
            'origin_location': 'Addis Ababa',
            'destination_location': 'Adama',
            'start_odometer': 10000.0,
            'end_odometer': 10400.0,
        })
        self.assertAlmostEqual(trip.distance_km, 400.0)
        self.assertAlmostEqual(trip.fuel_efficiency_km_per_l, 10.0)
        trip.action_done()
        self.assertEqual(trip.state, 'done')
        self.assertTrue(trip.name.startswith('TRIP/'))

        coupon_pdf = coupon.action_print_coupon()
        self.assertEqual(coupon_pdf['report_name'], 'l10n_et_fleet.report_et_fuel_coupon_template')
        trip_pdf = trip.action_print_trip()
        self.assertEqual(trip_pdf['report_name'], 'l10n_et_fleet.report_et_vehicle_trip_template')

        bad_trip = self.env['et.vehicle.trip'].create({
            'vehicle_id': vehicle.id,
            'origin_location': 'Adama',
            'destination_location': 'Addis Ababa',
            'start_odometer': 10400.0,
            'end_odometer': 10300.0,
        })
        with self.assertRaises(UserError):
            bad_trip.action_done()
