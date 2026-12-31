# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo.exceptions import UserError, ValidationError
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

    def test_retention_ceiling_and_advance_recovery_amortization(self):
        project = self.env['project.project'].create({
            'name': 'Hawassa Industrial Shed',
            'et_is_construction': True,
            'et_contract_sum': 1000000.0,
            'et_retention_pct': 10.0,
            'et_retention_cap_pct': 5.0,  # Max retention = 50,000
            'et_advance_pct': 20.0,
            'et_advance_amount': 100000.0,  # Max advance = 100,000
            'et_boq_line_ids': [
                (0, 0, {
                    'code': 'S.1',
                    'name': 'Steel Structure',
                    'contract_qty': 100.0,
                    'unit_rate': 10000.0,
                    'executed_qty': 40.0,  # 400,000 gross
                }),
            ],
        })
        ipc1 = self.env['et.ipc'].create({'project_id': project.id})
        ipc1.action_load_boq()
        # 10% of 400,000 = 40,000 (under 50,000 cap); 20% of 400,000 = 80,000 (under 100,000 advance)
        self.assertAlmostEqual(ipc1.retention_deduction, 40000.0)
        self.assertAlmostEqual(ipc1.advance_recovery, 80000.0)
        ipc1.action_certify()

        # Next 400,000 -> retention capped at remaining 10,000; advance capped at remaining 20,000
        project.et_boq_line_ids[0].executed_qty = 80.0
        ipc2 = self.env['et.ipc'].create({'project_id': project.id})
        ipc2.action_load_boq()
        self.assertAlmostEqual(ipc2.retention_deduction, 10000.0)
        self.assertAlmostEqual(ipc2.advance_recovery, 20000.0)

    def test_ipc_vat_wht_and_net_payable_with_and_without_tin(self):
        vendor_tin = self.env['res.partner'].create({
            'name': 'Sunshine Construction PLC',
            'tin_number': '0011223344',
            'is_vat_registered': True,
        })
        vendor_no_tin = self.env['res.partner'].create({
            'name': 'Unregistered Subcontractor',
            'is_vat_registered': False,
        })
        project = self.env['project.project'].create({
            'name': 'Mekelle Water Project',
            'et_is_construction': True,
            'et_contract_sum': 1000000.0,
            'et_retention_pct': 5.0,
            'et_retention_cap_pct': 5.0,
            'et_advance_pct': 20.0,
            'et_advance_amount': 200000.0,
            'et_wht_rate': 3.0,
            'et_boq_line_ids': [
                (0, 0, {
                    'code': 'W.1',
                    'name': 'Pipeline Trenching',
                    'contract_qty': 100.0,
                    'unit_rate': 1000.0,
                    'executed_qty': 100.0,  # 100,000 gross
                }),
            ],
        })

        # Valid TIN + VAT: 100k - 5k ret - 20k adv = 75k base; +15% VAT (11,250) - 3% WHT (2,250) = 84,000
        ipc_valid = self.env['et.ipc'].create({'project_id': project.id, 'partner_id': vendor_tin.id})
        ipc_valid.action_load_boq()
        self.assertAlmostEqual(ipc_valid.net_before_tax, 75000.0)
        self.assertAlmostEqual(ipc_valid.vat_amount, 11250.0)
        self.assertAlmostEqual(ipc_valid.wht_amount, 2250.0)
        self.assertAlmostEqual(ipc_valid.net_payable, 84000.0)

        # No TIN & no VAT: 75k base; 0 VAT - 30% punitive WHT (22,500) = 52,500
        ipc_no_tin = self.env['et.ipc'].create({'project_id': project.id, 'partner_id': vendor_no_tin.id})
        ipc_no_tin.action_load_boq()
        self.assertAlmostEqual(ipc_no_tin.vat_amount, 0.0)
        self.assertAlmostEqual(ipc_no_tin.wht_amount, 22500.0)
        self.assertAlmostEqual(ipc_no_tin.net_payable, 52500.0)

        pdf_action = ipc_valid.action_print_ipc()
        self.assertEqual(pdf_action['report_name'], 'l10n_et_project_ipc.report_et_ipc_template')

        ipc_valid.action_certify()
        ipc_valid.action_approve()
        bill_action = ipc_valid.action_create_bill()
        bill = self.env['account.move'].browse(bill_action['res_id'])
        self.assertEqual(bill.move_type, 'in_invoice')
        self.assertEqual(bill.partner_id, vendor_tin)
        self.assertAlmostEqual(bill.amount_untaxed, 75000.0)
        self.assertEqual(ipc_valid.move_id, bill)

    def test_ipc_edge_case_guards(self):
        project = self.env['project.project'].create({
            'name': 'Edge Case Bridge',
            'et_boq_line_ids': [(0, 0, {
                'code': 'E.1',
                'name': 'Piling',
                'contract_qty': 10.0,
                'unit_rate': 1000.0,
                'executed_qty': 5.0,
            })],
        })
        ipc = self.env['et.ipc'].create({'project_id': project.id})
        with self.assertRaises(UserError):
            ipc.action_create_bill()

        with self.assertRaises(ValidationError):
            self.env['et.ipc.line'].create({
                'ipc_id': ipc.id,
                'boq_line_id': project.et_boq_line_ids[0].id,
                'previous_qty': 5.0,
                'cumulative_qty': 3.0,
            })
