# Comprehensive SWOT & TOWS Analysis — Sach Ang Teuk Kapi (Strictly Analytical Edition)

> **Brand Name:** Phum Kreuh Sach Ang Teuk Kapi — Original Taste (Boeung Trabek Branch)  
> **Location:** Phum Kreuh Angkor Restaurant — St. 97 corner St. 498, Sangkat Boeung Trabek, Khan Chamkar Mon, Phnom Penh ([Google Maps](https://maps.app.goo.gl/gHKCq1nkj4Ew1cpcA)) | **Tel/Telegram:** `088 55 66 626` / `097 344 11 44` / `016 639 388`  
> **Assessment Date:** January 2, 2027 (Day 10 of Live Operations — Opened December 24, 2026; **`$2,000/mo` Rent Begins January 2027**)  
> **Capital Position:** `$5,000` Initial Injection Spent (Dec Pre-op/Setup/Stock — 50%) | `$5,000` Second Injection Pending (Strict Cap: `$10,000` Total, `0%` Bank Debt)  
> **Document Type:** Strictly Analytical Diagnostic & Strategic Options (Reconciled with `business-plan-v2-km.md` & `pos-setup/`)

---

## 1. Executive Situation Snapshot — Plan vs. Actual (Day 10)

As of **January 2, 2027**, **Sach Ang Teuk Kapi** has completed 10 days of live operation (Phase 1 focuses 100% on **Sach Ang Teuk Kapi, Soup, Appetizers, and 12-SKU Frosted Beer**; the 2 existing KTV rooms are **not operating in Phase 1**). Comparing the latest plans in `business-plan-v2-km.md` and `pos-setup/` against actual field observations reveals a sharp gap across **location visibility, commercial execution, on-site POS deployment, operational structure, capitalization, and shareholder alignment**.

| Operational Dimension | Latest Plan (`v2` + `pos-setup/`) | Jan 2 Ground-Truth Reality (Day 10) | Strategic Implication |
| :--- | :--- | :--- | :--- |
| **Location Visibility** | Assumed corner site was *"clearly visible from the main road"* | **Off the main road; not publicly visible** to passing traffic | Passive walk-in traffic cannot sustain `$2,000/mo` rent; venue must operate as a **destination restaurant**. |
| **Daily Sales Volume** | Conservative target `$450/day` (`~12–13 tables/day`) | **Very low startup sales; some days zero customers** | Severe daily cash burn (`$181–$220/day` Opex vs. near-zero revenue days) directly erodes morale. |
| **Marketing & Digital Presence** | FB/TikTok/Google Maps planned for Dec 28–30; 2 partners assigned to Digital Marketing | **No FB Page, no TikTok Page, no marketing/sales strategy** | Combined with off-main-road location, the restaurant is effectively invisible to its target market. |
| **POS & Cash Control** | Turnkey **`pos-setup/` kit already built** (`$185–$210` hardware, `80`-row CSV / `55` items, `$0/mo` Loyverse Free + `loyverse-watchdog.gs` + **ACLEDA KHQR** alerts) | **No proper POS system deployed yet** (still manual on-site) | Design work is done, yet on-site deployment is stalled—leaving `8%–15%` leakage risk and zero real-time P&L visibility. |
| **Company & Floor Structure** | Managing Partner (`Loek Sopheaktra`), F&B Lead (`Sor Ratanak`), 2 Marketing Partners (`Nou Pengphirun`, `Sak Rina`) | **Lack of company structure** (missing clearly assigned on-site **Floor Manager** and **Cashier**; duplicated marketing roles with no execution owner) | Unclear floor command, weak service consistency, and unowned daily cash closing. |
| **Capitalization & Rent** | `$10,000` equity (`$5k` Dec setup/stock + `$5k` Phase 2 incl. **`$2,000` Jan 2027 Rent M1**) | **First `$5,000` spent; second `$5,000` still pending**; **`$2,000/mo` rent starts now (Jan 2027)** | Acute liquidity crunch: without resolving the pending `$5k` and generating traction in January, February's `$2,000` rent becomes unsustainable. |
| **Shareholder Alignment** | 4 co-founders (`30% / 25% / 25% / 20%`) aligned on survival execution | **Low motivation, "saying more than doing," difficult to call meetings & discussions** | Root-cause bottleneck: even pre-built assets (`pos-setup/`) and `$0` digital launches stall when governance breaks down. |

### The Core Compounding Loop (Low-Visibility / Low-Motivation Vicious Cycle)

The nine issues observed are not isolated problems; they reinforce each other in a self-perpetuating downward cycle:

```mermaid
flowchart TD
    Loc["Off-Main-Road Location (Low Public Visibility)"] --> ZeroSales["Very Low Sales / Zero-Customer Days"]
    NoMkt["No FB/TikTok Page & No Sales Strategy"] --> ZeroSales
    ZeroSales --> CashBurn["Heavy $2,000/mo Rent (Starts Jan 2027) + Stalled 2nd $5k"]
    NoPOS["POS Not Deployed Yet & Missing Manager/Cashier Roles"] --> CashBurn
    CashBurn --> LowMotiv["Decreasing Shareholder Motivation"]
    LowMotiv --> Avoid["Hard to Call Meetings & Saying More Than Doing"]
    Avoid --> NoMkt
    Avoid --> NoPOS
```

---

## 2. Comprehensive 4-Quadrant SWOT Matrix

Each factor below is strictly separated into **Internal (Controllable by the Company)** vs. **External (Market / Structural Environment)** and rated by strategic impact (`P0 = Existential / Immediate`, `P1 = High`, `P2 = Medium`).

### 2.1 Strengths (Internal — Real Assets Available Today)

| ID | Factor | Analytical Detail | Strategic Value |
| :---: | :--- | :--- | :---: |
| **S1** | **`$0` Security Deposit Lease + Rent-Free Dec Launch** | Operating under a `$2,000/mo` lease starting **January 2027** with **`$0` deposit** avoids `$4,000–$6,000` in trapped cash and provides rare **downside flexibility** (an orderly exit before February rent incurs no forfeited deposit). | High |
| **S2** | **Turnkey Open-Air Dining + 2 Latent Expansion Rooms** | Existing restaurant infrastructure with open-air charcoal seating ready today, plus **2 empty rooms** reserved for potential Phase 2 VIP/KTV expansion (after Months 4–6 once profitable) without Phase 1 renovation burn. | Medium–High |
| **S3** | **Full 55-Item Menu, 12-SKU Beer Range & Margin Structure** | Fresh charcoal-grilled beef with authentic Teuk Kapi (`50,000៛` / `80,000៛` sets, `12k/20k៛` plates), 3 soup sets (`$8.75–$20`), 32 Khmer appetizers/dishes, and 12 beer SKUs (`$0.90–$1.75`) yield healthy full-price margins (`~48%–52%` GM once `20% OFF` ends Jan 2). | High |
| **S4** | **Turnkey POS Blueprint Already Built (`pos-setup/`)** | Unlike most startups starting from scratch, the full **Loyverse Free (`$0/mo`)** import CSV (`80` rows / `8` categories), automated **`loyverse-watchdog.gs`** Telegram fraud/nightly-summary script, ACLEDA KHQR setup SOP, B&W receipt logos, and Khmer staff guide are already engineered—requiring only `$185–$210` hardware and 1–2 days of on-site setup. | High |
| **S5** | **Zero Bank Debt & Dormant Founder Skill Mix** | `100%` equity (`$0` bank loans) limits downside risk; on paper, the 4 partners combine 10y management, 5y F&B production, accounting, and FB marketing—currently under-mobilized rather than absent. | Medium *(Conditional)* |

### 2.2 Weaknesses (Internal — Root Operational & Governance Gaps)

| ID | Factor | Analytical Detail | Severity |
| :---: | :--- | :--- | :---: |
| **W1** | **Declining Shareholder Motivation & Execution Gap ("Saying More Than Doing")** | Persistent gap between planning and execution. Even with `pos-setup/` fully written and `$0` FB/TikTok tasks defined since Dec 27–29, on-site execution remains stalled on Day 10 while zero-customer days depress morale. | **P0 — Critical** |
| **W2** | **Governance & Meeting Friction** | Difficulty convening shareholder meetings and structured discussions prevents timely decisions on the pending `$5,000`, staffing adjustments, and marketing launch—turning solvable gaps into protracted drift. | **P0 — Critical** |
| **W3** | **Missing Company & Floor Structure (No Manager / Cashier Roles)** | Absence of clearly assigned, accountable individuals for **Floor Manager** and **Cashier** creates service ambiguity and unowned cash closing; meanwhile, two co-founders (`30%` & `20%`) share "Digital Marketing" without single-owner deliverable enforcement. | **P0 — Critical** |
| **W4** | **Zero Marketing, Sales Strategy, or Social Presence (No FB / TikTok)** | Complete absence of a Facebook Page, TikTok account, Google Maps optimization, or outbound sales strategy means virtually zero inbound customer acquisition beyond word of mouth. | **P0 — Critical** |
| **W5** | **Off-Main-Road Location (Not Publicly Visible)** | Situated on a secondary street (`St. 97 / St. 498`) out of direct sight from major boulevards; the business receives negligible spontaneous drive-by or walk-in traffic. | **P0 — Structural** |
| **W6** | **Stalled Capitalization (`$5k` Spent, 2nd `$5k` Pending)** | The initial `$5,000` was spent on Dec setup/stock while the second `$5,000` (needed for January `$2,000` rent, `$185–$210` POS hardware, `$185` marketing, `$300` maintenance, working capital, and `$1,000` reserve) remains pending. | **P0 — Critical** |
| **W7** | **No Proper POS System Live Yet** | Despite the `pos-setup/` kit being ready, live operations remain manual—exposing cash/inventory to `8%–15%` leakage risk (unbilled beer/plates, void/discount abuse) and denying shareholders daily P&L data. | **P1 — High** |
| **W8** | **High Fixed Payroll Relative to Current Traffic** | Maintaining an 8-staff structure (`~$1,850/mo` payroll; `$6,602/mo` total Opex) during days with 0–5 tables creates an unsustainable burn rate compared to the Lean Survival roster (`$5,420/mo`). | **P1 — High** |

### 2.3 Opportunities (External — Actionable Market & Cost Levers)

| ID | Factor | Analytical Detail | Potential Impact |
| :---: | :--- | :--- | :---: |
| **O1** | **"Destination Venue" Digital Discovery (FB / TikTok / Google Maps)** | Many thriving Phnom Penh charcoal-grill venues sit on quiet side streets and attract steady evening groups via short-form sizzling food videos on TikTok/Reels, hyper-local Facebook Ads (`$3.50–$4/day` within `3–4 km` radius from `15:00–20:00`), and optimized Google Maps pins with clear driving directions. | **Very High** |
| **O2** | **Main-Road Wayfinding & Neighborhood B2B Outreach** | Placing directional signage/standees at the nearest main-road turn-off (`50–100m` away) + adding *"Frosted Beer & Soup"* outside the shop and distributing `10%` Office Cards directly to Chamkar Mon/Boeung Trabek banks, offices, and apartments bridges the street-visibility gap cheaply (`~$50`). | **High** |
| **O3** | **Immediate Deployment of Pre-Built `pos-setup/` & Barter Marketing** | Deploying the ready-made **Loyverse Free + `loyverse-watchdog.gs` + ACLEDA KHQR Telegram Alert** kit (`$185–$210` one-time, `$0/mo`) establishes instant cash transparency; bartering `80,000៛` sets (`~$8` food cost) with 3–5 micro food reviewers generates local reach without cash burn. | **High** |
| **O4** | **Zero-Capital Cash Boosters (Beer Sponsorships & Supplier Credit)** | Beer distributors (`Cambodia`, `Hanuman`, `Ganzberg`, `Tiger`, `Angkor`) routinely supply free frosted coolers, tables, lighted signage, and volume rebates (`$300–$600` value), while 7-day meat/beer supplier credit frees `$800–$1,200` in working capital. | **High** |
| **O5** | **Delivery, Home BBQ Sets & Phase 2 Revenue Extensions** | Onboarding **GrabFood / foodpanda / WOWNOW / Telegram** (`+20%` app markup) for ready-to-eat and Home BBQ sets captures nearby residents who never pass St. 97; once profitable (Months 4–6), weekend/pre-booked lunch and the 2 idle rooms (VIP/KTV) unlock further upside on the same rent. | **Medium–High** |

### 2.4 Threats (External — Market & Financial Risks)

| ID | Factor | Analytical Detail | Severity |
| :---: | :--- | :--- | :---: |
| **T1** | **Unforgiving `$2,000/mo` Fixed Rent Clock (Starting Jan 2027)** | Rent equals `$66.70/day` before payroll or ingredients. With `$2,000/mo` rent starting in January 2027, recurring zero-customer days convert fixed rent into rapid capital exhaustion and emotional burnout ahead of February rent. | **P0 — Existential** |
| **T2** | **Intense Main-Road Competition in Chamkar Mon** | Established boulevard BBQ restaurants, beer gardens, and mall-based Japanese/Korean grills enjoy high natural visibility, mature social channels, and effortless walk-in conversion. | **P1 — High** |
| **T3** | **First-Impression & Word-of-Mouth Erosion** | Without an accountable Floor Manager/Cashier or consistent service, the few early customers who do navigate to St. 97 may encounter an empty, disorganized dining room and never return. | **P1 — High** |
| **T4** | **Partner Fracture or Disorderly Closure** | If declining motivation and stalled meetings persist through January, disagreements over the initial `$5,000` spent and pending `$5,000` could lead to sudden abandonment or unpaid staff/supplier liabilities. | **P1 — High** |
| **T5** | **Macro, Input Cost & Wet-Season Pressures** | Price-sensitive consumer spending, rising beef/seafood prices, open-air smoke complaints if charcoal is poorly managed, and the wet season (May–October) compress margins and outdoor dining demand. | **P2 — Medium** |

---

## 3. Root-Cause & Financial Impact Diagnostic (All 9 Observed Issues)

| # | Observed Issue (Jan 2, 2027) | SWOT Tag | Underlying Root Cause | Quantified Operational / Financial Impact | Priority |
| :-: | :--- | :---: | :--- | :--- | :---: |
| **1** | **Lack of motivation among shareholders** | **W1** | Early zero-sale days colliding with `$2k/mo` rent pressure and zero visible short-term wins or daily data. | Freezes decision-making; drives partner disengagement within 2 weeks of launch. | **P0** |
| **2** | **Saying more than doing** | **W1** | No single-owner task assignment, no binary proof-of-action deadlines, and no consequence for missed commitments. | Even pre-built `pos-setup/` kit and `$0` FB/TikTok launches sit unexecuted (`0%` live). | **P0** |
| **3** | **Difficult to call for meeting & discussion** | **W2** | Lack of fixed weekly meeting cadence, formal quorum rule, or non-attendance voting rule. | Blocks pending `$5,000` resolution, Lean staffing shift, and marketing activation indefinitely. | **P0** |
| **4** | **Lack of company structure (Manager, Cashier)** | **W3** | Operational floor roles left unassigned while 2 partners overlap on Digital Marketing without clear floor command. | Weak floor discipline, inconsistent guest experience, and unowned nightly cash closing. | **P0** |
| **5** | **Lack of strategy, marketing & sales; no FB/TikTok** | **W4** | Marketing deliverables not enforced with weekly KPIs; passive reliance on shopfront banner. | Effectively `0` digital discovery across a `3–4 km` Chamkar Mon catchment of tens of thousands of diners. | **P0** |
| **6** | **Off-main-road location (not publicly visible)** | **W5** | Site selected for `$0` deposit & turnkey dining space rather than boulevard frontage; never paired with destination marketing. | Near-zero organic walk-ins; renders passive waiting financially unviable. | **P0** |
| **7** | **Lack of funds (`$5k` spent, 2nd `$5k` pending)** | **W6** | Tight `$10k` cap combined with stalled Phase 2 tranche settlement right as `$2,000` Jan 2027 rent begins. | Leaves minimal working capital for inventory, POS hardware (`$185–$210`), and ads unless resolved immediately. | **P0** |
| **8** | **No proper POS system yet** | **W7** | On-site execution stall despite the `$185–$210` `pos-setup/` kit (Loyverse Free + `loyverse-watchdog.gs` + ACLEDA KHQR) already being built. | Estimated `8%–15%` leakage risk and total blindness on real daily sales, Food Cost %, and beer stock. | **P1** |
| **9** | **Rent `$2k/mo` + very low/zero-customer days -> falling motivation** | **T1 / W1** | Structural mismatch between `$6,602/mo` (`$220/day`) burn rate and `$0–$150/day` early sales without a traffic engine. | At `$150/day` sales (`48%` GM = `$72/day` GP), net loss is `-$148/day` (`-$4,440/mo`), exhausting capital rapidly. | **P0** |

---

## 4. TOWS Strategic Matrix (Translating Diagnosis Into Options)

| | **Internal Strengths (S1–S5)** | **Internal Weaknesses (W1–W8)** |
| :--- | :--- | :--- |
| **External Opportunities (O1–O5)** | **SO Strategies (Leverage Assets to Capture Demand)**<br>1. **Full-Menu & Beer Group Destination (`S2 + S3 + O1 + O2`):** Market the signature `50k/80k៛` Sach Ang Teuk Kapi sets, 3 soup sets, 32 dishes, and 12-SKU frosted beers directly to Chamkar Mon offices and friend groups—turning quiet side-street seating into a comfortable group-dining hangout.<br>2. **Turnkey Tech + Beer Sponsorship Leverage (`S4 + O3 + O4`):** Deploy the already-built `pos-setup/` kit (`$185–$210`, `$0/mo`) alongside beer-distributor sponsorships (`$300–$600` coolers/signage/rebates) and 7-day supplier credit to protect cash while tracking every beer SKU (`BR-*`). | **WO Strategies (Fix Weaknesses via Low-Cost Opportunities)**<br>1. **Digital Visibility & Wayfinding Sprint (`W4 + W5 + O1 + O2`):** Launch FB Page, TikTok, and Google Maps immediately (`$0`), run `$3.50–$4/day` geo-targeted video ads (`3–4 km` radius), place main-road turn-off directional signage (`$50`), and enlist 3–5 micro food reviewers via meal barter (`~$8` food cost each).<br>2. **Zero-Leakage Floor Deployment (`W3 + W7 + O3`):** Execute `pos-setup/pos-setup-checklist-km.md` in 48 hours (`$185–$210` hardware + `loyverse-watchdog.gs` + ACLEDA KHQR Telegram alerts) and assign 1 dedicated Floor Manager + 1 Cashier.<br>3. **Delivery & Takeaway Channel (`W5 + O5`):** Onboard **GrabFood / foodpanda / WOWNOW** (`+20%` markup) for cooked sets and Home BBQ sets to monetize demand independent of street traffic. |
| **External Threats (T1–T5)** | **ST Strategies (Use Structural Advantages to Buffer Risk)**<br>1. **Lease & Exit Optionality (`S1 + S5 + T1 + T4`):** Because there is **`$0` deposit** and **`$0` bank debt**, shareholders retain clean leverage to either negotiate temporary rent relief with the landlord or execute a debt-free orderly stop-loss before committing February's `$2,000` rent.<br>2. **Strict Margin & Smoke Discipline (`S3 + T2 + T5`):** Enforce full-price sales (ending `20% OFF` on Jan 2 via `pos-setup` discount cutoff), digital-scale portioning (`300g`/`500g`), high-margin appetizer/beer upsells (`48%–52%` GM), and pre-lit dry charcoal + exhaust fans. | **WT Strategies (Defensive Survival — Highest Priority)**<br>1. **Governance & Role Stabilization (`W1 + W2 + W3 + T4`):** Establish a fixed weekly meeting rhythm with a 3-of-4 quorum rule, assign 1 single accountable Floor Manager and 1 Cashier, split clear single-owner marketing deliverables, and audit the first `$5,000` before unlocking the second `$5,000`.<br>2. **Lean Survival Cost Cut (`W6 + W8 + T1`):** Shift immediately from 8-staff (`$6,602/mo`, break-even `$458/day`) to Lean Survival staffing (`$5,420/mo`, break-even `$376/day` at `48%` GM) until daily revenue consistently exceeds `$500/day`.<br>3. **Objective Pre-February Rent Gate (`W1 + W6 + T1`):** Evaluate real Loyverse POS sales, Food Cost %, and Ads traction on **January 25–28, 2027**—strictly prior to paying February's `$2,000` rent. |

---

## 5. Analytical Summary — The Three Non-Negotiable Realities

1. **This is a Governance & Execution Crisis Before It Is a Food Crisis:** The core product (`Sach Ang Teuk Kapi + Soup + Appetizers + 12-SKU Frosted Beer`) has not been properly market-tested because the restaurant currently has **no main-road visibility AND no digital presence**, and even its finished `pos-setup/` kit sits undeployed. Judging product viability from zero-customer days without marketing is analytically invalid.
2. **An Off-Main-Road Venue Must Be Marketed Like a Destination:** Waiting passively for walk-ins on St. 97 while paying `$2,000/month` rent guarantees failure. Survival requires immediate digital visibility (FB/TikTok/Google Maps/KOLs), physical directional signage at the nearest main road, B2B office outreach, and delivery channels (`GrabFood / foodpanda / WOWNOW`).
3. **Capital Injection Without Structural Fixes Will Only Accelerate Loss:** Releasing the pending `$5,000` without first fixing **(a)** meeting/decision accountability, **(b)** Floor Manager & Cashier ownership, **(c)** live `pos-setup/` Loyverse + ACLEDA KHQR deployment, and **(d)** Lean Opex (`$5,420/mo`) will simply burn through the second `$5,000` in 4–6 weeks without changing the trajectory.
