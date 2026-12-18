# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
from datetime import date

from odoo.tests.common import TransactionCase

from ..models.et_payslip import compute_ethiopian_paye


class TestEthiopianPayroll(TransactionCase):
    def test_paye_all_seven_brackets(self):
        self.assertEqual(compute_ethiopian_paye(0.0), 0.0)
        self.assertEqual(compute_ethiopian_paye(600.0), 0.0)
        self.assertEqual(compute_ethiopian_paye(1000.0), 40.0)
        self.assertEqual(compute_ethiopian_paye(2500.0), 232.5)
        self.assertEqual(compute_ethiopian_paye(4000.0), 497.5)
        self.assertEqual(compute_ethiopian_paye(6000.0), 935.0)
        self.assertEqual(compute_ethiopian_paye(9000.0), 1745.0)
        self.assertEqual(compute_ethiopian_paye(20000.0), 5500.0)

    def test_payslip_computation_pension_overtime_and_cost_sharing(self):
        employee = self.env['hr.employee'].create({
            'name': 'Abebe Bikila',
            'et_tin': '1234567890',
            'et_cost_sharing_active': True,
        })
        contract = self.env['hr.contract'].create({
            'name': 'Abebe Contract',
            'employee_id': employee.id,
            'wage': 16000.0,
            'et_transport_allowance': 1000.0,
            'et_transport_exempt_limit': 600.0,
            'et_housing_allowance': 2000.0,
            'et_position_allowance': 0.0,
            'et_pension_applicable': True,
            'state': 'open',
            'date_start': date(2026, 1, 1),
        })
        slip = self.env['et.payslip'].create({
            'name': 'SLIP/2026/11/001',
            'employee_id': employee.id,
            'contract_id': contract.id,
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
            'ot_hours_150': 10.0,  # 16000 / 160 * 10 * 1.5 = 1500
        })
        slip.action_compute()

        self.assertAlmostEqual(slip.overtime_pay, 1500.0)
        self.assertAlmostEqual(slip.gross_pay, 20500.0)
        self.assertAlmostEqual(slip.taxable_income, 19900.0)
        self.assertAlmostEqual(slip.income_tax, 5465.0)  # 19900 * 0.35 - 1500
        self.assertAlmostEqual(slip.pension_employee, 1120.0)  # 16000 * 0.07
        self.assertAlmostEqual(slip.pension_employer, 1760.0)  # 16000 * 0.11
        self.assertAlmostEqual(slip.cost_sharing, 1600.0)  # 16000 * 0.10
        self.assertAlmostEqual(slip.net_pay, 20500.0 - (5465.0 + 1120.0 + 1600.0))

        pdf_action = slip.action_print_payslip()
        self.assertEqual(pdf_action['report_name'], 'l10n_et_hr_payroll.report_et_payslip')

    def test_payslip_confirm_creates_balanced_journal_entry(self):
        company = self.env.company
        journal = self.env['account.journal'].search([
            ('company_id', '=', company.id),
            ('type', '=', 'general'),
        ], limit=1)
        expense_acc = self.env['account.account'].create({
            'name': 'Salary Expense Test',
            'code': '6100ET',
            'account_type': 'expense',
        })
        paye_acc = self.env['account.account'].create({
            'name': 'PAYE Payable Test',
            'code': '2110ET',
            'account_type': 'liability_current',
        })
        pension_acc = self.env['account.account'].create({
            'name': 'Pension Payable Test',
            'code': '2120ET',
            'account_type': 'liability_current',
        })
        net_acc = self.env['account.account'].create({
            'name': 'Net Salaries Payable Test',
            'code': '2130ET',
            'account_type': 'liability_current',
        })
        company.write({
            'et_payroll_journal_id': journal.id,
            'et_payroll_expense_account_id': expense_acc.id,
            'et_payroll_paye_account_id': paye_acc.id,
            'et_payroll_pension_account_id': pension_acc.id,
            'et_payroll_net_payable_account_id': net_acc.id,
        })

        employee = self.env['hr.employee'].create({'name': 'Tirunesh Dibaba'})
        contract = self.env['hr.contract'].create({
            'name': 'Tirunesh Contract',
            'employee_id': employee.id,
            'wage': 10000.0,
            'et_pension_applicable': True,
            'state': 'open',
            'date_start': date(2026, 1, 1),
        })
        slip = self.env['et.payslip'].create({
            'name': 'SLIP/2026/11/002',
            'employee_id': employee.id,
            'contract_id': contract.id,
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
        })
        slip.action_compute()
        slip.action_confirm()

        self.assertEqual(slip.state, 'confirmed')
        self.assertTrue(slip.move_id)
        self.assertEqual(slip.move_id.state, 'posted')
        total_debit = sum(slip.move_id.line_ids.mapped('debit'))
        total_credit = sum(slip.move_id.line_ids.mapped('credit'))
        self.assertAlmostEqual(total_debit, total_credit)
        self.assertAlmostEqual(total_debit, 11100.0)  # 10000 gross + 1100 employer pension

    def test_mor_paye_and_poessa_pension_csv_export(self):
        employee = self.env['hr.employee'].create({
            'name': 'Haile Gebrselassie',
            'et_tin': '0987654321',
            'et_pension_number': 'PEN-9988',
        })
        contract = self.env['hr.contract'].create({
            'name': 'Haile Contract',
            'employee_id': employee.id,
            'wage': 10000.0,
            'et_pension_applicable': True,
            'state': 'open',
            'date_start': date(2026, 1, 1),
        })
        slip = self.env['et.payslip'].create({
            'name': 'SLIP/2026/11/003',
            'employee_id': employee.id,
            'contract_id': contract.id,
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
        })
        slip.action_compute()
        slip.action_confirm()

        paye_wizard = self.env['et.payroll.mor.wizard'].create({
            'declaration_type': 'paye',
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
            'ethiopian_period': 'Hidar 2019 EC',
        })
        paye_wizard.action_export_csv()
        paye_csv = base64.b64decode(paye_wizard.csv_file).decode('utf-8')
        self.assertIn('Haile Gebrselassie', paye_csv)
        self.assertIn('0987654321', paye_csv)

        pension_wizard = self.env['et.payroll.mor.wizard'].create({
            'declaration_type': 'pension',
            'date_from': date(2026, 11, 1),
            'date_to': date(2026, 11, 30),
            'ethiopian_period': 'Hidar 2019 EC',
        })
        pension_wizard.action_export_csv()
        pension_csv = base64.b64decode(pension_wizard.csv_file).decode('utf-8')
        self.assertIn('PEN-9988', pension_csv)
        self.assertIn('700.00', pension_csv)
        self.assertIn('1100.00', pension_csv)
        self.assertIn('1800.00', pension_csv)

    def test_payslip_batch_totals_and_mark_paid_all(self):
        emp = self.env['hr.employee'].create({'name': 'Kenenisa Bekele'})
        self.env['hr.contract'].create({
            'name': 'Kenenisa Contract',
            'employee_id': emp.id,
            'wage': 10000.0,
            'et_pension_applicable': True,
            'state': 'open',
            'date_start': date(2026, 1, 1),
        })
        batch = self.env['et.payslip.run'].create({
            'name': 'Payroll Dec 2026',
            'date_start': date(2026, 12, 1),
            'date_end': date(2026, 12, 31),
            'ethiopian_period': 'Tahsas 2019 EC',
        })
        batch.action_generate_payslips()
        self.assertTrue(batch.payslip_ids)
        self.assertGreaterEqual(batch.total_gross, 10000.0)
        self.assertGreaterEqual(batch.total_pension, 1800.0)

        batch.action_confirm_all()
        self.assertEqual(batch.state, 'confirmed')
        batch.action_mark_paid_all()
        self.assertEqual(batch.state, 'paid')
        self.assertTrue(all(s.state == 'paid' for s in batch.payslip_ids))
