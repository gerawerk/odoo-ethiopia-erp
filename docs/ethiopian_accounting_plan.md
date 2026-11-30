# 10-Day Ethiopian Accounting Localization Plan
*Odoo 18.0 Community — Practical Implementation & Learning Schedule*

## 1. Architectural Design Principle: UI-Configurable vs. Hardcoded Invariants

To ensure the localization adapts cleanly to future Ethiopian legislative updates without requiring code changes, we adhere strictly to this design principle:

```mermaid
flowchart TD
    subgraph UIConfigurable["UI-Level Configurable (Settings & Masters)"]
        T1["Tax Rates (15% VAT, 2% TOT, 10% TOT)<br/>→ Standard Odoo account.tax records (UI editable)"]
        T2["WHT Goods Threshold (Default: 10,000 ETB)<br/>→ Stored in res.company / res.config.settings"]
        T3["WHT Services Threshold (Default: 3,000 ETB)<br/>→ Stored in res.company / res.config.settings"]
        T4["WHT Default Deduction Rate (Default: 2%)<br/>→ Stored in res.company / res.config.settings"]
    end

    subgraph HardcodedInvariant["Solid Invariants (Code Constraints)"]
        H1["Ethiopian TIN Size (10 Digits)<br/>→ Invariant for decades in Ethiopia<br/>→ Enforced via @api.constrains('tin_number')"]
        H2["TIN Format<br/>→ Must consist strictly of 10 numeric digits"]
    end
```

---

## 2. 10-Day Schedule Overview

| Day | Focus Area | Key Deliverable | UI-Configurable Parameters |
| :-: | :--- | :--- | :--- |
| **Day 1** | **TIN & Settings Foundation** | Scaffold `l10n_et_tax`, 10-digit TIN validation, Ethiopian Settings panel in UI | Ethiopian Settings page in Accounting Settings |
| **Day 2** | **VAT & TOT** | Configure 15% VAT, 0% Export, Exempt & 2%/10% Turnover Tax | Rates & Accounts fully editable under *Accounting -> Taxes* |
| **Day 3** | **Withholding Tax** | Automated 2% WHT deduction based on configurable thresholds | Goods limit (10k), Services limit (3k), and WHT rate (2%) in UI |
| **Day 4** | **WHT Certificate** | Official printable Ministry of Revenues (MOR) WHT Receipt | Certificate numbering sequence & issuer info |
| **Day 5** | **Voucher Models** | Scaffold `l10n_et_vouchers` (CPV, CRV, BPV, PCV) | Journals & Accounts mapped via UI |
| **Day 6** | **Approval Flow** | 4-stage workflow (*Draft -> Checked -> Approved -> Paid*) | Approval limit amounts & User groups |
| **Day 7** | **Bilingual Vouchers** | Amharic/English amount-in-words & printable PDF with 4 signatures | Signature titles & company header |
| **Day 8** | **Ethiopian Calendar** | Python conversion engine for 13-month Ge'ez Calendar | Leap year & month names |
| **Day 9** | **Dual Dating** | Dual GC/EC date display & Ethiopian fiscal month periods | Fiscal Year date bounds (Hamle 1 – Sene 30) |
| **Day 10** | **Enterprise Simulation** | Full simulated Ethiopian enterprise business cycle in ETB | End-to-end verification and review |

---

## 3. Day 1 Specification: `l10n_et_tax` Foundation

### 3.1 10-Digit TIN Validation (`res.partner`)
- In Ethiopia, every taxpayer is assigned a **10-digit Tax Identification Number (TIN)**.
- **Python Invariant Constraint**:
  ```python
  @api.constrains('tin_number')
  def _check_tin_number(self):
      for partner in self:
          if partner.tin_number:
              cleaned = partner.tin_number.strip()
              if len(cleaned) != 10 or not cleaned.isdigit():
                  raise ValidationError(_(
                      "Invalid Ethiopian TIN Number '%s'! "
                      "An Ethiopian TIN must consist of exactly 10 numeric digits."
                  ) % partner.tin_number)
  ```

### 3.2 UI-Configurable Ethiopian Settings (`res.company` & `res.config.settings`)
Exposed in **Settings -> Accounting -> Ethiopian Tax Localization**:
- `et_wht_enabled`: Enable/disable automatic Withholding Tax calculations.
- `et_wht_goods_threshold`: Minimum bill amount for goods to trigger WHT (default: `10000.00 ETB`).
- `et_wht_services_threshold`: Minimum bill amount for services to trigger WHT (default: `3000.00 ETB`).
- `et_wht_rate`: Withholding tax percentage (default: `2.0%`).
- `et_wht_tax_id`: The withholding tax record to apply on qualifying bills.
- `et_wht_journal_id`: The journal for recording tax withholdings.
- `et_wht_officer_name`: Authorized tax officer name printed on WHT certificates.
- `et_wht_officer_title`: Authorized officer title printed on WHT certificates.

---

## 4. Day 4 Specification: Official MOR Withholding Tax Certificate (`l10n_et_tax`)

### 4.1 Legal Mandate
Under the **Federal Income Tax Proclamation No. 979/2016** (Articles 88–93) and Council of Ministers Regulation No. 410/2017:
- Any business or withholding agent deducting 2% Withholding Tax from suppliers (Goods $\ge$ 10,000 ETB, Services $\ge$ 3,000 ETB) must provide an official **Withholding Tax Receipt (የተቀናሽ ግብር ደረሰኝ)** to the payee.
- Suppliers rely on this official certificate to submit to the Ministry of Revenues (MOR) to claim tax credits against their annual corporate profit tax.

### 4.2 Technical Architecture & Deliverables
1. **Sequential Certificate Numbering (`ir.sequence`)**:
   - Code: `l10n_et_tax.wht.receipt`
   - Format: `WHT/%(year)s/00001`
   - Generated automatically when vendor bills with WHT are confirmed (`action_post`), or manually via `action_generate_wht_receipt()`.
   - Also supports manual booklet serial numbers (`wht_manual_receipt_number`) for companies utilizing pre-printed MOR paper pads.
2. **Bilingual Amount-in-Words Converter (`amount_to_text_am.py`)**:
   - Converts monetary ETB amounts into official Amharic financial wording:
     - Example: `15,432.75 ETB` $\rightarrow$ *"አስራ አምስት ሺህ አራት መቶ ሰላሳ ሁለት ብር ከሰባ አምስት ሳንቲም ብቻ"*
   - In English: *"Fifteen Thousand Four Hundred Thirty-Two Birr and Seventy-Five Cents Only"*
3. **Official Printable QWeb PDF Report (`action_report_wht_receipt`)**:
   - Layout matching the Ministry of Revenues standard format:
     - Ministry Header (Federal Democratic Republic of Ethiopia Ministry of Revenues / የገቢዎች ሚኒስቴር).
     - Withholding Agent (Company) TIN, VAT Reg No, Registered Address.
     - Payee (Supplier) Name, 10-digit TIN, VAT Reg No, Address.
     - Transaction summary: Gross Untaxed, Base for WHT, Rate (2%), Withheld Amount, Net Disbursed.
     - Withheld amount printed in both Amharic & English words.
     - Legal declaration and 3 signature blocks (Prepared By, Authorized Officer, Official Seal / Stamp).
4. **WHT Receipts Dashboard**:
   - Direct menu in Invoicing: **Vendors $\rightarrow$ WHT Receipts (የተቀናሽ ደረሰኝ)**.
   - Filter and review all WHT receipts issued in any tax period, with one-click reprint.

---

## 5. Day 5 Specification: Ethiopian Financial Vouchers (`l10n_et_vouchers`)

### 5.1 Business Context & Statutory Mandate
In Ethiopia, internal financial controls and external statutory audits governed by the **Accounting & Auditing Board of Ethiopia (AABE)** require dedicated payment and receipt vouchers with strict sequential numbering, multi-account breakdown, and dual-currency text representation before funds are disbursed or acknowledged.

### 5.2 The 4 Ethiopian Voucher Types
1. **CPV (Cash Payment Voucher / የጥሬ ገንዘብ ክፍያ ማዘዣ)**:
   - Covers all direct cash payments from the cashier/safe.
   - Tied to cash journals.
   - Sequential format: `CPV/%(year)s/00001`.
2. **CRV (Cash Receipt Voucher / የጥሬ ገንዘብ መቀበያ ሰነድ)**:
   - Acknowledges all cash receipts deposited into the main cashier.
   - Tied to cash journals.
   - Sequential format: `CRV/%(year)s/00001`.
3. **BPV (Bank Payment Voucher / የባንክ ክፍያ ማዘዣ / ቼክ)**:
   - Manages payments disbursed via Bank Cheque, CPO (Certified Payment Order), or Electronic Bank Transfer (CBE, Awash, Telebirr, etc.).
   - Captures cheque leaf number, cheque date, and beneficiary bank details.
   - Tied to bank journals.
   - Sequential format: `BPV/%(year)s/00001`.
4. **PCV (Petty Cash Voucher / የጥቃቅን ወጪ ማዘዣ)**:
   - Manages day-to-day petty cash disbursements under the imprest fund system.
   - Sequential format: `PCV/%(year)s/00001`.

### 5.3 Technical Architecture & Deliverables
- **Data Models**: `et.voucher` and `et.voucher.line`.
- **Automatic Double-Entry General Ledger Posting**:
  - Payment (`cpv`, `bpv`, `pcv`): Debit line accounts (Expenses/Payables/Assets), Credit Journal default liquidity account (Cash/Bank).
  - Receipt (`crv`): Debit Journal default liquidity account (Cash/Bank), Credit line accounts (Revenue/Receivables).
- **Sequences**: 4 independent `ir.sequence` records for CPV, CRV, BPV, and PCV.
- **Dedicated Menus**: Main menu **Vouchers (የክፍያ ሰነዶች)** under Invoicing with filtered sub-actions for each voucher type.
- **Smart Link**: Direct navigation between Voucher and created `account.move` Journal Entry.

---

## 6. Day 6 Specification: 4-Stage Approval Workflow & Security Groups (`l10n_et_vouchers`)

### 6.1 Ethiopian Segregation of Duties (SoD)
Under Ethiopian internal audit standards, cash and bank disbursement must strictly observe the 4-eye / multi-stage principle across 4 defined roles:
1. **Prepared By (ያዘጋጀው)**: Clerk / Accountant creates draft voucher, records line items, and attaches receipts.
2. **Checked By (የመረመረው)**: Senior Accountant / Internal Auditor reviews documentary evidence, coding, and mathematical accuracy.
3. **Approved By (የፈቀደው)**: Finance Director / General Manager authorizes disbursement. Enforces configurable financial threshold limits.
4. **Paid / Disbursed By (የከፈለው/ገንዘብ ያዥ)**: Cashier disburses physical cash or executes bank transfer, triggering double-entry general ledger posting.

### 6.2 Technical Architecture & Deliverables
1. **4 Security Groups (`security/security_groups.xml`)**:
   - `group_voucher_user`: Preparer / Officer (ያዘጋጀው)
   - `group_voucher_checker`: Checker / Auditor (የመረመረው)
   - `group_voucher_manager`: Approver / Finance Manager (የፈቀደው)
   - `group_voucher_cashier`: Cashier / Disburser (የከፈለ / ገንዘብ ያዥ)
2. **Signatory Audit Trail on `et.voucher`**:
   - `prepared_by_id`, `prepared_date`
   - `checked_by_id`, `checked_date`
   - `approved_by_id`, `approved_date`
   - `paid_by_id`, `paid_date`
   - `rejection_reason` (with alert banner when returned for correction)
3. **UI-Configurable Approval Thresholds**:
   - `voucher_approval_threshold`: Minimum amount requiring Finance Manager / Executive authorization (Default: `50,000.00 ETB`).
   - `voucher_require_checker`: Toggle to enforce mandatory two-tier checker verification.
   - Configurable in **Settings -> Accounting -> Ethiopian Financial Vouchers**.
4. **Lifecycle State Transitions**:
   - `draft` $\xrightarrow{\text{action\_check}}$ `checked` $\xrightarrow{\text{action\_approve}}$ `approved` $\xrightarrow{\text{action\_pay}}$ `paid`.
   - `action_reject`: Returns voucher to `draft` with mandatory justification note.
   - `action_cancel`: Reverses any posted accounting entry and marks voucher cancelled.

---

## 7. Day 7 Specification: Bilingual Printable Voucher QWeb PDF Report (`l10n_et_vouchers`)

### 7.1 Statutory Layout & Standards
In accordance with Ethiopian GAAP and AABE audit guidelines, corporate payment vouchers must generate an official printable document containing:
- Distinct header per voucher type:
  - **CPV**: Cash Payment Voucher / የጥሬ ገንዘብ ክፍያ ማዘዣ
  - **CRV**: Cash Receipt Voucher / የጥሬ ገንዘብ መቀበያ ሰነድ
  - **BPV**: Bank Payment Voucher / የባንክ ክፍያ ማዘዣ / ቼክ
  - **PCV**: Petty Cash Voucher / የጥቃቅን ወጪ ማዘዣ
- Issuer Company details (Name, TIN, VAT No, Registered Address).
- Payee / Payer identification, 10-digit TIN, and business purpose / memo.
- Bank instrument details for BPV (Instrument type, Cheque leaf / CPO / Transfer number, cheque date, beneficiary bank & account).
- Multi-line breakdown table: line item description, General Ledger account code and name, and line amounts.
- Total amount displayed in both **Amharic** words (*"አስራ አምስት ሺህ አራት መቶ ሰላሳ ሁለት ብር ከሰባ አምስት ሳንቲም ብቻ"*) and **English** words (*"Fifteen Thousand Four Hundred Thirty-Two Birr and Seventy-Five Cents Only"*).

### 7.2 The 4 Mandatory Signature Blocks
The voucher report features 4 side-by-side signature blocks showing the authenticated user, approval date, and signature space:
1. **Prepared By (ያዘጋጀው)**: Name, date, signature.
2. **Checked By (የመረመረው)**: Senior accountant / internal auditor name, verification date, signature.
3. **Approved By (የፈቀደው)**: Finance director / executive approver name, approval date, signature.
4. **Disbursed By (የከፈለው/ገንዘብ ያዥ)**: Cashier or bank signatory name, disbursement date, signature.
- **Payee Acknowledgement Box**: Legal receipt statement with receiver name, signature, and official company stamp / seal box.

### 7.3 Action & UI Integration
- Report Action: `action_report_et_voucher` (`qweb-pdf`).
- Header button **`Print Voucher (ሰነድ አትም)`** available on the form and on each list row.

---

## 8. Day 8 Specification: Ethiopian (Ge'ez) 13-Month Calendar Conversion Engine (`l10n_et_calendar`)

### 8.1 Statutory Context & Mechanics
Statutory Ethiopian tax filings with the Ministry of Revenues (MOR) and local corporate practice follow the **Ethiopian Ge'ez Calendar (የኢትዮጵያ ዘመን አቆጣጠር)**:
- 12 equal months of 30 days each (360 days).
- A 13th month, **ጳጉሜን (Pagume)**, consisting of 5 days in standard years and 6 days in Ethiopian leap years.
- Leap year rule: $(Year \pmod 4 == 3)$, occurring the year before a Gregorian leap year.
- Ethiopian New Year (*እንቁጣጣሽ / Meskerem 1*) falls on September 11 (or September 12 following a 6-day Pagume).

### 8.2 Technical Implementation (`tools/ethiopian_date.py`)
- Standard Julian Day Number (JDN) astronomical algorithm for lossless bidirectional conversion:
  - `gregorian_to_ethiopian(dt) -> (year, month, day)`
  - `ethiopian_to_gregorian(year, month, day) -> datetime.date`
- Full bilingual month dictionaries in Amharic and English:
  - *መስከረም (Meskerem), ጥቅምት (Tikimt), ኅዳር (Hidar), ታኅሣሥ (Tahsas), ጥር (Tir), የካቲት (Yekatit), መጋቢት (Megabit), ሚያዝያ (Miyazya), ግንቦት (Ginbot), ሰኔ (Sene), ሐምሌ (Hamle), ነሐሴ (Nehase), ጳጉሜን (Pagume)*.
- Out-of-bounds validation raising `ValueError` on invalid months ($>13$) or days ($>30$, or $>5/6$ for Pagume).

---

## 9. Day 9 Specification: Dual Dating & Ethiopian Fiscal Year Periods (`l10n_et_calendar`)

### 9.1 Business Need & Compliance
Ethiopian companies operate simultaneously in global commerce (Gregorian Calendar / GC) and domestic statutory compliance (Ethiopian Calendar / EC). Dual dating removes ambiguity across accounting documents.

### 9.2 Ethiopian Fiscal Year (Hamle 1 – Sene 30)
Under Ethiopian Federal Proclamation:
- The statutory fiscal year runs from **Hamle 1 (Month 11)** to **Sene 30 (Month 10)** of the following year (approx. July 8 to July 7).
- Quarters:
  - **Q1**: Hamle, Nehase, Pagume, Meskerem
  - **Q2**: Tikimt, Hidar, Tahsas
  - **Q3**: Tir, Yekatit, Megabit
  - **Q4**: Miyazya, Ginbot, Sene
- Helper methods: `get_ethiopian_fiscal_year(date)`, `get_ethiopian_fiscal_year_bounds(fiscal_year)`.

### 9.3 Model & UI Integration
- **`account.move` and `et.voucher` Extensions**:
  - `et_date_display`: Official Amharic date string (e.g. `ኅዳር 20, 2019 ዓ.ም.`).
  - `et_year`, `et_month`, `et_day`: Discrete integers for indexing and period reporting.
  - `et_fiscal_year`: Stored indexed code (e.g. `2019 EFY`).
  - `et_fiscal_quarter`: Stored selection field (`Q1`, `Q2`, `Q3`, `Q4`).
- **Views**:
  - Form views: Highlighted Ethiopian date right beside invoice and voucher dates.
  - List views: Optional column for Ethiopian Date and Ethiopian Fiscal Year.
  - Search views: Group by Ethiopian Fiscal Year and Quarter.

---

## 10. Day 10 Specification: Enterprise Simulation & End-to-End Compliance Audit

### 10.1 Objective
Day 10 executes an end-to-end automated corporate fiscal simulation (`scripts/simulate_ethiopian_enterprise.py`) verifying all statutory and internal audit requirements across Days 1 through 9.

### 10.2 Simulated Enterprise Profile
- **Company**: Awash Tech & Trading S.C. (አዋሽ ቴክ ኤንድ ትሬዲንግ አ.ማ.)
- **TIN**: `0045892147` | **VAT**: `ET-VAT-992384`
- **Registered Address**: Kirkos (ቂርቆስ), Woreda 03, House No 412, Addis Ababa
- **WHT Officer**: Abebe Bikila (Senior Tax Accountant)
- **Voucher Approval Limit**: `50,000.00 ETB` (Segregation of Duties Enforced)

### 10.3 Executed Transaction Cycle & Audit Results

| Step | Transaction | Reference | Amount (ETB) | Ethiopian Compliance Verifications | Audit Status |
| :---: | :--- | :--- | :---: | :--- | :---: |
| **1** | **Vendor Bill with 2% WHT** | `BILL/2026/11/0001` | 67,800.00 | • 2% WHT (1,200 ETB) deducted automatically on 60,000 ETB untaxed.<br>• Official MOR Certificate `WHT/2026/00004` issued.<br>• Amharic words: *"አንድ ሺህ ሁለት መቶ ብር ብቻ"*.<br>• Dual date: `ኅዳር 21, 2019 ዓ.ም.` (`2019 EFY`). | **PASSED (Balanced)** |
| **2** | **Bank Payment Voucher (BPV)** | `BPV/2026/00002` | 67,800.00 | • Exceeds 50,000 ETB limit $\rightarrow$ Enforced Checker & Approver.<br>• Bank Cheque `CBE-CHQ-990145` on CBE account.<br>• 4-Stage Segregation of Duties logged (*Draft $\rightarrow$ Checked $\rightarrow$ Approved $\rightarrow$ Paid*).<br>• GL Move `BNK1/2026/00002` created and balanced. | **PASSED (Balanced)** |
| **3** | **Customer Invoice (15% VAT & FCR)** | `INV/2026/00002` | 115,000.00 | • 15% VAT (15,000 ETB) applied on 100,000 ETB sale.<br>• Fiscal Cash Register (FCR) MRC `ET-MOR-FCR-9821`, FS `0005432`, EJ `0034`.<br>• Dual date: `ኅዳር 21, 2019 ዓ.ም.` (`2019 EFY`). | **PASSED (Balanced)** |
| **4** | **Customer Credit Note (MOR Art. 24)** | `RINV/2026/00001` | 11,500.00 | • Legal reason: *Goods Returned (የተመለሱ እቃዎች)*.<br>• Original tax invoice linked to `INV/2026/00002`. | **PASSED (Balanced)** |
| **5** | **Cash Receipt Voucher (CRV)** | `CRV/2026/00003` | 40,000.00 | • Cash collection deposited into main cashier.<br>• 4-Stage approval completed.<br>• GL Move `CSH1/2026/00001` balanced. | **PASSED (Balanced)** |
| **6** | **Petty Cash Voucher (PCV)** | `PCV/2026/00002` | 2,500.00 | • Office refreshments and postage.<br>• GL Move `CSH1/2026/00002` balanced. | **PASSED (Balanced)** |

### 10.4 General Ledger Audit Summary

```
Document Name        | Type         |    Total Debit |   Total Credit | Balanced
---------------------------------------------------------------------------
BILL/2026/11/0001    | in_invoice   |      69,000.00 |      69,000.00 | ✓ YES
BNK1/2026/00002      | entry        |      67,800.00 |      67,800.00 | ✓ YES
INV/2026/00002       | out_invoice  |     115,000.00 |     115,000.00 | ✓ YES
RINV/2026/00001      | out_refund   |      11,500.00 |      11,500.00 | ✓ YES
CSH1/2026/00001      | entry        |      40,000.00 |      40,000.00 | ✓ YES
CSH1/2026/00002      | entry        |       2,500.00 |       2,500.00 | ✓ YES
---------------------------------------------------------------------------
Total Ledger Balance : 100% Equal Double-Entry Balancing Verified
```

---

## 11. Final 10-Day Deliverable Summary

All 10 Days of the Ethiopian Accounting Localization for Odoo 18.0 Community are 100% completed, tested, and verified:
- **`l10n_et_tax` (Days 1–4)**: Invariant 10-digit TIN validation, VAT/TOT tax rates, automated 2% WHT, sequential numbering, official MOR Withholding Tax Certificate QWeb PDF, Amharic amount-in-words, and MOR Article 24 credit note reasons.
- **`l10n_et_vouchers` (Days 5–7)**: CPV, CRV, BPV, PCV voucher models, 4-stage Segregation of Duties approval workflow, 4 security groups, double-entry General Ledger posting, and official bilingual voucher report with 4 signature blocks.
- **`l10n_et_calendar` (Days 8–9)**: Pure Python 13-month Ge'ez Calendar conversion engine, Pagume 5/6 leap year mechanics, GC/EC dual dating, and Ethiopian Fiscal Year (Hamle 1 – Sene 30) periods.
- **Enterprise Simulation & Audit (Day 10)**: Automated end-to-end verification script with 100% double-entry ledger balance and realistic Ethiopian business master and transactional data in the database.
