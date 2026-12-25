# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Fixed Assets & Tax Depreciation',
    'version': '18.0.1.0.0',
    'category': 'Accounting/Localizations',
    'summary': 'Ethiopian Fixed Asset Register, Proclamation No. 979/2016 & Regulation No. 410/2017 Depreciation',
    'description': """
Ethiopian Fixed Assets & Tax Depreciation
=========================================
Standalone Odoo 18 Community Fixed Assets module aligned with
Federal Income Tax Proclamation No. 979/2016 (Art. 25) and Regulation No. 410/2017:
- Statutory asset categories (Buildings 5% SL, Computers/Software 20% SL / 25% DV,
  Greenhouses 10% SL, Mining 25% SL / 30% DV, General Assets 15% SL / 20% DV)
- Business-use percentage enforcement on buildings
- Annual depreciation schedule generation & book value tracking
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'account',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence_data.xml',
        'data/et_asset_category_data.xml',
        'report/report_asset_register.xml',
        'views/et_asset_category_views.xml',
        'views/et_asset_views.xml',
        'views/et_asset_pool_views.xml',
        'views/res_config_settings_views.xml',
        'wizard/et_asset_mor_wizard_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
