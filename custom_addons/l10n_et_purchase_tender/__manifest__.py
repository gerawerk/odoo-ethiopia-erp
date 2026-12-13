# Part of Odoo. See LICENSE file for full copyright and licensing details.
{
    'name': 'Ethiopian Procurement, Tender & Bid Management',
    'version': '18.0.1.0.0',
    'category': 'Inventory/Purchase',
    'summary': 'Purchase Requisitions, Open/Restricted Tenders, Bid Evaluation Matrix, Bid Bonds & GRN Handoff',
    'description': """
Ethiopian Procurement & Tender Management
=========================================
- Department Purchase Requisitions (PRQ) with multi-stage approval
- Open Tender, Restricted Tender, Proforma (RFQ), and Direct Procurement
- Supplier 10-digit TIN & Bid Bond / CPO tracking
- Technical + Financial Bid Evaluation & Award -> Purchase Order -> GRN
""",
    'author': 'Gerawork Zewudu',
    'license': 'LGPL-3',
    'depends': [
        'purchase',
        'l10n_et_tax',
        'l10n_et_calendar',
        'l10n_et_inventory',
    ],
    'data': [
        'security/ir.model.access.csv',
        'security/ir_rule.xml',
        'data/ir_sequence_data.xml',
        'report/report_bid_comparison.xml',
        'views/et_purchase_requisition_views.xml',
        'views/et_tender_views.xml',
        'views/purchase_order_views.xml',
    ],
    'installable': True,
    'application': True,
    'auto_install': False,
}
