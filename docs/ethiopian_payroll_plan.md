# Ethiopian Payroll Module Plan (`l10n_et_hr_payroll`)
*Odoo 18.0 Community — Proclamation No. 979/2016 Compliance*

## 1. Overview
`l10n_et_hr_payroll` provides Ethiopian statutory payroll management on top of Odoo 18 Community (`hr`, `hr_contract`, `account`, `l10n_et_calendar`).

## 2. Statutory Calculation Rules
### Income Tax (PAYE) Brackets (ETB/month)
| Taxable Income (ETB) | Rate | Deduction (ETB) |
| :--- | :---: | :---: |
| `0 – 600` | 0% | 0.00 |
| `601 – 1,650` | 10% | 60.00 |
| `1,651 – 3,200` | 15% | 142.50 |
| `3,201 – 5,250` | 20% | 302.50 |
| `5,251 – 7,800` | 25% | 565.00 |
| `7,801 – 10,900` | 30% | 955.00 |
| `> 10,900` | 35% | 1,500.00 |

### Pension Contributions
- **Employee Pension:** 7% of Basic Salary
- **Employer Pension:** 11% of Basic Salary

## 3. Milestones
1. **PR 1 — Plan & Scaffold:** Architecture doc, module manifest, security, `hr.employee` & `hr.contract` Ethiopian payroll fields.
2. **PR 2 — Payroll Engine:** `et.payslip` & `et.payslip.run` with PAYE bracket calculator, 7%/11% pension, overtime (`1.5x`, `1.75x`, `2.0x`, `2.5x`), cost sharing, and Net Pay.
3. **PR 3 — Accounting & Payslip PDF:** Automated `account.move` journal entries + QWeb Payslip PDF.
4. **PR 4 — MOR Declaration & Tests:** Monthly MOR Income Tax & Pension CSV export + `TransactionCase` unit tests.
