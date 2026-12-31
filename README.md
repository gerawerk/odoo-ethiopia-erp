# Ethiopian ERP Suite for Odoo (Odoo 18.0)

A comprehensive, enterprise-grade **Ethiopian ERP Localization & Business Suite** built for Odoo 18.0. 

This repository houses an 8-module suite of Ethiopian business modules complying with the regulations of the **Ministry of Revenues (MOR)**, the **Accounting & Auditing Board of Ethiopia (AABE)**, and the **Federal Income Tax Proclamation No. 979/2016** — with automated CI validation, `TransactionCase` test suites, and multi-company `ir.rule` isolation across every module.

---

## 📦 Active Modules (The 10-Module Ethiopian ERP Suite)

| Module | Name | Purpose | Status |
| :--- | :--- | :--- | :---: |
| **`l10n_et_tax`** | Ethiopian Tax & TIN Foundation | 10-digit TIN validation, 15% VAT, 2%/10% TOT, automated 2% WHT deduction & official MOR WHT certificate. | 🚀 Active |
| **`l10n_et_vouchers`** | Ethiopian Financial Vouchers | Cash Payment (CPV), Cash Receipt (CRV), Bank Payment (BPV), Petty Cash (PCV), 4-stage approval workflow & Amharic amount-in-words. | 🚀 Active |
| **`l10n_et_calendar`** | Ethiopian (Ge'ez) Calendar | 13-month calendar engine, Hamle 1 – Sene 30 fiscal year, and dual-date (GC + EC) display on invoices and vouchers. | 🚀 Active |
| **`l10n_et_reports`** | Ethiopian Statutory & MOR Reports | Monthly MOR VAT Return & WHT Remittance Schedule wizard with CSV export and QWeb PDF report. | 🚀 Active |
| **`l10n_et_hr_payroll`** | Ethiopian Payroll & PIT | Employment Income Tax progressive brackets (0% - 35%), 7% employee + 11% employer pension (18% total), overtime, and payslips. | 🚀 Active |
| **`l10n_et_inventory`** | Ethiopian Store Documents | Goods Receiving Note (GRN), Store Issue Voucher (SIV), Store Return Voucher (SRV), and bin card controls. | 🚀 Active |
| **`l10n_et_purchase_tender`** | Ethiopian Procurement & Tenders | Purchase Requisitions (PRQ), Open/Restricted Tenders, Bid Bond/CPO & scoring, Bid Matrix PDF, and PO-to-GRN handoff. | 🚀 Active |
| **`l10n_et_fleet`** | Ethiopian Fleet & Fuel | Bolo/Insurance tracking, Fuel Coupons (FUEL/YYYY/), Trip Logbook (TRIP/YYYY/), km/L efficiency, and QWeb PDFs. | 🚀 Active |
| **`l10n_et_assets`** | Ethiopian Fixed Assets | Reg. 410/2017 depreciation (5% SL buildings, 20–30% DV pools), disposal gain/loss, `account.move` posting, Asset PDF & MOR CSV. | 🚀 Active |
| **`l10n_et_project_ipc`** | Ethiopian Construction BoQ & IPC | Bill of Quantities (BoQ), Interim Payment Certificates (IPC), Retention cap, Advance Recovery, 15% VAT/WHT, PDF & Vendor Bill handoff. | 🚀 Active |

---

## 🌟 Key Architecture Principles

1. **100% UI-Configurable Rules**: Tax percentages, withholding thresholds (10k goods / 3k services), and accounting accounts are editable from the UI without touching code.
2. **Solid Invariants**: Fixed statutory rules (such as 10-digit numeric TIN length) are strictly enforced in Python constraints.
3. **Clean Modular Structure**: Independent addons in `custom_addons/` that can be installed together or separately.

---

## 🚀 Quick Start

### 1. Start PostgreSQL (Docker)
```bash
sudo docker compose up -d
```

### 2. Run Odoo
```bash
./run
```
Access the system at **`http://localhost:8069`**.

### 3. Upgrade All 8 Modules & Run Unit Tests
```bash
./scripts/upgrade_all.sh test
./scripts/run_tests.sh
```
See [docs/deployment_guide.md](docs/deployment_guide.md) for production setup and module dependency order.

---

## 📁 Repository Structure

```text
├── custom_addons/
│   ├── l10n_et_tax/          # Tax, TIN validation & Withholding Tax
│   ├── l10n_et_vouchers/     # Financial Vouchers (CPV, CRV, BPV, PCV)
│   ├── l10n_et_calendar/     # 13-Month Ethiopian Ge'ez Calendar
│   ├── l10n_et_reports/      # Monthly MOR VAT & WHT Reports (CSV & PDF)
│   ├── l10n_et_hr_payroll/   # Payroll, PIT (0-35%) & 18% Pension
│   ├── l10n_et_inventory/    # Store Issue & Goods Receiving (SIV / GRN)
│   ├── l10n_et_purchase_tender/ # Procurement, Tenders, Bid Scoring & GRN Handoff
│   ├── l10n_et_fleet/           # Fleet, Fuel Coupons & Vehicle Trip Logbook
│   ├── l10n_et_assets/          # Fixed Assets, Reg. 410/2017 Pools & MOR CSV
│   └── l10n_et_project_ipc/     # Construction BoQ, IPC, Retention & Vendor Bill
├── docs/
│   ├── ethiopian_accounting_plan.md        # Phase 1 roadmap
│   ├── ethiopian_accounting_phase2_plan.md # Phase 2 statutory reporting roadmap
│   ├── ethiopian_payroll_plan.md           # Ethiopian Payroll roadmap
│   ├── ethiopian_procurement_plan.md       # Ethiopian Procurement & Tender roadmap
│   ├── ethiopian_fleet_plan.md             # Ethiopian Fleet & Fuel roadmap
│   ├── ethiopian_assets_plan.md            # Ethiopian Fixed Assets roadmap
│   ├── ethiopian_project_ipc_plan.md       # Ethiopian Construction BoQ & IPC roadmap
│   └── phase4_30day_plan.md                # Phase 4 30-day expansion roadmap
├── docker-compose.yml        # PostgreSQL 16 container setup
├── odoo.conf                 # Odoo server configuration
├── run.sh                    # Startup runner script (symlinked to ./run)
└── .gitignore
```
