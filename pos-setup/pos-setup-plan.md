# Comprehensive POS System Setup Plan — ហាង «សាច់អាំង ទឹកកាពិ» (សាខាបឹងត្របែក)

## Goal Description

Deploy a reliable, **`$0/month`**, fraud-resistant **Loyverse POS** system for **ភូមិគ្រឹះសាច់អាំងទឹកកាពិ រសជាតិដើម — សាខាបឹងត្របែក** (Phnom Penh, St. 97 corner St. 498, Sangkat Beung Trabek), under **Case A (`$3,500` Phase 2)** with an **adjusted `$195` POS hardware budget** (up from `$110` in [improvement-plan-3-pillars-km.md](../brainstorm/improvement-plan-3-pillars-km.md#L99-L107) since no existing Android tablet is available, and still `$15` below the `$210` budget in [business-plan-v2-km.md](../brainstorm/business-plan-v2-km.md#L200)).

The setup replaces manual order-taking (8–15% revenue/stock leakage — `~$1,000–$2,000/month`) using a dedicated 10" Android tablet + stand, a single dual-interface (`LAN + Bluetooth`) 80mm auto-cut thermal printer serving both guest receipts and kitchen slips, a matched RJ11 cash drawer, **ACLEDA Joint-Account KHQR Telegram alerts**, and a **`$0/month` Google Apps Script Watchdog + Permanent Archiver** powered by Loyverse's free REST API.

> [!IMPORTANT]
> **Locked Decisions (from your review):**
> - **Budget Tier:** **Case A (`$3,500` Phase 2) — POS adjusted to `$195` max (`$185–$195`)** to purchase a dedicated 10" Android tablet (`$80–$85`). Funded by shifting `+$85` from Case A Working Capital (`$770` → `$685`), leaving **`$2,000` Jan 2027 Rent** and **`$500` Emergency Reserve** 100% untouched.
> - **Software Subscription:** **Option A — Strict `$0/month` forever** (Loyverse Free + `$0` workarounds below).
> - **Currency & Exchange Rate:** Primary **`USD ($)`**, fixed **`1 USD = 4,000 KHR`**, KHR prices embedded in item names, rate printed in receipt footer.
> - **Tables & Scope:** `Table 1`–`Table 20` + `Takeaway/Telegram` (`KTV 1–2` deferred to Phase 2).
> - **Kitchen Flow:** **No KDS device** — single 80mm counter printer prints both **Kitchen Order Slips** and **Guest Bills/Receipts**.
> - **Bank & Address:** **ACLEDA Bank** Joint Company Account KHQR | Official Sangkat: **`សង្កាត់បឹងត្របែក` (Beung Trabek)**.
> - **Network Check Needed:** Confirm on Day 1 whether a Wi-Fi router exists at the cashier counter (mitigated by buying a **LAN + Bluetooth combo** printer).
> - **Hard Promo Cutoff:** Opening `20% OFF + 2 free Cokes` **must end `1 Jan 2027`**; full pricing starts `2 Jan 2027`.

---

## `$0/Month` Workarounds for Loyverse Free Limits

Because we are staying strictly on **`$0/month`**, this plan solves Loyverse Free's two paid-addon gates using **Loyverse's Free REST API** (`api.loyverse.com/v1.0` — Personal Access Tokens are included free) + a free **Google Apps Script** hosted inside your Google Sheet (zero server cost, zero monthly fees):

> [!IMPORTANT]
> **Workaround 1 — Replacing Paid PIN Locks (`$25/mo` Employee Management) at `$0/month`**
> Since Loyverse Free does not provide per-employee PIN locks on voids, refunds, or discounts, we replace *prevention-by-PIN* with **real-time owner visibility + physical slip locking**:
> 1. **10-Minute Telegram Fraud Watchdog (`$0/mo` Google Apps Script):** Polls `GET /v1.0/receipts` every 10 minutes (`16:00–00:30`) and immediately posts a **🚨 RED ALERT** to the **4-Partner Telegram Group** whenever ANY receipt contains:
>    - `receipt_type === "REFUND"` (any refund issued)
>    - `cancelled_at !== null` (any receipt cancelled)
>    - `total_discount > 0` (any discount applied — shows discount name, amount & items!)
>    - On shift close (`GET /v1.0/shifts`): alerts immediately on any `cash_difference !== 0` or `pay_out` (cash taken from drawer).
>    *(Note: We use scheduled polling rather than Loyverse webhooks because Google Apps Script web endpoints return HTTP `302` redirects, which Loyverse webhooks reject.)*
> 2. **No Blank / Open Discounts Configured:** Only pre-named fixed discounts exist in Loyverse (zero open `%` or open `$` buttons). `Opening 20% OFF` is **deleted** on the morning of `2 Jan 2027`.
> 3. **Physical Kitchen-Slip Lock (`"No Printed Slip = No Grill"`):** Because a cashier on Free tier *could* delete an unsaved/open ticket before payment, the single counter printer auto-prints a kitchen order slip upon saving to `Table X`. The Head Chef refuses to grill without that printed slip and spikes every slip on a metal order pin. At `23:30`, total spiked kitchen slips (`80k` / `50k` sets) + physical beer can counts (`±1–2` max) must match closed POS receipts!
> 4. **Owner-Only Back Office + Staff Deterrence:** Only the Managing Partner holds the Loyverse Back Office password. Brief all staff on Day 1: *"Every refund, discount, and drawer payout pings all 4 owners on Telegram automatically."*
>
> *Why not switch to another `$0/mo` POS?* True `$0/mo` alternatives either lack Cambodia support (Square), lock out inventory/accounting once you add a second module (Odoo One-App-Free), or require `$100/yr` without proven F&B open-ticket/composite-stock workflows (Anajak). Loyverse Free + Apps Script Watchdog is the strongest `$0/mo` F&B stack.

> [!IMPORTANT]
> **Workaround 2 — Beating the 31-Day Sales History Limit (`$7/mo` Unlimited History) at `$0/month`**
> 1. **Automated Nightly Archive (Primary — `$0/mo`):** The same **Google Apps Script** runs automatically every night at **`00:15` (UTC+7)** and appends all closed receipts, line items (with SKU/cost/qty), and shift totals permanently into your **Google Sheets Master Archive & P&L** (`Receipts_Archive`, `Line_Items_Archive`, `Shifts_Archive`) — giving you **unlimited multi-year history**, automatic **weekly Food Cost %**, and an automated **5-metric nightly Telegram summary** to all 4 partners.
> 2. **Zero-Code Manual Backup (Fallback):** If you want to defer setting up the script until Week 2, simply spend **3 minutes every Sunday** exporting `Sales by Item`, `Receipts`, and `Shifts` CSVs from Loyverse Back Office into the same Google Sheet.

> [!CAUTION]
> **Khmer Thermal Receipt Printing Gotcha**
> Cheap ESC/POS thermal printers garble **Khmer Unicode** in Text Mode. In Loyverse Android App (`Settings → Printers → Advanced`), **Text Mode MUST remain OFF (use Graphic/Image Mode)** so Khmer item names and the black-and-white logo print crisply. Always test-print `សាច់អាំងទឹកកាពិ ឈុតធំ 80,000៛` **at the shop in Phnom Penh before paying**.

---

## Remaining Confirmation Before Generating `pos-setup/` Kit

Everything is now locked except two quick menu details for `loyverse-items-import.csv` (all proposed defaults below are clean `$0.25` = `1,000៛` multiples so you never deal with awkward KHR change):

1. **Exact Beer Brands Stocked:** Which snow-beer brands do you currently stock (e.g., `Cambodia`, `Hanuman`, `Ganzberg`, `Angkor`, `Tiger`) so I create the exact single-can + 12-can tray + 24-can case composite SKUs?
2. **Menu Price Defaults Check:** Are the exact single prices in the menu table below OK as-is (e.g., Grilled Squid `$7.50 / 30,000៛`, Beef Tongue `$7.50 / 30,000៛`, Chicken Feet `$5.50 / 22,000៛`, Mango Salad `$5.00 / 20,000៛`, Sour Beef Soup `$7.00 / 28,000៛`, Fried Rice `$3.50 / 14,000៛`, Beer Tray `$12.50 / 50,000៛`, Coke `$0.75 / 3,000៛`, Water `$0.50 / 2,000៛`, Lemon Tea/Passion `$1.50 / 6,000៛`), or would you like any specific price adjusted?

*(If you say **"Looks good, proceed"** and list your beer brands, I will generate the entire `pos-setup/` kit immediately!)*

---

## System Architecture & Workflow (Case A — Single Printer, No KDS)

```mermaid
flowchart LR
    subgraph Floor["FOH — Cashier Counter ($195 Hardware)"]
        W["Waiter (takes table order)"] --> POS["Dedicated 10 in Android Tablet ($80-$85, Loyverse POS Free)"]
        POS -->|"Bluetooth (or LAN if router exists)"| PR["Single 80mm Auto-Cut Printer (LAN+BT, Graphic Mode)"]
        PR -->|"RJ11 24V kick (Cash only)"| CD["Cash Drawer (24V matched)"]
        KHQR["ACLEDA Joint KHQR Standee (USD + KHR)"]
    end

    subgraph Kitchen["BOH — Grill & Kitchen (No KDS)"]
        KP["Auto-Printed 80mm Kitchen Slip -> Spiked on Metal Pin"]
    end

    subgraph Cloud["$0/mo Cloud, Oversight & Permanent Archive"]
        LBO["Loyverse Cloud + Dashboard App (4 Partners)"]
        GAS["Google Apps Script ($0/mo): 10-Min Watchdog + 00:15 Archiver"]
        GS["Google Sheets Master Archive & P&L (Unlimited History)"]
        TG["4-Partner Telegram Group (ACLEDA KHQR + 🚨 Alerts + Nightly Report)"]
    end

    PR -->|"Auto-prints on Open Ticket Save"| KP
    POS -->|"Wi-Fi or 4G SIM (offline-safe)"| LBO
    LBO -->|"Free REST API (GET receipts & shifts)"| GAS
    GAS --> GS
    GAS -->|"🚨 Refunds / Discounts / Voids + 00:15 Summary"| TG
    KHQR -->|"ACLEDA Merchant Telegram Alert"| TG
```

### Order-to-Cash Flow (`Single Printer` + `"No Printed Slip = No Grill"`)

```mermaid
sequenceDiagram
    actor Guest
    actor Waiter
    actor Cashier
    participant POS as Loyverse POS + 80mm Printer
    participant K as Grill / Kitchen
    participant Bank as ACLEDA KHQR + Telegram

    Guest->>Waiter: Orders BBQ set + spice level + snow beer
    Waiter->>Cashier: Calls order + Table # (1–20)
    Cashier->>POS: Enters items + spice modifier -> Save (Table X)
    POS-->>K: Single printer auto-prints 80mm Kitchen Slip (NO drawer kick!)
    Note over K: Rule: No Printed Slip = No Grill! Chef spikes every slip on metal pin.
    K-->>Guest: Serves snow beer (<=3m) & BBQ set (<=12-15m)
    Note over Cashier,POS: Adding more beer later -> open Table X, add beer, Save -> prints ONLY new items!
    Guest->>Cashier: Requests bill
    Cashier->>POS: Opens Table X -> Print Bill (80mm pre-check, shows USD + 1$=4,000៛ footer)
    alt Pays ACLEDA KHQR (USD or KHR)
        Guest->>Bank: Scans ACLEDA Joint KHQR (single USD/KHR code)
        Bank-->>Cashier: Instant ACLEDA Telegram Group alert / voice alert
        Note over Cashier: NEVER trust customer screenshot alone!
        Cashier->>POS: Closes ticket as KHQR - ACLEDA (USD or KHR) (drawer stays CLOSED)
    else Pays Cash (USD / KHR / Mixed)
        Guest->>Cashier: Hands cash
        Cashier->>POS: Closes ticket as Cash (or Cash KHR) -> RJ11 auto-opens drawer
        Cashier->>Guest: Prints 80mm receipt + gives change
    end
```

---

## Hardware, Network & Procurement Plan (Case A — Adjusted to `$195` Cap)

### 1. Adjusted Case A Hardware Bill of Materials

| Item | Specification & Compatibility Checks | Qty | Target Cost |
| :--- | :--- | :---: | :---: |
| **Dedicated POS Tablet + Stand** | **10"+ Android Tablet** (new/clean secondhand in Phnom Penh — e.g., Lenovo Tab M10, Samsung Galaxy Tab A8/A9, Honor Pad X8a, or Redmi Pad SE; **Android 10+**, **4GB RAM**, 32GB+ storage, Wi-Fi + optional LTE SIM slot) + weighted metal table stand (`$5`) | 1 set | **`$80–$85`** |
| **80mm Thermal Printer** | **Combo `USB + LAN + Bluetooth`** (e.g., Xprinter XP-N160II / XP-Q200 / R80A combo), **Auto-cut**, Epson **ESC/POS**, **24V RJ11** port. *Why combo?* Works immediately via **Bluetooth** if no router is at the counter, and switches seamlessly to **LAN** if/when a router is present! | 1 | **`$55–$60`** |
| **Cash Drawer** | Metal 4–5 bill / 5–8 coin tray, key lock, **24V RJ11 cable** *(voltage MUST match printer — 24V standard; never mismatch 12V/24V!)* | 1 | **`$35–$40`** |
| **Consumables & Backup** | `15–20 rolls` 80mm × 80mm thermal paper (`$8–$10`) + **2-ply pre-numbered carbon order books** (`0001+`, `$5`) for power outages | 1 set | **`$10–$15`** |
| **Software & Automation** | **Loyverse POS Free** + **Loyverse Dashboard** (4 partner phones) + **Google Sheets / Apps Script Watchdog** | 1 | **`$0/mo`** |
| **Total Adjusted Case A POS** | **Still `$15` below the `$210` v2 budget; saves `$310` vs. the `$505` Anajak quote!** | — | **`$185–$195`** |

### 2. Case A (`$3,500`) Phase 2 Cash Reallocation Impact

| Phase 2 Line Item (Case A: `$3,500`) | Original Case A | **Adjusted Case A** | Notes |
| :--- | :---: | :---: | :--- |
| 1. Ring-Fenced Jan 2027 Rent | `$2,000` | **`$2,000`** | **Untouched** (locked in ACLEDA Joint Account) |
| 2. POS Hardware (Tablet + Printer + Drawer + Paper) | `$110` | **`$195`** (`+$85`) | Covers dedicated 10" Android tablet + stand |
| 3. Digital Marketing (30 Days) | `$120` | **`$120`** | Untouched (`$105` Ads + `$15` QR Table Tents) |
| 4. Urgent Repairs | `$0` | **`$0`** | Untouched |
| 5. Working Capital (Meat/Beer Stock & Payroll Top-up) | `$770` | **`$685`** (`-$85`) | Absorbs `+$85` tablet purchase; offset by preventing `$1,000+/mo` manual leakage |
| 6. Emergency Reserve (`≥75%` vote to touch) | `$500` | **`$500`** | **Untouched** |
| **Total Phase 2 Case A** | **`$3,500`** | **`$3,500`** | **100% Balanced** |

> [!TIP]
> **Phnom Penh Shop Pre-Purchase Checklist (Buy Tablet First, Then Test Printer BEFORE Paying!):**
> 1. Buy the 10" Android tablet first (verify Google Play Store works, battery charges cleanly, touchscreen has no dead zones) and install **Loyverse POS** right away. *(Tip: If no Wi-Fi router exists at your shop counter, buying a **4G/LTE SIM-enabled** used tablet saves needing a separate hotspot!)*
> 2. Bring that tablet to the POS hardware shop and pair the printer (`Settings → Printers → Other model`, `80mm`, **Text Mode = OFF / Graphic Mode**).
> 3. Print a test receipt with real Khmer text: **`សាច់អាំងទឹកកាពិ ឈុតធំ 80,000៛`**. Confirm sharp Khmer vowels/subscripts and clean auto-cut.
> 4. Plug in the RJ11 cash drawer, run a `$1` Cash test sale, and confirm the drawer pops open reliably.

### 3. Day 1 Counter Network & Power Check (Since Router Status Is `"Not sure"`)
- **If a Wi-Fi router IS near the counter:** Connect the printer via Ethernet cable + set a **Static IP / DHCP Reservation** (e.g., `192.168.1.200`) on the router; connect the tablet to Wi-Fi.
- **If NO Wi-Fi router is at the counter yet:** Connect the printer via **Bluetooth** to the tablet, and keep the tablet online using a cheap Cambodian **4G data SIM (`~$1–$3/mo` Smart/Cellcard/Metfone)** or hotspot. *(Loyverse continues ringing sales **offline** if internet drops and auto-syncs when reconnected.)*
- **Tablet Security & Power:** Keep tablet continuously plugged in on its weighted stand; enable Android **Screen Pinning** so staff stay inside Loyverse; disable battery optimization for Loyverse POS; keep printer away from grill smoke and oil splatter.

---

## Loyverse Free Configuration Specification

### 1. Account, Store & Receipt Settings (`Back Office`)
- **Account Owner Email:** Dedicated **company Gmail** (e.g., `sachangteukkapi.btb@gmail.com`) with 2FA held by Managing Partner (`លោក ឡឹក សុភក្ត្រា`).
- **Back Office Language:** `English` | **POS App Language:** `Khmer (ភាសាខ្មែរ)` *(native in Loyverse Android!)* | **Receipt Language:** `Khmer`.
- **Primary Currency:** **`USD ($)`** *(sign out and back into POS app after setting!)*.
- **Receipt Logo:** High-contrast black-and-white PNG (`≤384px` wide).
- **Receipt Header (Verified Sangkat Beung Trabek):**
  ```text
  ភូមិគ្រឹះសាច់អាំងទឹកកាពិ រសជាតិដើម
  សាខាបឹងត្របែក (ភូមិគ្រឹះអង្គរ)
  ផ្លូវ ៩៧ កែង ៤៩៨, សង្កាត់បឹងត្របែក
  ខណ្ឌចំការមន, រាជធានីភ្នំពេញ
  Tel/Telegram: 088 55 666 26 / 097 344 14 44
  ```
- **Receipt Footer (`1 USD = 4,000 KHR`):**
  ```text
  អត្រាប្តូរប្រាក់៖ 1 USD = 4,000 KHR
  សូមពិនិត្យវិក្កយបត្រមុនចេញ!
  Follow FB/TikTok & Review Google 5⭐
  អរគុណដែលបានមកគាំទ្រ! (បើក 16:00–23:30)
  ```
- **Taxes:** Tax-inclusive pricing (`0%` separate receipt tax line) until VAT registration status is confirmed with external tax advisor.

### 2. Feature Toggles & Single-Printer Routing (`Settings → Features`)
- **Shifts:** `ON` (mandatory Opening Float, `Pay Out` logging, Closing cash count)
- **Open Tickets:** `ON` + **Use Predefined Tickets:** `ON` (`Table 1`–`Table 20`, `Takeaway/Telegram`)
- **Kitchen Printers:** `ON` -> Create Printer Group **`Kitchen & Grill`** containing `ឈុតសាច់អាំង`, `សាច់ថែម`, `ម្ហូបអាំង & ក្លែម`, `ស៊ុប & បាយ`.
- **Single-Printer App Setting (`POS App → Settings → Printers`):**
  - Enable **BOTH** `Print receipts and bills = ON` AND `Print orders = ON` (select `Kitchen & Grill` group).
  - *Verified Loyverse behavior:* When one printer has both toggles ON, Loyverse prints kitchen order slips whenever an Open Ticket is saved/updated, prints bills/receipts at checkout, and keeps the **RJ11 port strictly for Cash Drawer kicks** (drawer opens *only* on Cash sales/refunds/shift open-close/pay-outs — never on kitchen slips or KHQR!).
- **Dining Options:** `ON` (`Dine-in`, `Takeaway`, `Delivery App`)
- **Low Stock Notifications:** `ON` (for snow beer cans, Coke, water)
- **Time Clock / KDS / CDS / Loyalty:** `OFF` in Phase 1.

### 3. Menu Catalog, Composite Inventory & Color-Coded Grid (`1 USD = 4,000 KHR`)
All prices below are clean multiples of `$0.25` (`1,000៛`) for frictionless USD/KHR cash handling:

| Category (POS Color) | SKU | Item Name (Khmer + KHR cue) | Price (USD) | KHR Equiv. | Est. COGS | Stock / Routing |
| :--- | :--- | :--- | :---: | :---: | :---: | :--- |
| **ឈុតសាច់អាំង** (Red) | `SET-S` | ឈុតតូច 50,000៛ | `$12.50` | `50,000៛` | `$5.50` | Kitchen Slip |
| **ឈុតសាច់អាំង** (Red) | `SET-L` | ឈុតធំ 80,000៛ (Signature) | `$20.00` | `80,000៛` | `$8.00` | Kitchen Slip |
| **ឈុតសាច់អាំង** (Red) | `SET-F` | ឈុតគ្រួសារ 140,000៛ | `$35.00` | `140,000៛` | `$14.70` | Kitchen Slip |
| **សាច់ថែម** (Orange) | `PLT-S` | សាច់ថែម ចានតូច 12,000៛ | `$3.00` | `12,000៛` | `$1.20` | Kitchen Slip |
| **សាច់ថែម** (Orange) | `PLT-L` | សាច់ថែម ចានធំ 20,000៛ | `$5.00` | `20,000៛` | `$2.00` | Kitchen Slip |
| **ម្ហូបអាំង & ក្លែម** (Yellow) | `GRL-01` | មឹកអាំងទឹកត្រីកោះកុង 30,000៛ | `$7.50` | `30,000៛` | `$3.15` | Kitchen Slip |
| **ម្ហូបអាំង & ក្លែម** (Yellow) | `GRL-02` | អណ្តាតគោបំពងល្ង 30,000៛ | `$7.50` | `30,000៛` | `$2.85` | Kitchen Slip |
| **ម្ហូបអាំង & ក្លែម** (Yellow) | `GRL-03` | ជើងមាន់បំពងខ្ទឹមស 22,000៛ | `$5.50` | `22,000៛` | `$1.76` | Kitchen Slip |
| **ម្ហូបអាំង & ក្លែម** (Yellow) | `GRL-04` | ញាំស្វាយ 20,000៛ *(សាច់គោ / ត្រីឆ្អើរ)* | `$5.00` | `20,000៛` | `$1.65` | Kitchen Slip |
| **ម្ហូបអាំង & ក្លែម** (Yellow) | `GRL-05` | ពោតលីងពងទាប្រៃ 16,000៛ | `$4.00` | `16,000៛` | `$1.30` | Kitchen Slip |
| **ម្ហូបអាំង & ក្លែម** (Yellow) | `GRL-06` | សាច់គោងៀត 24,000៛ | `$6.00` | `24,000៛` | `$2.10` | Kitchen Slip |
| **ស៊ុប & បាយ** (Green) | `SUP-01` | ស្ងោរជ្រក់សាច់គោ 28,000៛ | `$7.00` | `28,000៛` | `$2.30` | Kitchen Slip |
| **ស៊ុប & បាយ** (Green) | `RIC-01` | បាយឆាពងទា 14,000៛ | `$3.50` | `14,000៛` | `$1.10` | Kitchen Slip |
| **ស៊ុប & បាយ** (Green) | `RIC-02` | បាយស 4,000៛ | `$1.00` | `4,000៛` | `$0.30` | Kitchen Slip |
| **ស្រាបៀរព្រិល** (Blue) | `BR-[X]-1` | ស្រាបៀរព្រិល [Brand] ១ កំប៉ុង 5,000៛ | `$1.25` | `5,000៛` | `$0.58` | **Track Stock (cans)** |
| **ស្រាបៀរព្រិល** (Blue) | `BR-[X]-12` | ស្រាបៀរព្រិល [Brand] ១ ថាស (12) 50,000៛ | `$12.50` | `50,000៛` | `$6.96` | **Composite: 12× `BR-[X]-1`** |
| **ស្រាបៀរព្រិល** (Blue) | `BR-[X]-24` | ស្រាបៀរព្រិល [Brand] ១ កេស (24) 96,000៛ | `$24.00` | `96,000៛` | `$13.92` | **Composite: 24× `BR-[X]-1`** |
| **ភេសជ្ជៈ** (Purple) | `DRK-COKE` | កូកា / ទឹកក្រូច 3,000៛ | `$0.75` | `3,000៛` | `$0.30` | **Track Stock (cans)** |
| **ភេសជ្ជៈ** (Purple) | `DRK-WTR` | ទឹកសុទ្ធ 2,000៛ | `$0.50` | `2,000៛` | `$0.25` | **Track Stock (bottles)** |
| **ភេសជ្ជៈ** (Purple) | `DRK-TEA` | តែក្រូចឆ្មារ / Passion 6,000៛ | `$1.50` | `6,000៛` | `$0.38` | Counter/Bar |

### 4. Modifiers, Fixed Discounts & ACLEDA Payment Types
- **Modifiers:**
  - `កម្រិតហឹរទឹកកាពិ` → `ហឹរធម្មតា` / `ហឹរខ្លាំង` / `អត់ហឹរ`
  - `កម្រិតឆ្អិន` → `ឆ្អិនល្មម` / `ឆ្អិនល្អ`
  - `ភេសជ្ជៈ` → `ដាក់ទឹកកក` / `អត់ទឹកកក` / `ត្រជាក់ព្រិល`
- **Discounts (Named Only — Zero Open/Blank Discounts!):**
  - `Opening 20% OFF` *(Active until `1 Jan 2027` → **DELETE on morning of `2 Jan 2027`**)*
  - `Opening Free 2 Cokes` *(100% item discount — **DELETE `2 Jan 2027`**)*
  - `Value-Add Promo (80k Set)` *(Enable `2 Jan 2027` — e.g., free chicken feet/drink)*
  - `Office Card 10% OFF` / `Google Review 5-Star Gift` / `KOL & Partner Comp` *(every usage triggers the 10-min Telegram Watchdog alert!)*
- **Payment Types (`Settings → Payment types`):**
  1. `Cash` *(default — USD cash, auto-opens RJ11 drawer)*
  2. `Cash KHR` *(custom — KHR bills converted at `÷4,000` in nightly Google Sheet)*
  3. `KHQR - ACLEDA (USD)` *(custom — drawer stays closed)*
  4. `KHQR - ACLEDA (KHR)` *(custom — drawer stays closed)*
  5. `Delivery App` *(enable Week 3–4 for GrabFood / foodpanda)*

### 5. ACLEDA Bank Joint KHQR + Instant Alerts (`$0`)
- Display **only** the **4-Partner Joint ACLEDA Company KHQR** (supports **both USD & KHR** via ACLEDA Super App / Bakong across all Cambodian banks). **Zero personal staff/partner KHQRs allowed.**
- **Activate ACLEDA Telegram Payment Alert:** On Day 1, contact your ACLEDA branch (or ACLEDA 24/7 hotline `023 994 444` / `015 999 233`) to bind **ACLEDA Merchant Telegram Notification** to your **4-Partner + Cashier Telegram Group** (and optionally enable **ACLEDA Super App Voice Alert** at the counter).
- **Anti-fraud rule:** Cashier verifies the **ACLEDA Telegram Group alert** (exact amount + currency + timestamp) — *never* a customer's phone screenshot alone!

---

## Daily SOP & Anti-Leakage Controls

| Time Window | Owner | Exact POS & `$0` Control Action |
| :--- | :--- | :--- |
| **`13:00–15:30`** | Head Chef / Partner | Receive beef/squid/beer; log market receipts in Google Sheet; update Loyverse `In Stock` for newly delivered beer/drinks; portion beef (`300g`/`500g` FIFO). |
| **`15:30–16:00`** | Cashier / Managing Partner | Power on POS Android tablet + 80mm printer; verify `-2°C` to `-4°C` snow beer chiller; run 1 test print; **Open Shift** with counted opening float (e.g., `$50` USD + `200,000៛` KHR = `$100`). |
| **`16:00–23:30`** | Whole Team | **100% Open Ticket first -> hand 80mm Kitchen Slip to grill** (`"No Printed Slip = No Grill"`). Chef spikes all slips on metal pin. Log petty cash buys via Loyverse **`Pay Out`** with paper receipt. Verify **ACLEDA Telegram alert** before closing KHQR tickets. **Watchdog script** pings 4-Partner Telegram within 10 min on any refund/cancel/discount! |
| **`23:30–24:00`** | Cashier + Managing Partner | **Close Shift** in Loyverse. Count physical **USD + KHR/4,000**, match **ACLEDA Telegram total** vs. Loyverse KHQR totals, count **spiked kitchen slips** vs. POS sets sold, and count physical **beer cans (`±1–2 max`)** & **beef portions**. |
| **`00:15` (Auto)** | Google Apps Script | Automatically pulls day's receipts/line items/shifts from Loyverse Free API into permanent **Google Sheets Archive & P&L** and posts the **5-metric nightly summary + anomaly log** to the 4-Partner Telegram Group! |
| **Every Sunday** | Managing Partner (`លោក ឡឹក សុភក្ត្រា`) | Verify Google Sheet Archive synced cleanly (fallback: 3-min manual CSV export) and review weekly **Food Cost %** (`target ≤48–52%`). |

---

## 7-Day Rollout Schedule (`29 Dec 2026 – 4 Jan 2027`)

| Day | Milestone | Owner | Cost |
| :--- | :--- | :--- | :---: |
| **Day 1 (29 Dec)** | Buy 2-ply numbered carbon books (`0001+`) + enforce `"No Slip = No Grill"` tonight; **check if Wi-Fi router exists at counter**; create company Gmail + Loyverse Free account; contact **ACLEDA Bank** to link Joint KHQR Telegram Alert Group. | Managing Partner / 4 Partners | `$5` |
| **Day 2 (30 Dec)** | Buy **10" Android tablet + stand (`$80–$85`)**, install Loyverse POS, then buy **80mm `LAN+BT` ESC/POS printer (`$55–$60`) + 24V RJ11 cash drawer (`$35–$40`) + thermal paper (`$8–$10`)** (**run Khmer test-print in shop before paying!**); import CSV menu; configure Open Tickets (`Table 1–20`), single-printer `Print orders + receipts`, Modifiers, ACLEDA payment types & Beung Trabek header. | Managing Partner | `$180–$190` |
| **Day 3 (31 Dec — NYE)** | Wire counter hardware (LAN Static IP or Bluetooth + 4G SIM); deploy **`loyverse-watchdog.gs`** in Google Sheets (`15 min`); run **10-case acceptance test**; train staff with 1-page Khmer guide; **Go-Live for New Year's Eve!** | Whole Team | `$0` |
| **Day 4 (1 Jan)** | Final day of `Opening 20% OFF + 2 free Cokes`; verify automated `00:15` Google Sheet archive + Telegram summary from NYE peak. | Whole Team | `$0` |
| **Day 5 (2 Jan)** | **CRITICAL:** Delete `Opening 20% OFF` & `Free 2 Cokes` at `15:30` before opening; switch to full pricing + `Value-Add Promo`; test 1 receipt to confirm full price. | Managing Partner | `$0` |
| **Day 6–7 (3–4 Jan)** | First Sunday review: verify Google Sheets permanent archive + Watchdog alerts, check Week 1 Food Cost %, cash/ACLEDA variance, and beer/beef shrinkage. | All 4 Partners | `$0` |

---

## Proposed Repository Deliverables (Upon Your Approval)

Once approved, I will create the ready-to-deploy POS setup kit under [`pos-setup/`]() (leaving all existing business plan files untouched):

---

### Component 1: Ready-to-Import Loyverse Catalog
#### [NEW] `pos-setup/loyverse-items-import.csv`
- Strictly formatted to **Loyverse Back Office CSV Import** rules (UTF-8, numeric prices/costs without `$`, `.` decimal separator, no stray commas).
- All Phase 1 items with Khmer names + `4,000៛` price cues, variants, tracked base beer/drink SKUs, and **composite 12-can tray / 24-can case SKUs**.

---

### Component 2: `$0/Month` Loyverse Watchdog & Permanent Archiver Script
#### [NEW] `pos-setup/loyverse-watchdog.gs`
- Ready-to-paste **Google Apps Script** (runs inside your Google Sheet at `$0/month` using Loyverse's free Personal Access Token):
  - **10-Minute Fraud Watchdog (`16:00–00:30`):** Sends instant Telegram alerts to the 4-Partner group on any `REFUND`, `cancelled_at` receipt, `total_discount > 0`, cash shift discrepancy, or drawer `Pay Out`.
  - **Nightly `00:15` Archiver:** Permanently stores every receipt, line item, and shift summary into Google Sheets (completely eliminating Loyverse Free's 31-day limit) and posts the **5-metric nightly Telegram summary**.

---

### Component 3: Step-by-Step Khmer + English Setup SOP
#### [NEW] `pos-setup/pos-setup-checklist-km.md`
- Complete field-by-field setup guide: Day 1 emergency carbon-book + Wi-Fi check + ACLEDA Telegram alert setup, Phnom Penh `$195` hardware buying checklist (10" Android tablet + LAN+BT printer + 24V match + Khmer test print), Loyverse Back Office & single-printer setup, 15-minute `loyverse-watchdog.gs` deployment steps, `2 Jan 2027` promo-cutoff checklist, and power/internet outage fallback.

---

### Component 4: Nightly Reconciliation, Stock Shrinkage & P&L Template
#### [NEW] `pos-setup/daily-reconciliation-template.csv`
- Google Sheets-ready reconciliation layout covering: mixed **USD + KHR (`÷4,000`)** cash count, **ACLEDA Telegram vs. POS KHQR** check, **spiked kitchen slips vs. POS BBQ sets**, **beer can & beef portion shrinkage**, weekly **Food Cost %**, and manual Sunday CSV archive fallback tabs.

---

### Component 5: Printable 1-Page Khmer Staff Quick Guide
#### [NEW] `pos-setup/staff-quick-guide-km.md`
- High-contrast 1-page laminated reference for the counter and grill station: 5-step Open Ticket flow, single-printer kitchen slip handoff (`"គ្មានក្រដាសកុម្ម៉ង់ = ផ្ទះបាយមិនអាំងសាច់"`), ACLEDA Telegram verification rule, and outage carbon-book fallback.

---

## Verification Plan

### Automated Verification (After Generating Deliverables)
Run a Python validation script to verify:
- `pos-setup/loyverse-items-import.csv` passes strict UTF-8, Loyverse header schema, unique SKU (`≤40` chars), clean `$0.25`-multiple pricing, and valid composite child SKU/quantity (`12`/`24`) checks.
- `pos-setup/loyverse-watchdog.gs` passes JavaScript syntax verification (`node --check` or parser check) and covers pagination (`cursor`), deduplication (so receipts aren't double-archived or double-alerted), UTC+7 Cambodia timezone handling, and Telegram API formatting.
- All prices, margins, and `$195` adjusted Case A budget figures reconcile with [business-plan-v2-km.md](../brainstorm/business-plan-v2-km.md) and [improvement-plan-3-pillars-km.md](../brainstorm/improvement-plan-3-pillars-km.md).

### Manual On-Site Acceptance Test (Before Go-Live)
1. **Khmer + Logo Graphic Print:** Print `ឈុតធំ 80,000៛` + `ហឹរខ្លាំង` — verify crisp Khmer shaping & B&W logo (`Text Mode = OFF`).
2. **Single-Printer Kitchen Slip vs. Cash Drawer Test:** Save an Open Ticket to `Table 1` -> verify **Kitchen Slip prints** and **cash drawer stays CLOSED**; add `1 ថាស ស្រាបៀរព្រិល` & Save -> verify **only the new beer slip prints**.
3. **Bill & Cash Drawer Kick:** Tap `Print Bill` (confirm `1 USD = 4,000 KHR` footer & `សង្កាត់បឹងត្របែក` header), then close as `Cash` -> printer auto-cuts and RJ11 drawer opens.
4. **Composite Beer Deduction:** Sell `1 ថាស (12)` + `1 កំប៉ុង` -> verify Back Office stock drops by **`13` cans**.
5. **ACLEDA KHQR Live Test:** Scan **`$0.01` / `100៛`** to ACLEDA Joint KHQR -> confirm alert hits Telegram Group, close as `KHQR - ACLEDA`, confirm drawer stays **CLOSED**.
6. **Watchdog & Archiver Live Test:** Issue 1 test `Opening 20% OFF` receipt + 1 test refund -> trigger `loyverse-watchdog.gs` -> verify **🚨 RED ALERT** arrives in 4-Partner Telegram Group and receipts appear in `Receipts_Archive` tab in Google Sheets!
7. **Offline Resilience:** Toggle tablet Wi-Fi/data OFF, ring 1 test sale, toggle back ON -> confirm sync to Loyverse Dashboard.
8. **Shift Close & Clean Reset:** Close test shift, verify `Pay Out` (`$5` test) + cash difference appear in alert, cancel/clean test data, reset real shelf beer counts, and `Open Shift` with real float before `16:00` service.
