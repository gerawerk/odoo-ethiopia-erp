# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.tests.common import TransactionCase


class TestEtStoreDocument(TransactionCase):
    def test_grn_siv_srv_workflow_and_numbering(self):
        product = self.env['product.product'].create({
            'name': 'A4 Paper Ream',
            'type': 'consu',
        })
        for doc_type, prefix in (('grn', 'GRN/'), ('siv', 'SIV/'), ('srv', 'SRV/')):
            doc = self.env['et.store.document'].create({
                'doc_type': doc_type,
                'line_ids': [(0, 0, {
                    'product_id': product.id,
                    'bin_location': 'BIN-A1',
                    'quantity': 10.0,
                    'unit_cost': 250.0,
                })],
            })
            self.assertAlmostEqual(doc.total_amount, 2500.0)
            doc.action_approve()
            self.assertEqual(doc.state, 'approved')
            doc.action_done()
            self.assertEqual(doc.state, 'done')
            self.assertTrue(doc.name.startswith(prefix))

            pdf_action = doc.action_print_document()
            self.assertEqual(
                pdf_action['report_name'],
                'l10n_et_inventory.report_et_store_document_template',
            )

    def test_create_store_document_from_stock_picking(self):
        warehouse = self.env['stock.warehouse'].search([
            ('company_id', '=', self.env.company.id),
        ], limit=1)
        product = self.env['product.product'].create({
            'name': 'Printer Toner',
            'type': 'consu',
            'standard_price': 1500.0,
        })
        picking = self.env['stock.picking'].create({
            'picking_type_id': warehouse.in_type_id.id,
            'location_id': self.env.ref('stock.stock_location_suppliers').id,
            'location_dest_id': warehouse.lot_stock_id.id,
            'origin': 'PO-2026-001',
            'move_ids': [(0, 0, {
                'name': 'Printer Toner',
                'product_id': product.id,
                'product_uom': product.uom_id.id,
                'product_uom_qty': 4.0,
                'location_id': self.env.ref('stock.stock_location_suppliers').id,
                'location_dest_id': warehouse.lot_stock_id.id,
            })],
        })
        action = picking.action_create_et_store_document()
        doc = self.env['et.store.document'].browse(action['res_id'])
        self.assertEqual(doc.doc_type, 'grn')
        self.assertEqual(doc.picking_id, picking)
        self.assertEqual(doc.reference, 'PO-2026-001')
        self.assertEqual(len(doc.line_ids), 1)
        self.assertAlmostEqual(doc.total_amount, 6000.0)
        self.assertEqual(picking.et_store_document_count, 1)
