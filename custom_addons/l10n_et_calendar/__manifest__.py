# -*- coding: utf-8 -*-
{
    'name': "Ethiopian Calendar & Dual Dating Localization",
    'version': '18.0.1.0.0',
    'category': 'Accounting/Localizations',
    'summary': "Ethiopian (Ge'ez) 13-Month Calendar, GC/EC Dual Dating, and Ethiopian Fiscal Period Management",
    'author': 'Gerawerk / Odoo Ethiopia Localization Team',
    'website': 'https://github.com/gerawerk/odoo-ethiopia-erp',
    'license': 'LGPL-3',
    'depends': [
        'base',
        'account',
        'l10n_et_tax',
        'l10n_et_vouchers',
    ],
    'data': [
        'views/account_move_views.xml',
        'views/et_voucher_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
