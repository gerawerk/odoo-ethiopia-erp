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
