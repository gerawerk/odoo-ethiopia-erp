# Ethiopian ERP Suite — Deployment & Operations Guide
*Odoo 18.0 Community Edition*

## 1. Prerequisites
- Python 3.12+ with `odoo-venv`
- PostgreSQL 16 (via `docker-compose.yml` or native service)
- `wkhtmltopdf` (for QWeb PDF generation: WHT Receipts, Vouchers, Cheques, Payslips, GRN/SIV/SRV, Bid Matrix, Fuel/Trip Logs)

## 2. Initial Setup
```bash
sudo docker compose up -d
./scripts/upgrade_all.sh test
./run
```

## 3. Running Automated Tests
```bash
./scripts/run_tests.sh et_erp_test
```

## 4. Module Dependency Order
1. `l10n_et_tax` (10-digit TIN, VAT/TOT, WHT)
2. `l10n_et_calendar` (13-month Ethiopian calendar & EFY bounds)
3. `l10n_et_vouchers` (CPV, CRV, BPV, PCV, Cheque PDF, Imprest)
4. `l10n_et_reports` (MOR VAT/WHT & Financial Statements)
5. `l10n_et_hr_payroll` (PAYE, 7%/11% Pension, Payslips, MOR/POESSA CSV)
6. `l10n_et_inventory` (GRN, SIV, SRV, Bin Card Ledger)
7. `l10n_et_purchase_tender` (PRQ, Tenders, Bid Evaluation, PO -> GRN)
8. `l10n_et_fleet` (Bolo/Insurance Compliance, Fuel Coupons, Trip Logbook)
9. `l10n_et_assets` (Reg. 410/2017 Fixed Assets, Pools, Depreciation JEs & MOR CSV)
10. `l10n_et_project_ipc` (Construction BoQ, IPC, Retention, Advance Recovery, VAT/WHT & Vendor Bill)
