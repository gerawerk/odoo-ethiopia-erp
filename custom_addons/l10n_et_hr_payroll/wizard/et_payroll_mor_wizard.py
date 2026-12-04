# Part of Odoo. See LICENSE file for full copyright and licensing details.

import base64
import csv
import io

from odoo import fields, models


class EtPayrollMorWizard(models.TransientModel):
    _name = 'et.payroll.mor.wizard'
    _description = 'Monthly MOR PAYE & POESSA Pension Declaration Wizard'

    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    declaration_type = fields.Selection(
        [
            ('paye', 'MOR Employment Income Tax (Schedule A)'),
            ('pension', 'POESSA Pension Contribution (7% + 11%)'),
        ],
        string='Declaration Type',
        required=True,
        default='paye',
    )
    date_from = fields.Date(string='Start Date (GC)', required=True)
    date_to = fields.Date(string='End Date (GC)', required=True)
    ethiopian_period = fields.Char(
        string='Ethiopian Period (EC)',
        help='Ethiopian Month & Year (e.g. Hidar 2019 EC).',
    )
    csv_file = fields.Binary(string='CSV Export', readonly=True)
    csv_filename = fields.Char(string='Filename', readonly=True)

    def _get_payslips(self):
        self.ensure_one()
        return self.env['et.payslip'].search(
            [
                ('company_id', '=', self.company_id.id),
                ('state', 'in', ('confirmed', 'paid')),
                ('date_from', '>=', self.date_from),
                ('date_to', '<=', self.date_to),
            ],
            order='employee_id asc, id asc',
        )

    def action_export_csv(self):
        self.ensure_one()
        slips = self._get_payslips()
        output = io.StringIO()
        writer = csv.writer(output)

        if self.declaration_type == 'paye':
            writer.writerow([
                'Employee Name',
                'TIN',
                'Ethiopian Period',
                'Basic Salary',
                'Gross Pay',
                'Taxable Income',
                'PAYE Income Tax',
                'Cost Sharing (10%)',
                'Net Pay',
            ])
            for slip in slips:
                writer.writerow([
                    slip.employee_id.name or '',
                    slip.employee_id.et_tin or '',
                    self.ethiopian_period or slip.ethiopian_period or '',
                    f'{slip.basic_wage:.2f}',
                    f'{slip.gross_pay:.2f}',
                    f'{slip.taxable_income:.2f}',
                    f'{slip.income_tax:.2f}',
                    f'{slip.cost_sharing:.2f}',
                    f'{slip.net_pay:.2f}',
                ])
        else:
            writer.writerow([
                'Employee Name',
                'TIN',
                'Pension ID',
                'Ethiopian Period',
                'Basic Salary',
                'Employee Pension (7%)',
                'Employer Pension (11%)',
                'Total Pension (18%)',
            ])
            for slip in slips:
                total_pension = slip.pension_employee + slip.pension_employer
                writer.writerow([
                    slip.employee_id.name or '',
                    slip.employee_id.et_tin or '',
                    slip.employee_id.et_pension_number or '',
                    self.ethiopian_period or slip.ethiopian_period or '',
                    f'{slip.basic_wage:.2f}',
                    f'{slip.pension_employee:.2f}',
                    f'{slip.pension_employer:.2f}',
                    f'{total_pension:.2f}',
                ])

        filename = f'et_{self.declaration_type}_{self.date_from}_{self.date_to}.csv'
        self.write({
            'csv_file': base64.b64encode(output.getvalue().encode('utf-8')),
            'csv_filename': filename,
        })
        return {
            'type': 'ir.actions.act_window',
            'res_model': self._name,
            'res_id': self.id,
            'view_mode': 'form',
            'target': 'new',
        }
