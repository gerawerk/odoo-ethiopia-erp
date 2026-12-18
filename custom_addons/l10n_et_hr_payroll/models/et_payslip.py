# Part of Odoo. See LICENSE file for full copyright and licensing details.

from odoo import api, fields, models
from odoo.exceptions import UserError

# Proclamation No. 979/2016 monthly employment income tax brackets (ETB):
# (upper_bound, rate, deduction)
_ET_PAYE_BRACKETS = (
    (600.0, 0.00, 0.0),
    (1650.0, 0.10, 60.0),
    (3200.0, 0.15, 142.5),
    (5250.0, 0.20, 302.5),
    (7800.0, 0.25, 565.0),
    (10900.0, 0.30, 955.0),
    (float('inf'), 0.35, 1500.0),
)


def compute_ethiopian_paye(taxable_income):
    """Return monthly Ethiopian PAYE income tax for a given taxable income."""
    if taxable_income <= 0.0:
        return 0.0
    for upper, rate, deduction in _ET_PAYE_BRACKETS:
        if taxable_income <= upper:
            return round(max(0.0, taxable_income * rate - deduction), 2)
    return 0.0


class EtPayslipRun(models.Model):
    _name = 'et.payslip.run'
    _description = 'Ethiopian Monthly Payroll Batch'
    _order = 'date_start desc, id desc'

    name = fields.Char(string='Batch Name', required=True)
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    date_start = fields.Date(string='Date From', required=True)
    date_end = fields.Date(string='Date To', required=True)
    ethiopian_period = fields.Char(string='Ethiopian Period (EC)')
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    payslip_ids = fields.One2many('et.payslip', 'payslip_run_id', string='Payslips')
    total_gross = fields.Monetary(string='Total Gross', compute='_compute_batch_totals', store=True)
    total_paye = fields.Monetary(string='Total PAYE', compute='_compute_batch_totals', store=True)
    total_pension = fields.Monetary(string='Total Pension (18%)', compute='_compute_batch_totals', store=True)
    total_net_pay = fields.Monetary(string='Total Net Pay', compute='_compute_batch_totals', store=True)
    state = fields.Selection(
        [('draft', 'Draft'), ('confirmed', 'Confirmed'), ('paid', 'Paid')],
        string='Status',
        default='draft',
        required=True,
    )

    @api.depends(
        'payslip_ids.gross_pay',
        'payslip_ids.income_tax',
        'payslip_ids.pension_employee',
        'payslip_ids.pension_employer',
        'payslip_ids.net_pay',
    )
    def _compute_batch_totals(self):
        for batch in self:
            slips = batch.payslip_ids
            batch.total_gross = round(sum(slips.mapped('gross_pay')), 2)
            batch.total_paye = round(sum(slips.mapped('income_tax')), 2)
            batch.total_pension = round(
                sum(slips.mapped('pension_employee')) + sum(slips.mapped('pension_employer')),
                2,
            )
            batch.total_net_pay = round(sum(slips.mapped('net_pay')), 2)

    def action_generate_payslips(self):
        self.ensure_one()
        contracts = self.env['hr.contract'].search([
            ('company_id', '=', self.company_id.id),
            ('state', '=', 'open'),
        ])
        existing_emp_ids = set(self.payslip_ids.mapped('employee_id').ids)
        vals_list = []
        for contract in contracts:
            if contract.employee_id.id in existing_emp_ids:
                continue
            vals_list.append({
                'name': f'{self.name} - {contract.employee_id.name}',
                'employee_id': contract.employee_id.id,
                'contract_id': contract.id,
                'company_id': self.company_id.id,
                'date_from': self.date_start,
                'date_to': self.date_end,
                'ethiopian_period': self.ethiopian_period,
                'payslip_run_id': self.id,
            })
        if vals_list:
            slips = self.env['et.payslip'].create(vals_list)
            slips.action_compute()

    def action_confirm_all(self):
        self.ensure_one()
        self.payslip_ids.filtered(lambda s: s.state == 'draft').action_confirm()
        self.state = 'confirmed'

    def action_mark_paid_all(self):
        self.ensure_one()
        self.payslip_ids.filtered(lambda s: s.state == 'confirmed').action_paid()
        self.state = 'paid'


class EtPayslip(models.Model):
    _name = 'et.payslip'
    _description = 'Ethiopian Employee Payslip'
    _order = 'date_from desc, id desc'

    name = fields.Char(string='Reference', required=True, default='New')
    employee_id = fields.Many2one('hr.employee', string='Employee', required=True)
    contract_id = fields.Many2one(
        'hr.contract',
        string='Contract',
        required=True,
        domain="[('employee_id', '=', employee_id), ('state', '=', 'open')]",
    )
    company_id = fields.Many2one(
        'res.company',
        string='Company',
        required=True,
        default=lambda self: self.env.company,
    )
    currency_id = fields.Many2one(related='company_id.currency_id', readonly=True)
    payslip_run_id = fields.Many2one('et.payslip.run', string='Payroll Batch', ondelete='cascade')
    date_from = fields.Date(string='Date From', required=True)
    date_to = fields.Date(string='Date To', required=True)
    ethiopian_period = fields.Char(string='Ethiopian Period (EC)')
    move_id = fields.Many2one('account.move', string='Journal Entry', readonly=True, copy=False)
    state = fields.Selection(
        [('draft', 'Draft'), ('confirmed', 'Confirmed'), ('paid', 'Paid')],
        string='Status',
        default='draft',
        required=True,
    )

    # Earnings
    basic_wage = fields.Monetary(string='Basic Salary', compute='_compute_from_contract', store=True, readonly=False)
    transport_allowance = fields.Monetary(string='Transport Allowance', compute='_compute_from_contract', store=True, readonly=False)
    transport_exempt = fields.Monetary(string='Tax-Exempt Transport', compute='_compute_from_contract', store=True, readonly=False)
    housing_allowance = fields.Monetary(string='Housing Allowance', compute='_compute_from_contract', store=True, readonly=False)
    position_allowance = fields.Monetary(string='Position Allowance', compute='_compute_from_contract', store=True, readonly=False)

    # Overtime hours
    monthly_standard_hours = fields.Float(string='Standard Monthly Hours', default=160.0)
    ot_hours_150 = fields.Float(string='Overtime 1.5x (hrs)')
    ot_hours_175 = fields.Float(string='Overtime 1.75x (hrs)')
    ot_hours_200 = fields.Float(string='Overtime 2.0x (hrs)')
    ot_hours_250 = fields.Float(string='Overtime 2.5x (hrs)')
    overtime_pay = fields.Monetary(string='Overtime Pay', compute='_compute_totals', store=True)

    # Other deductions
    other_deductions = fields.Monetary(string='Other Deductions / Loans')

    # Computed Totals
    gross_pay = fields.Monetary(string='Gross Pay', compute='_compute_totals', store=True)
    taxable_income = fields.Monetary(string='Taxable Income', compute='_compute_totals', store=True)
    income_tax = fields.Monetary(string='Income Tax (PAYE)', compute='_compute_totals', store=True)
    pension_employee = fields.Monetary(string='Employee Pension (7%)', compute='_compute_totals', store=True)
    pension_employer = fields.Monetary(string='Employer Pension (11%)', compute='_compute_totals', store=True)
    cost_sharing = fields.Monetary(string='Cost Sharing (10%)', compute='_compute_totals', store=True)
    total_deductions = fields.Monetary(string='Total Deductions', compute='_compute_totals', store=True)
    net_pay = fields.Monetary(string='Net Pay', compute='_compute_totals', store=True)

    @api.onchange('employee_id')
    def _onchange_employee_id(self):
        if self.employee_id:
            contract = self.env['hr.contract'].search([
                ('employee_id', '=', self.employee_id.id),
                ('state', '=', 'open'),
            ], limit=1)
            if contract:
                self.contract_id = contract

    @api.depends('contract_id')
    def _compute_from_contract(self):
        for slip in self:
            c = slip.contract_id
            if not c:
                continue
            slip.basic_wage = c.wage
            slip.transport_allowance = c.et_transport_allowance
            slip.transport_exempt = min(c.et_transport_allowance, c.et_transport_exempt_limit)
            slip.housing_allowance = c.et_housing_allowance
            slip.position_allowance = c.et_position_allowance

    @api.depends(
        'basic_wage',
        'transport_allowance',
        'transport_exempt',
        'housing_allowance',
        'position_allowance',
        'monthly_standard_hours',
        'ot_hours_150',
        'ot_hours_175',
        'ot_hours_200',
        'ot_hours_250',
        'other_deductions',
        'contract_id.et_pension_applicable',
        'employee_id.et_cost_sharing_active',
    )
    def _compute_totals(self):
        for slip in self:
            hourly = (slip.basic_wage / slip.monthly_standard_hours) if slip.monthly_standard_hours else 0.0
            ot_pay = round(
                hourly * (
                    slip.ot_hours_150 * 1.5
                    + slip.ot_hours_175 * 1.75
                    + slip.ot_hours_200 * 2.0
                    + slip.ot_hours_250 * 2.5
                ),
                2,
            )
            gross = slip.basic_wage + slip.transport_allowance + slip.housing_allowance + slip.position_allowance + ot_pay
            taxable = max(0.0, gross - slip.transport_exempt)
            paye = compute_ethiopian_paye(taxable)

            pension_emp = round(slip.basic_wage * 0.07, 2) if slip.contract_id.et_pension_applicable else 0.0
            pension_er = round(slip.basic_wage * 0.11, 2) if slip.contract_id.et_pension_applicable else 0.0
            cost_share = round(slip.basic_wage * 0.10, 2) if slip.employee_id.et_cost_sharing_active else 0.0

            deductions = paye + pension_emp + cost_share + slip.other_deductions
            slip.overtime_pay = ot_pay
            slip.gross_pay = gross
            slip.taxable_income = taxable
            slip.income_tax = paye
            slip.pension_employee = pension_emp
            slip.pension_employer = pension_er
            slip.cost_sharing = cost_share
            slip.total_deductions = deductions
            slip.net_pay = gross - deductions

    def action_compute(self):
        self._compute_from_contract()
        self._compute_totals()

    def _prepare_payroll_move_vals(self):
        self.ensure_one()
        company = self.company_id
        required_accounts = (
            company.et_payroll_journal_id,
            company.et_payroll_expense_account_id,
            company.et_payroll_paye_account_id,
            company.et_payroll_pension_account_id,
            company.et_payroll_net_payable_account_id,
        )
        if not all(required_accounts):
            return None

        partner_id = self.employee_id.work_contact_id.id or False
        total_expense = round(self.gross_pay + self.pension_employer, 2)
        total_pension = round(self.pension_employee + self.pension_employer, 2)
        net_and_other = round(self.net_pay + self.cost_sharing + self.other_deductions, 2)

        line_vals = [
            (0, 0, {
                'name': f'{self.name} - Salary & Employer Pension Expense',
                'account_id': company.et_payroll_expense_account_id.id,
                'partner_id': partner_id,
                'debit': total_expense,
                'credit': 0.0,
            }),
        ]
        if self.income_tax > 0.0:
            line_vals.append((0, 0, {
                'name': f'{self.name} - PAYE Income Tax Payable',
                'account_id': company.et_payroll_paye_account_id.id,
                'partner_id': partner_id,
                'debit': 0.0,
                'credit': self.income_tax,
            }))
        if total_pension > 0.0:
            line_vals.append((0, 0, {
                'name': f'{self.name} - Pension Payable (7% + 11%)',
                'account_id': company.et_payroll_pension_account_id.id,
                'partner_id': partner_id,
                'debit': 0.0,
                'credit': total_pension,
            }))
        if net_and_other > 0.0:
            line_vals.append((0, 0, {
                'name': f'{self.name} - Net Salary & Deductions Payable',
                'account_id': company.et_payroll_net_payable_account_id.id,
                'partner_id': partner_id,
                'debit': 0.0,
                'credit': net_and_other,
            }))

        return {
            'move_type': 'entry',
            'journal_id': company.et_payroll_journal_id.id,
            'date': self.date_to,
            'ref': self.name,
            'line_ids': line_vals,
        }

    def action_confirm(self):
        for slip in self:
            if slip.state != 'draft':
                raise UserError('Only draft payslips can be confirmed.')
            if not slip.move_id:
                move_vals = slip._prepare_payroll_move_vals()
                if move_vals:
                    move = self.env['account.move'].create(move_vals)
                    move.action_post()
                    slip.move_id = move
            slip.state = 'confirmed'

    def action_paid(self):
        for slip in self:
            if slip.state != 'confirmed':
                raise UserError('Only confirmed payslips can be marked as paid.')
            slip.state = 'paid'

    def action_reset_draft(self):
        self.write({'state': 'draft'})

    def action_print_payslip(self):
        self.ensure_one()
        return self.env.ref('l10n_et_hr_payroll.action_report_et_payslip').report_action(self)
