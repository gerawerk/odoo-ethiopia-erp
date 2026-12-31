# Ethiopian Construction BoQ & IPC Plan (`l10n_et_project_ipc`)
*Odoo 18.0 Community — FIDIC / MoFED Construction Interim Payment Certificates*

## 1. Calculation Sequence (Ethiopian Construction Standard)
1. **Cumulative Work Executed to Date** − **Previous Cumulative Certified** = **Current Gross Valuation ($\Delta X$)**
2. Less **Retention** (5%–10% of $\Delta X$, capped at `et_retention_cap_pct` of Contract Sum)
3. Less **Advance Payment Recovery** (proportional amortization up to total Advance Payment)
4. = **Net Subtotal Before Tax**
5. Add **15% VAT** − Less **WHT** (if applicable, e.g. 2%/3% or 30% without valid TIN)
6. = **Net Payment Certified**

## 2. Milestones (Days 6–10)
- **Day 6 (PR 1 & PR 2):** ✅ Plan, scaffold, `project.project` construction contract fields, and `et.boq.line` (Bill of Quantities).
- **Day 7:** ✅ `et.ipc` (Interim Payment Certificate) & progress completion engine.
- **Day 8:** ✅ Retention ceiling, Advance Payment Guarantee & recovery, and VAT/WHT calculation.
- **Day 9:** ✅ IPC Certificate QWeb PDF & `account.move` billing handoff.
- **Day 10:** ✅ Edge-case tests, scripts, and `README.md` update.
