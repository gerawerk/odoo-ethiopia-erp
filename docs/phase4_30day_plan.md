# Phase 4: 30-Day Ethiopian ERP Expansion Roadmap
*Odoo 18.0 Community — Production-Grade Modules with Statutory Research*

## Engineering & Research Standards (Per Module)
Before implementing each module, perform deep research on:
1. **Ethiopian Statutory Law & Standards:** Verify exact rates, thresholds, forms, and rules (Proclamation No. 979/2016, Directive No. 13/2018, AABE/IFRS, MOR directives, Customs & NBE rules).
2. **Odoo 18 Community Core Inspection:** Inspect existing `odoo/addons/*` models, views, and accounting hooks so custom modules extend core cleanly without breaking upgrades.
3. **Reliability & Verification:** Include `ir.model.access.csv`, multi-company `ir.rule`, QWeb PDFs / CSV exports, and `TransactionCase` unit tests covering edge cases.

---

## 30-Day Schedule (6 Modules × 5 Days)

| Days | Module | Focus & Statutory Scope |
| :---: | :--- | :--- |
| **1–5** | **`l10n_et_assets`** | ✅ Fixed Assets & Pooling Depreciation (Proclamation No. 979/2016 Art. 25 & Reg. No. 410/2017: Building 5% SL, Intangibles 10%, Computers/Software 25% pool, Other Depreciable Assets 20% pool), disposal gain/loss, `account.move` posting, MOR schedule CSV & Register PDF. |
| **6–10** | **`l10n_et_project_ipc`** | ✅ Construction BoQ (`et.boq.line`), Interim Payment Certificates (`et.ipc`), Retention (5%/10%), Advance Payment Guarantee, VAT/WHT integration, IPC QWeb PDF & billing handoff. |
| **11–15** | **`l10n_et_pos`** | POS Fiscal Receipt & ESRM/MRC serial tracking, customer 10-digit TIN, VAT/Exempt breakdown, Z-Report summary & MOR POS sales CSV. |
| **16–20** | **`l10n_et_real_estate`** | Property & Unit registry, Lease contracts with Ethiopian fiscal calendar & rent escalation, monthly VAT/WHT invoicing, Tenant Statement & Rent Receipt PDF. |
| **21–25** | **`l10n_et_import_export`** | Customs Declarations, LC/CAD/TT & NBE FX tracking, Customs Duty/Excise/Surtax (10%)/Import VAT, Landed Cost allocation to `l10n_et_inventory` GRN. |
| **26–30** | **`l10n_et_audit_compliance`** | Immutable AABE Audit Log, EFY period-lock & closing checklist wizard, demo seed data, full `TransactionCase` test run & CI hardening. |
