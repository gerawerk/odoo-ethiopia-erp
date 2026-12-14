# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import UserError
from odoo.tests.common import TransactionCase


class TestEtProcurement(TransactionCase):
    def test_requisition_to_tender_to_po_to_grn(self):
        product = self.env['product.product'].create({
            'name': 'Network Switch 24-Port',
            'type': 'consu',
        })
        vendor_no_tin = self.env['res.partner'].create({'name': 'No TIN Supplier'})
        vendor_valid = self.env['res.partner'].create({
            'name': 'Ethio Tech Suppliers PLC',
            'tin_number': '1234567890',
            'is_vat_registered': True,
        })

        req = self.env['et.purchase.requisition'].create({
            'department_name': 'IT Infrastructure',
            'procurement_method': 'open_tender',
            'line_ids': [(0, 0, {
                'product_id': product.id,
                'quantity': 5.0,
                'estimated_unit_price': 12000.0,
            })],
        })
        self.assertAlmostEqual(req.estimated_total, 60000.0)
        req.action_submit()
        self.assertTrue(req.name.startswith('PRQ/'))
        req.action_approve()
        self.assertEqual(req.state, 'approved')

        tender_action = req.action_create_tender()
        tender = self.env['et.tender'].browse(tender_action['res_id'])
        tender.action_publish()
        self.assertTrue(tender.name.startswith('TND/'))
        self.assertEqual(tender.state, 'open')

        # Record two bids: highest-scoring without TIN should raise UserError on award
        bid_invalid = self.env['et.tender.bid'].create({
            'tender_id': tender.id,
            'partner_id': vendor_no_tin.id,
            'technical_score': 90.0,
            'financial_score': 90.0,
        })
        bid_valid = self.env['et.tender.bid'].create({
            'tender_id': tender.id,
            'partner_id': vendor_valid.id,
            'bid_bond_amount': 5000.0,
            'bid_bond_ref': 'CPO-778899',
            'technical_score': 85.0,
            'financial_score': 80.0,
            'line_ids': [(0, 0, {
                'product_id': product.id,
                'quantity': 5.0,
                'unit_price': 11500.0,
            })],
        })
        self.assertAlmostEqual(bid_valid.total_score, 165.0)
        self.assertAlmostEqual(bid_valid.quoted_total, 57500.0)

        tender.action_start_evaluation()
        with self.assertRaises(UserError):
            tender.action_award()

        # Select the valid-TIN supplier as winner and award
        bid_valid.is_winner = True
        tender.action_award()
        self.assertEqual(tender.state, 'awarded')
        self.assertEqual(bid_valid.state, 'awarded')
        self.assertEqual(bid_invalid.state, 'rejected')
        self.assertTrue(tender.purchase_order_id)

        pdf_action = tender.action_print_bid_comparison()
        self.assertEqual(
            pdf_action['report_name'],
            'l10n_et_purchase_tender.report_et_bid_comparison_template',
        )

        # PO -> GRN handoff in l10n_et_inventory
        po = tender.purchase_order_id
        grn_action = po.action_create_grn()
        grn = self.env['et.store.document'].browse(grn_action['res_id'])
        self.assertEqual(grn.doc_type, 'grn')
        self.assertEqual(grn.purchase_order_id, po)
        self.assertAlmostEqual(grn.total_amount, 57500.0)
        self.assertEqual(po.et_grn_count, 1)
