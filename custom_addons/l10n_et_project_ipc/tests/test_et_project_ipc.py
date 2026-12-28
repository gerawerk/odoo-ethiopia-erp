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

    def test_sequential_ipc_cumulative_valuation(self):
        project = self.env['project.project'].create({
            'name': 'Adama Road Phase 1',
            'et_is_construction': True,
            'et_contract_sum': 2000000.0,
            'et_boq_line_ids': [
                (0, 0, {
                    'code': 'R.1',
                    'name': 'Sub-base Compacting',
                    'contract_qty': 100.0,
                    'unit_rate': 2000.0,
                    'executed_qty': 40.0,
                }),
            ],
        })
        ipc1 = self.env['et.ipc'].create({'project_id': project.id})
        ipc1.action_load_boq()
        self.assertAlmostEqual(ipc1.current_gross, 80000.0)
        ipc1.action_certify()
        ipc1.action_approve()
        self.assertTrue(ipc1.name.startswith('IPC/'))

        # Advance BoQ executed_qty to 75 -> IPC #2 should value only the delta (35 * 2000 = 70,000)
        project.et_boq_line_ids[0].executed_qty = 75.0
        ipc2 = self.env['et.ipc'].create({'project_id': project.id})
        ipc2.action_load_boq()
        self.assertAlmostEqual(ipc2.previous_cumulative, 80000.0)
        self.assertAlmostEqual(ipc2.cumulative_gross, 150000.0)
        self.assertAlmostEqual(ipc2.current_gross, 70000.0)
        ipc2.action_certify()

        self.assertEqual(project.et_ipc_count, 2)
        self.assertAlmostEqual(project.et_total_certified_gross, 150000.0)
