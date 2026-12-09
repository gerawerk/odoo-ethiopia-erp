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
