# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import ValidationError
from odoo.tests.common import TransactionCase


class TestEtProjectIpc(TransactionCase):
    def test_project_contract_and_boq_completion(self):
        with self.assertRaises(ValidationError):
            self.env['project.project'].create({
                'name': 'Invalid Retention Project',
                'et_retention_pct': 120.0,
            })

        project = self.env['project.project'].create({
            'name': 'Bole Commercial Tower',
            'et_is_construction': True,
            'et_contract_sum': 10000000.0,
            'et_retention_pct': 5.0,
            'et_advance_pct': 20.0,
            'et_wht_rate': 3.0,
            'et_boq_line_ids': [
                (0, 0, {
                    'code': 'A.1',
                    'name': 'Excavation & Earthworks',
                    'contract_qty': 500.0,
                    'unit_rate': 1000.0,
                    'executed_qty': 250.0,
                }),
                (0, 0, {
                    'code': 'B.1',
                    'name': 'Reinforced Concrete C-25',
                    'contract_qty': 200.0,
                    'unit_rate': 5000.0,
                    'executed_qty': 100.0,
                }),
            ],
        })
        self.assertAlmostEqual(project.et_boq_total_amount, 1500000.0)
        self.assertAlmostEqual(project.et_boq_executed_amount, 750000.0)
        self.assertAlmostEqual(project.et_boq_line_ids[0].completion_pct, 50.0)
