# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
from datetime import date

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

    def test_bin_card_ledger_running_balance(self):
        product = self.env['product.product'].create({
            'name': 'Safety Helmet',
            'type': 'consu',
        })
        grn = self.env['et.store.document'].create({
            'doc_type': 'grn',
            'date': date(2026, 12, 1),
            'line_ids': [(0, 0, {'product_id': product.id, 'bin_location': 'BIN-B2', 'quantity': 20.0})],
        })
        grn.action_approve()
        grn.action_done()

        siv = self.env['et.store.document'].create({
            'doc_type': 'siv',
            'date': date(2026, 12, 2),
            'line_ids': [(0, 0, {'product_id': product.id, 'bin_location': 'BIN-B2', 'quantity': 7.0})],
        })
        siv.action_approve()
        siv.action_done()

        srv = self.env['et.store.document'].create({
            'doc_type': 'srv',
            'date': date(2026, 12, 3),
            'line_ids': [(0, 0, {'product_id': product.id, 'bin_location': 'BIN-B2', 'quantity': 2.0})],
        })
        srv.action_approve()
        srv.action_done()

        wiz = self.env['et.bin.card.wizard'].create({
            'product_id': product.id,
            'bin_location': 'BIN-B2',
            'date_from': date(2026, 12, 1),
            'date_to': date(2026, 12, 31),
        })
        entries = wiz._get_ledger_entries()
        self.assertEqual([e['balance'] for e in entries], [20.0, 13.0, 15.0])

        wiz.action_export_csv()
        csv_text = base64.b64decode(wiz.csv_file).decode('utf-8')
        self.assertIn('BIN-B2', csv_text)
        self.assertIn('15.00', csv_text)

        pdf_action = wiz.action_print_pdf()
        self.assertEqual(pdf_action['report_name'], 'l10n_et_inventory.report_et_bin_card_template')
