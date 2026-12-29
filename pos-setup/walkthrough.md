# Walkthrough — POS System Setup Kit (`pos-setup/`)

## Summary of Changes

Implemented the approved **Case A (`$195` adjusted capex, `$0/month` Loyverse Free)** POS setup kit under [`pos-setup/`](./) for **ភូមិគ្រឹះសាច់អាំងទឹកកាពិ រសជាតិដើម — សាខាបឹងត្របែក**, leaving all existing business plan files untouched:

| Deliverable | Purpose |
| :--- | :--- |
| [loyverse-items-import.csv](loyverse-items-import.csv) | Ready-to-upload **Loyverse Back Office CSV** containing **28 items** across 6 color-coded categories, Khmer names with `4,000៛` price cues (no embedded commas), clean `$0.25`-multiple USD pricing, **2 variant groups** (Mango Salad, Lemon/Passion Tea), tracked base SKUs (Coke, Water, `Cambodia`/`Hanuman`/`Ganzberg` cans), and **6 composite bundles** (`12`-can trays & `24`-can cases auto-deducting base can stock). |
| [loyverse-watchdog.gs](loyverse-watchdog.gs) | **`$0/month` Google Apps Script** powered by Loyverse's free REST API: **(1)** polls every 10 minutes (`15:00–01:00` UTC+7) and sends instant 🚨 Telegram alerts to the 4-Partner group on any `REFUND`, `CANCELLED` receipt, `total_discount > 0`, cash shift discrepancy, or drawer `Pay Out`; **(2)** runs daily at `00:15` (UTC+7) to archive receipts, line items, shifts, and daily summaries permanently into Google Sheets (solving the 31-day Free history limit) and posts the **5-metric nightly Telegram summary**. |
| [pos-setup-checklist-km.md](pos-setup-checklist-km.md) | Step-by-step Khmer + English deployment SOP: Day 1 carbon-book lock, counter Wi-Fi check & ACLEDA KHQR Telegram alert setup, Phnom Penh `$195` hardware shopping checklist (10" Android tablet + `LAN+BT` 80mm printer + matched `24V` RJ11 cash drawer + mandatory pre-payment Khmer Graphic Mode print test), Loyverse Back Office & single-printer setup, 15-minute `loyverse-watchdog.gs` install, 8-point acceptance test, **`2 Jan 2027` promo-cutoff checklist**, and outage fallback. |
| [daily-reconciliation-template.csv](daily-reconciliation-template.csv) | Google Sheets-ready reconciliation & P&L template with live formulas covering mixed **USD + KHR (`÷4,000`)** cash reconciliation, **ACLEDA Telegram vs. POS KHQR** variance, **spiked kitchen slips vs. POS `80k`/`50k` sets**, **beer can shrinkage**, and weekly **Food Cost %**. |
| [staff-quick-guide-km.md](staff-quick-guide-km.md) | Printable 1-page Khmer reference to laminate at the cashier counter and grill station (5-step Open Ticket flow, `"គ្មានក្រដាសកុម្ម៉ង់ = ផ្ទះបាយមិនអាំងសាច់"`, ACLEDA Telegram verification rule, shift open/close, outage carbon-book fallback, and `1 Jan 2027` promo end date). |

---

## Validation Results

All automated checks passed with zero errors:

- **`loyverse-items-import.csv` (Python validator):**
  - Valid UTF-8 with exact 21 Loyverse Back Office import headers across all 29 rows.
  - Zero commas or `$` symbols inside cell values; all SKUs unique (`≤40` chars, alphanumeric/hyphen); all Names `≤64` chars; all prices clean `$0.25` (`1,000៛`) multiples.
  - All 6 composite beer bundles leave `Cost` and stock columns blank (per Loyverse import rules), reference valid tracked (`Track stock = Y`) base can SKUs, and use exact `12` / `24` multipliers.
  - Both variant groups share `Handle` with inherited columns blank on secondary rows.
- **`daily-reconciliation-template.csv` (Python validator):**
  - Valid UTF-8 with consistent 36 columns across all rows; every formula column letter (`B`–`AH`) verified against its exact header.
- **`loyverse-watchdog.gs` (Node.js VM syntax + unit test):**
  - Clean JavaScript syntax verification plus unit assertions passing on [`buildDailySummary_`](loyverse-watchdog.gs#L384-L470), [`extractDiscountNames_`](loyverse-watchdog.gs#L604-L624), [`formatNumber_`](loyverse-watchdog.gs#L662-L664), [`escapeHtml_`](loyverse-watchdog.gs#L666-L671), and [`formatNightlyTelegramReport_`](loyverse-watchdog.gs#L509-L536) (verified refund/cancel/discount counts, net sales, ACLEDA USD/KHR split, composite 12/24 beer-can totals, and HTML-escaped Telegram formatting).
- **`git status`:** Confirmed only the new [`pos-setup/`](./) directory was added; zero existing project files were modified.

---

## Immediate On-Site Next Steps

1. Follow **Section 1** of [pos-setup-checklist-km.md](pos-setup-checklist-km.md) today (**29 Dec**): buy 2-ply numbered carbon books (`$5`), check counter Wi-Fi, create the shop Gmail + Loyverse Free account, and link **ACLEDA Bank** Joint KHQR Telegram alerts.
2. Follow **Section 2** tomorrow (**30 Dec**): buy the 10" Android tablet (`$80–$85`), install Loyverse POS, and test-print **`សាច់អាំងទឹកកាពិ ឈុតធំ 80 000៛`** (Graphic Mode) + `24V` cash drawer kick **in the shop before paying**.
3. Upload [loyverse-items-import.csv](loyverse-items-import.csv), paste [loyverse-watchdog.gs](loyverse-watchdog.gs) into Google Sheets, print & laminate [staff-quick-guide-km.md](staff-quick-guide-km.md), and run the **8-point acceptance test** before **31 Dec NYE** service.


---

## Update — Menu Photos & 12-SKU Beer List Imported (29 Dec 2026)

### Changes Made
- **[loyverse-items-import.csv](loyverse-items-import.csv):** Rebuilt from the two attached Khmer menu photos + the 12-SKU beer list — **80 data rows** (`55` unique POS tiles across **8 categories**, `25` secondary variant rows):
  - **Menu Photo 2 (`ឈុតសាច់អាំង`, `សាច់ថែម`, `ឈុតស៊ុប` — 7 rows):** `SET-S`/`SET-L`, `PLT-S`/`PLT-L`, `SUP-BEEF` (`$8.75`), `SUP-TMT` **`ស៊ុបប៉េងប៉ោះ`** (`$15.00` corrected spelling), `SUP-TRT` (`$20.00`).
  - **Menu Photo 1 (`ក្លែម សាច់ & បាយ`, `ក្លែម សមុទ្រ & ត្រី`, `ម្ហូបពិសេស` — 57 rows incl. `RIC-02`):** All **32 dishes** (24 dual-size `តូច 20 000៛ ($5.00) / ធំ 30 000៛ ($7.50)` + 8 fixed-price `40k / 50k / 80k` specialties), incl. confirmed spellings `មាន់ឆាង៉ាំង៉ូវ` and `អណ្តាតគោឆាអង្ក្រងកញ្ឆែត`.
  - **Beers (`ស្រាបៀរព្រិល` — 12 rows, `BR-*` SKUs):** Exact 6 bottles + 6 cans (`$0.90–$1.75`; `CAMBODI` fixed to `Cambodia`). Tracked individually (`Track stock = Y`, `Low stock = 24`, `Cost` blank until supplier invoices are entered).
  - **Soft Drinks (`ភេសជ្ជៈ` — 4 rows):** `DRK-COKE` (`$0.75`), `DRK-WTR` (`$0.50`), `DRK-TEA-LM`/`DRK-TEA-PS` (`$1.50`).
- **[pos-setup-checklist-km.md](pos-setup-checklist-km.md):** Updated receipt header phone numbers to **`088 55 66 626 / 097 344 11 44 / 016 639 388`**, updated the 8-category tile color guide + `Kitchen & Grill` printer group, and updated acceptance test SKU to `BR-CAMLC-1` plus long Khmer subscript print check.
- **[pos-setup-plan.md](pos-setup-plan.md):** Synced receipt header phones, `Kitchen & Grill` group, and 8-category / 80-row menu summary.

### Validation Results
- Python CSV validator passed cleanly: exact 21 Loyverse headers, UTF-8 without BOM, 80 data rows (81 lines), 55 unique items, 25 secondary variant rows with strictly empty inherited columns, zero commas/currency symbols in numeric cells, all KHR price cues match USD at `1 USD = 4,000 KHR`, all 12 `BR-*` SKUs configured properly, and `SET-L`/`SET-S`/`BR-*` compatibility preserved for [loyverse-watchdog.gs](loyverse-watchdog.gs).
- Zero `file:///` links detected in `pos-setup/*.md`.
