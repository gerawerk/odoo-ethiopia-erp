# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Statutory & MOR Tax Reports',
    'version': '18.0.1.0.0',
    'category': 'Accounting/Localizations',
    'summary': 'Monthly MOR VAT Return, WHT Remittance Schedule, and Ethiopian Fiscal Year Financial Reports',
    'description': """
Ethiopian Statutory & MOR Tax Reporting (Phase 2)
=================================================
Provides Ministry of Revenues (MOR) monthly tax declarations and AABE-aligned
financial reporting for Odoo 18.0 Community:
- Monthly VAT Return (Output vs. Input VAT) grouped by Ethiopian Month & Year
- Monthly Withholding Tax (WHT) Remittance Schedule
- CSV export for statutory filing
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'account',
        'l10n_et_tax',
        'l10n_et_vouchers',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'report/mor_tax_declaration_report.xml',
        'report/et_financial_statement_report.xml',
        'wizard/mor_tax_declaration_wizard_views.xml',
        'wizard/et_financial_statement_wizard_views.xml',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
}
