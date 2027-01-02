# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestEtPosConfig(TransactionCase):
    def test_pos_config_esrm_mrc_and_fs_sequence(self):
        with self.assertRaises(ValidationError):
            self.env['pos.config'].create({
                'name': 'Invalid MRC POS',
                'et_esrm_enabled': True,
                'et_mrc_code': 'AB',
            })

        cfg = self.env['pos.config'].create({
            'name': 'Bole Flagship POS',
            'et_esrm_enabled': True,
            'et_mrc_code': 'MRC-AA-001234',
            'et_machine_serial': 'SRM-2027-001',
        })
        fs1 = cfg._next_et_fs_number()
        fs2 = cfg._next_et_fs_number()
        self.assertTrue(fs1.startswith('FS-'))
        self.assertNotEqual(fs1, fs2)

    def test_pos_order_fs_number_buyer_tin_and_vat_exempt(self):
        cfg = self.env['pos.config'].create({
            'name': 'Piassa POS',
            'et_esrm_enabled': True,
            'et_mrc_code': 'MRC-AA-009988',
        })
        session = self.env['pos.session'].create({'config_id': cfg.id, 'user_id': self.env.uid})
        buyer = self.env['res.partner'].create({
            'name': 'Ethio Buyer PLC',
            'tin_number': '1122334455',
        })
        vat_tax = self.env['account.tax'].create({
            'name': 'POS VAT 15%',
            'type_tax_use': 'sale',
            'amount': 15.0,
        })
        prod_tax = self.env['product.product'].create({'name': 'Laptop Stand', 'list_price': 1000.0})
        prod_ex = self.env['product.product'].create({'name': 'Bread (Exempt)', 'list_price': 100.0})

        order = self.env['pos.order'].create({
            'session_id': session.id,
            'partner_id': buyer.id,
            'amount_tax': 150.0,
            'amount_total': 1250.0,
            'amount_paid': 1250.0,
            'amount_return': 0.0,
            'lines': [
                (0, 0, {
                    'product_id': prod_tax.id,
                    'qty': 1.0,
                    'price_unit': 1000.0,
                    'price_subtotal': 1000.0,
                    'price_subtotal_incl': 1150.0,
                    'tax_ids': [(6, 0, [vat_tax.id])],
                }),
                (0, 0, {
                    'product_id': prod_ex.id,
                    'qty': 1.0,
                    'price_unit': 100.0,
                    'price_subtotal': 100.0,
                    'price_subtotal_incl': 100.0,
                }),
            ],
        })
        self.assertEqual(order.et_buyer_tin, '1122334455')
        self.assertEqual(order.et_mrc_code, 'MRC-AA-009988')
        self.assertAlmostEqual(order.et_taxable_amount, 1000.0)
        self.assertAlmostEqual(order.et_exempt_amount, 100.0)
        self.assertAlmostEqual(order.et_vat_amount, 150.0)

        order.action_assign_et_fs_number()
        self.assertTrue(order.et_fs_number.startswith('FS-'))

        with self.assertRaises(ValidationError):
            order.et_buyer_tin = '123'
