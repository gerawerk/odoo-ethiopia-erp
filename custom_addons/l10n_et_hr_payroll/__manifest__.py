# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Payroll (PAYE & Pension)',
    'version': '18.0.1.0.0',
    'category': 'Human Resources/Payroll',
    'summary': 'Ethiopian Income Tax (PAYE), 7%/11% Pension, Overtime, Allowances, and Payslips for Odoo 18 Community',
    'description': """
Ethiopian Payroll Management (Proclamation No. 979/2016)
========================================================
- Ethiopian progressive PAYE income tax brackets (0% - 35%)
- 7% Employee & 11% Employer Pension contributions
- Taxable & non-taxable allowances (Transport, Housing, Position)
- Overtime multipliers (1.5x, 1.75x, 2.0x, 2.5x) & Cost Sharing deductions
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'hr',
        'hr_contract',
        'account',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'report/et_payslip_report.xml',
        'views/res_config_settings_views.xml',
        'views/hr_employee_views.xml',
        'views/hr_contract_views.xml',
        'views/et_payslip_views.xml',
        'wizard/et_payroll_mor_wizard_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
