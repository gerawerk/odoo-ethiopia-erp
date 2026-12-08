# Phase 2: Advanced Ethiopian Accounting & Statutory Reporting Plan
*Odoo 18.0 Community — Production Compliance & Financial Reporting (Days 11–15)*

---

## 1. Phase 2 Schedule Overview

Building on the Phase 1 foundation (`l10n_et_tax`, `l10n_et_vouchers`, `l10n_et_calendar`), Phase 2 closes the operational loop between vouchers, invoices, and Ministry of Revenues (MOR) / AABE statutory reporting:

| Day | Focus Area | Module | Key Deliverable |
| :-: | :--- | :--- | :--- |
| **Day 11** | **Voucher ↔ Invoice/Bill Reconciliation** | `l10n_et_vouchers` | ✅ Link `et.voucher.line` directly to open Vendor Bills / Customer Invoices; auto-populate account/amount and auto-reconcile on payment disbursement (`Paid` status). |
| **Day 12** | **Monthly MOR Tax Declarations** | `l10n_et_reports` | ✅ Wizard + QWeb PDF & CSV export for **Monthly VAT Return** (Output vs. Input VAT) and **Monthly WHT Remittance Schedule** grouped by Ethiopian Month & Year. |
| **Day 13** | **Ethiopian Financial Statements** | `l10n_et_reports` | ✅ Community **Trial Balance**, **Profit & Loss**, and **Balance Sheet** filtered by Ethiopian Fiscal Year (`EFY`, Hamle 1 – Sene 30) with dual GC/EC headers. |
| **Day 14** | **Cheque Printing & Petty Cash Imprest** | `l10n_et_vouchers` | ✅ Printable physical **Bank Cheque QWeb overlay** for BPVs + **Petty Cash Imprest Replenishment** wizard summarizing posted PCVs. |
| **Day 15** | **Test Suite & Multi-Company Hardening** | All modules | ✅ Odoo `TransactionCase` test suites for `l10n_et_tax`, `l10n_et_vouchers`, `l10n_et_reports`, & `l10n_et_hr_payroll`, plus `ir.rule` multi-company record rules. |

---

## 2. Day 11 Specification: Voucher ↔ Invoice/Bill Auto-Reconciliation

### 2.1 Operational Gap Solved
In Phase 1, paying a Vendor Bill via **BPV/CPV** or collecting a Customer Invoice via **CRV** created a balanced General Ledger `account.move`, but left the original `account.move` (`in_invoice` / `out_invoice`) in **`Not Paid`** status until manually reconciled.

### 2.2 Technical Design (`l10n_et_vouchers`)
- **`EtVoucherLine.invoice_id` (`Many2one('account.move')`)**:
  - Filtered dynamically by `voucher_type`:
    - `bpv` / `cpv`: Posted Vendor Bills (`in_invoice`) with `payment_state in ('not_paid', 'partial')`.
    - `crv`: Posted Customer Invoices (`out_invoice`) with `payment_state in ('not_paid', 'partial')`.
  - **`@api.onchange('invoice_id')`**: Automatically fills:
    - `partner_id` (and voucher `partner_id` if empty)
    - `account_id` (from the invoice's Receivable/Payable move line)
    - `amount` (the invoice's `amount_residual`, or `wht_net_payable` if applicable)
    - `name` (e.g., `Settlement of BILL/2026/11/0001`)
- **Auto-Reconciliation on `action_pay()`**:
  - After posting the voucher's `account.move`, match each voucher line's generated Payable/Receivable `account.move.line` with the target invoice's open Payable/Receivable line (same `account_id`, not reconciled) and call `.reconcile()`.
  - Also add a smart button or `"Create Payment Voucher"` action on posted Vendor Bills / Customer Invoices for one-click voucher creation!
