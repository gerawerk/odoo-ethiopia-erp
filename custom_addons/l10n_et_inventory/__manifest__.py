# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Store Documents (GRN, SIV, SRV & Bin Card)',
    'version': '18.0.1.0.0',
    'category': 'Inventory/Inventory',
    'summary': 'Goods Receiving Note (GRN), Store Issue Voucher (SIV), Store Return Voucher (SRV), and Bin Card Controls',
    'description': """
Ethiopian Store & Inventory Control Suite
=========================================
Implements standard Ethiopian store accountability documents:
- GRN (Goods Receiving Note / የዕቃ መቀበያ ሰነድ)
- SIV (Store Issue Voucher / የዕቃ ማውጫ ሰነድ)
- SRV (Store Return Voucher / የዕቃ መመለሻ ሰነድ)
- Sequential numbering, approval workflow, bilingual QWeb PDF, and Bin Card tracking.
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'stock',
        'l10n_et_calendar',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence_data.xml',
        'report/report_store_document.xml',
        'report/report_bin_card.xml',
        'views/et_store_document_views.xml',
        'views/stock_picking_views.xml',
        'wizard/et_bin_card_wizard_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
