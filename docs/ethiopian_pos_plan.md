# Ethiopian POS Fiscal Receipt & ESRM Plan (`l10n_et_pos`)
*Odoo 18.0 Community — Council of Ministers Regulation No. 139/2007 & Directive No. 46/2007*

## 1. Mandatory Fiscal Receipt Elements (Art. 4)
1. **Seller Name, Address & 10-digit TIN**
2. **MRC (Machine Registration Code)** & Fiscal Logo marker
3. **FS No. (Sequential Fiscal Receipt Number)** — gapless 8-digit sequence (`00000001`)
4. **Date & Timestamp** (plus Ethiopian Calendar date)
5. **Buyer TIN** (mandatory for B2B / threshold transactions)
6. **Taxable (15% VAT) vs. Non-Taxable / Exempt Breakdown** & Grand Total

## 2. Milestones (Days 11–15)
- **Day 11 (PR 1 & PR 2):** ✅ Plan, scaffold, `FS No.` / `Z-Report` sequences, `pos.config` ESRM/MRC fields, views, and config tests.
- **Day 12:** ✅ `pos.order` customer TIN, `fs_number`, VAT vs Exempt breakdown, and auto FS numbering on validation.
- **Day 13:** Ethiopian Fiscal Receipt QWeb PDF (`report_et_pos_receipt`).
- **Day 14:** Daily **Z-Report** summary (`et.pos.z.report`) & MOR POS Sales CSV export.
- **Day 15:** Edge-case tests, scripts, and `README.md` update.
