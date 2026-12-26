# Ethiopian Fixed Assets & Tax Depreciation Plan (`l10n_et_assets`)
*Odoo 18.0 Community — Federal Income Tax Proclamation No. 979/2016 Art. 25 & Regulation No. 410/2017*

## 1. Statutory Rates (Regulation No. 410/2017)
| Category | Straight-Line Rate | Diminishing Value Rate | Notes |
| :--- | :---: | :---: | :--- |
| **Buildings & Structures** | **5%** | *N/A (SL only)* | Restricted to business-use % |
| **Greenhouses** | **10%** | *N/A (SL only)* | Agricultural structures |
| **Computers, Software & Data Storage** | **20%** | **25%** | Eligible for pooling / DV |
| **Mining & Petroleum Assets** | **25%** | **30%** | Sector-specific |
| **Other Depreciable Assets (Vehicles, Machinery, Furniture)** | **15%** | **20%** | General business assets |

## 2. Milestones (Days 1–5)
- **Day 1 (PR 1 & PR 2):** ✅ Plan, module scaffold, `et.asset.category` with Reg. 410/2017 seed data, `et.asset` register, depreciation schedule generation, and unit tests.
- **Day 2:** ✅ Asset Pool (`et.asset.pool`) diminishing-balance calculation & asset disposal gain/loss.
- **Day 3:** ✅ `account.move` automated depreciation journal posting & Accounting settings.
- **Day 4:** ✅ Fixed Asset Register QWeb PDF & MOR Tax Depreciation Schedule CSV export.
- **Day 5:** ✅ Final edge-case tests & `README.md` update.
