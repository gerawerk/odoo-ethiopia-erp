# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Construction BoQ & IPC',
    'version': '18.0.1.0.0',
    'category': 'Services/Project',
    'summary': 'Construction Bill of Quantities (BoQ), Interim Payment Certificates (IPC), Retention & Advance Recovery',
    'description': """
Ethiopian Construction BoQ & Interim Payment Certificates (IPC)
=================================================================
- Project Contract Sum, Retention (5%-10% with ceiling), and Advance Payment Guarantee
- Bill of Quantities (BoQ) tracking with unit prices and executed quantities
- Interim Payment Certificates (IPC) with VAT, WHT, Retention & Advance amortization
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'project',
        'account',
        'l10n_et_tax',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence_data.xml',
        'report/report_ipc.xml',
        'views/project_project_views.xml',
        'views/et_boq_views.xml',
        'views/et_ipc_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
