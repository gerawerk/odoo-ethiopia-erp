# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian POS Fiscal Receipt & ESRM',
    'version': '18.0.1.0.0',
    'category': 'Sales/Point of Sale',
    'summary': 'Ethiopian ESRM/MRC Machine Registration, Sequential FS No., Buyer TIN, VAT/Exempt Breakdown & Z-Reports',
    'description': """
Ethiopian POS Fiscal Receipt & ESRM Compliance (Reg. No. 139/2007)
==================================================================
- Machine Registration Code (MRC) & Fiscal Memory tracking per POS terminal
- Gapless sequential Fiscal Receipt Numbers (FS No.)
- Buyer 10-digit TIN & VAT vs. Exempt item breakdown
- Printable Ethiopian Fiscal Receipt QWeb PDF & Daily Z-Report CSV export
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'point_of_sale',
        'l10n_et_tax',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence_data.xml',
        'views/pos_config_views.xml',
        'views/pos_order_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
