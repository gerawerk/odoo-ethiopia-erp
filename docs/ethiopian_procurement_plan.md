# Ethiopian Procurement, Tender & Bid Management Plan (`l10n_et_purchase_tender`)
*Odoo 18.0 Community — Ethiopian Public & Corporate Procurement Compliance*

## 1. Overview
`l10n_et_purchase_tender` extends Odoo `purchase` with Ethiopian procurement workflows, integrating `l10n_et_tax` (10-digit TIN & VAT/WHT compliance), `l10n_et_calendar` (dual GC/EC dating), and `l10n_et_inventory` (GRN handoff).

## 2. Milestones
1. **PR 1 — Plan, Scaffold & Purchase Requisition:** ✅
   - Module manifest, `PRQ/YYYY/` & `TND/YYYY/` sequences, security access & multi-company `ir.rule`.
   - `et.purchase.requisition` & `et.purchase.requisition.line` (`draft -> submitted -> approved`).
2. **PR 2 — Tender & Bid Evaluation Engine:** ✅
   - `et.tender` & `et.tender.bid` (Open Tender, Restricted Tender, Proforma/RFQ, Direct Procurement).
   - Vendor TIN/VAT validation, Bid Bond / CPO tracking, Technical + Financial scoring, and Award -> `purchase.order`.
3. **PR 3 — Tender Committee QWeb PDF & PO -> GRN Handoff:** ✅
   - Printable Bid Evaluation & Comparison Matrix QWeb PDF.
   - Direct `Create GRN` handoff from awarded `purchase.order` to `l10n_et_inventory`.
4. **PR 4 — Unit Tests & Documentation:** ✅
   - End-to-end `TransactionCase` tests and `README.md` update.
