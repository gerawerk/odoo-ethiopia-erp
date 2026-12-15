# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Fleet, Fuel Coupon & Vehicle Logbook',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Fleet',
    'summary': 'Ethiopian Bolo/Insurance tracking, Fuel Coupons, and Vehicle Trip Logbook',
    'description': """
Ethiopian Fleet & Fuel Accountability
=====================================
- Ethiopian vehicle plate code, Bolo inspection renewal, and Third-Party Insurance expiry
- Sequential Fuel Coupons (FUEL/YYYY/) with approval & issuance workflow
- Vehicle Trip Logbook (TRIP/YYYY/) and odometer tracking
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'fleet',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence_data.xml',
        'report/report_fleet_log.xml',
        'views/fleet_vehicle_views.xml',
        'views/et_fuel_coupon_views.xml',
        'views/et_vehicle_trip_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
