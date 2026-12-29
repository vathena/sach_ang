/**
 * ============================================================================
 * Loyverse POS Free-Tier Watchdog & Permanent Google Sheets Archiver ($0/mo)
 * ហាង «ភូមិគ្រឹះសាច់អាំងទឹកកាពិ រសជាតិដើម — សាខាបឹងត្របែក»
 * ============================================================================
 *
 * Solves two Loyverse Free limits at $0/month using Loyverse's free REST API:
 *   1. Replaces paid Employee Management ($25/mo) PIN locks with a 10-minute
 *      Telegram Red-Alert Watchdog for refunds, cancellations, discounts,
 *      drawer pay-outs, and cash-drawer variances.
 *   2. Eliminates the 31-day Free Sales History limit ($7/mo) by archiving
 *      every receipt, line item, and closed shift permanently into Google
 *      Sheets at 00:15 (UTC+7) and posting the 5-metric nightly owner report.
 *
 * SETUP (15 minutes — zero server required):
 *   1. Create a Google Sheet -> Extensions -> Apps Script -> paste this file.
 *   2. Project Settings (gear icon) -> Script Properties -> add 3 keys:
 *        LOYVERSE_TOKEN     = Personal Access Token from Loyverse Back Office
 *                             (Integrations -> Access tokens -> +Add)
 *        TELEGRAM_BOT_TOKEN = Token from @BotFather on Telegram
 *        TELEGRAM_CHAT_ID   = 4-Partner Telegram Group ID (e.g. -1001234567890)
 *   3. Project Settings -> Time zone -> (GMT+07:00) Phnom Penh / Bangkok.
 *   4. Run `setupSheetAndTriggers` once and authorize permissions.
 *   5. Run `testSetupAndSendSampleAlert` to verify Loyverse + Telegram live.
 */

const CONFIG = {
  STORE_NAME: 'ភូមិគ្រឹះសាច់អាំងទឹកកាពិ — សាខាបឹងត្របែក',
  LOYVERSE_BASE_URL: 'https://api.loyverse.com/v1.0',
  TIMEZONE: 'Asia/Phnom_Penh',
  EXCHANGE_RATE_KHR: 4000,
  // Active polling window (Cambodia time): 15:00 to 01:00 next day
  ACTIVE_START_HOUR: 15,
  ACTIVE_END_HOUR: 1,
  // Variance tolerance in USD before flagging shift cash discrepancy
  CASH_VARIANCE_TOLERANCE_USD: 0.05,
  // Max dedupe keys retained in Script Properties
  MAX_STORED_KEYS: 400,
  SHEETS: {
    RECEIPTS: 'Receipts_Archive',
    LINE_ITEMS: 'Line_Items_Archive',
    SHIFTS: 'Shifts_Archive',
    DAILY_SUMMARY: 'Daily_Summary',
  },
};

/**
 * One-time initializer: creates archive tabs with headers and installs
 * the 10-minute fraud watchdog + 00:15 nightly archive triggers.
 */
function setupSheetAndTriggers() {
  ensureArchiveSheets_();

  // Remove existing triggers for these handlers to avoid duplicates
  const existing = ScriptApp.getProjectTriggers();
  for (let i = 0; i < existing.length; i++) {
    const fn = existing[i].getHandlerFunction();
    if (fn === 'runFraudWatchdog' || fn === 'runNightlyArchiveAndReport') {
      ScriptApp.deleteTrigger(existing[i]);
    }
  }

  // Trigger 1: Fraud Watchdog every 10 minutes
  ScriptApp.newTrigger('runFraudWatchdog')
    .timeBased()
    .everyMinutes(10)
    .create();

  // Trigger 2: Nightly permanent archive + 4-Partner summary at ~00:15 UTC+7
  ScriptApp.newTrigger('runNightlyArchiveAndReport')
    .timeBased()
    .everyDays(1)
    .atHour(0)
    .nearMinute(15)
    .inTimezone(CONFIG.TIMEZONE)
    .create();

  Logger.log('Setup complete: archive tabs verified and 2 triggers installed.');
}

/**
 * Verification helper: tests Loyverse API credentials and sends a test ping
 * to the 4-Partner Telegram Group.
 */
function testSetupAndSendSampleAlert() {
  const creds = getCredentials_();
  ensureArchiveSheets_();

  // Verify Loyverse token by fetching 1 receipt
  const res = loyverseGet_('/receipts', { limit: 1 }, creds.loyverseToken);
  const receiptCount = (res.receipts || []).length;

  const nowStr = Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'yyyy-MM-dd HH:mm');
  const msg =
    '✅ <b>POS Watchdog Connected!</b>\n' +
    '🏪 ' + escapeHtml_(CONFIG.STORE_NAME) + '\n' +
    '🕒 Time (UTC+7): ' + nowStr + '\n' +
    '🔗 Loyverse API: OK (sample query returned ' + receiptCount + ' receipt)\n' +
    '🛡 Active alerts: Refunds, Cancellations, Discounts, Drawer Pay-Outs & Cash Variance.';

  sendTelegramMessage_(msg, creds.telegramBotToken, creds.telegramChatId);
  Logger.log('Test completed successfully.');
}

/**
 * Trigger 1 (Every 10 min): Polls Loyverse for refunds, cancelled receipts,
 * discounted receipts, drawer pay-outs, and cash-drawer discrepancies.
 */
function runFraudWatchdog() {
  const hourNow = Number(Utilities.formatDate(new Date(), CONFIG.TIMEZONE, 'H'));
  const isOperatingWindow =
    hourNow >= CONFIG.ACTIVE_START_HOUR || hourNow <= CONFIG.ACTIVE_END_HOUR;

  if (!isOperatingWindow) {
    return;
  }

  const creds = getCredentials_();
  const props = PropertiesService.getScriptProperties();

  const now = new Date();
  const defaultLookback = new Date(now.getTime() - 20 * 60 * 1000).toISOString();
  const sinceIso = props.getProperty('WATCHDOG_LAST_RUN_ISO') || defaultLookback;

  // Overlap by 2 minutes to prevent missing receipts near clock boundaries
  const querySince = new Date(new Date(sinceIso).getTime() - 2 * 60 * 1000).toISOString();

  checkReceiptAnomalies_(querySince, creds, props);
  checkShiftAnomalies_(querySince, creds, props);

  props.setProperty('WATCHDOG_LAST_RUN_ISO', now.toISOString());
}

/**
 * Trigger 2 (Daily at 00:15 UTC+7): Permanently archives the operating day's
 * receipts, line items, and closed shifts into Google Sheets and sends the
 * 5-metric nightly summary to the 4-Partner Telegram Group.
 */
function runNightlyArchiveAndReport() {
  const creds = getCredentials_();
  ensureArchiveSheets_();

  // Operating day window: yesterday 06:00 UTC+7 through today 00:15 UTC+7
  // (captures late tables closing just after midnight without duplicates)
  const now = new Date();
  const yesterday = new Date(now.getTime() - 24 * 60 * 60 * 1000);
  const businessDateStr = Utilities.formatDate(yesterday, CONFIG.TIMEZONE, 'yyyy-MM-dd');

  const windowStart = new Date(now.getTime() - 26 * 60 * 60 * 1000).toISOString();
  const windowEnd = now.toISOString();

  const receipts = fetchAllPages_('/receipts', 'receipts', {
    created_at_min: windowStart,
    created_at_max: windowEnd,
    limit: 250,
  }, creds.loyverseToken);

  const shifts = fetchAllPages_('/shifts', 'shifts', {
    updated_at_min: windowStart,
    updated_at_max: windowEnd,
    limit: 50,
  }, creds.loyverseToken);

  const archivedReceipts = archiveReceiptsAndLineItems_(receipts, businessDateStr);
  const archivedShifts = archiveShifts_(shifts, businessDateStr);

  // Filter receipts belonging to this operating day for the nightly report
  // (between yesterday 10:00 UTC+7 and now)
  const cutoffStartMs = new Date(businessDateStr + 'T10:00:00+07:00').getTime();
  const dayReceipts = receipts.filter(function (r) {
    const ts = new Date(r.receipt_date || r.created_at).getTime();
    return ts >= cutoffStartMs && ts <= now.getTime();
  });

  const summary = buildDailySummary_(dayReceipts, businessDateStr);
  appendDailySummaryRow_(summary);

  const reportMsg = formatNightlyTelegramReport_(summary, archivedReceipts, archivedShifts);
  sendTelegramMessage_(reportMsg, creds.telegramBotToken, creds.telegramChatId);
}

// ============================================================================
// Fraud Watchdog Helpers
// ============================================================================

function checkReceiptAnomalies_(updatedAtMin, creds, props) {
  const receipts = fetchAllPages_('/receipts', 'receipts', {
    updated_at_min: updatedAtMin,
    limit: 250,
  }, creds.loyverseToken);

  const seenSet = loadKeySet_(props, 'ALERTED_RECEIPT_KEYS');
  let changed = false;

  for (let i = 0; i < receipts.length; i++) {
    const r = receipts[i];
    const reasons = [];

    if (r.receipt_type === 'REFUND') {
      reasons.push('REFUND issued (Ref: ' + (r.refund_for || 'N/A') + ')');
    }
    if (r.cancelled_at) {
      reasons.push('CANCELLED receipt');
    }
    const discountAmt = Number(r.total_discount || 0);
    if (discountAmt > 0.001) {
      const discNames = extractDiscountNames_(r);
      reasons.push(
        'DISCOUNT $' + discountAmt.toFixed(2) +
        (discNames ? ' [' + discNames + ']' : '')
      );
    }

    if (reasons.length === 0) {
      continue;
    }

    // Dedupe key includes state so a normal sale later cancelled STILL triggers
    const dedupeKey = [
      r.receipt_number,
      r.receipt_type || '',
      r.cancelled_at || '',
      discountAmt.toFixed(2),
    ].join('|');

    if (seenSet.has(dedupeKey)) {
      continue;
    }

    const receiptTime = formatCambodiaTime_(r.receipt_date || r.created_at);
    const totalMoney = Number(r.total_money || 0);
    const totalKhr = Math.round(totalMoney * CONFIG.EXCHANGE_RATE_KHR);
    const itemSummary = (r.line_items || [])
      .slice(0, 5)
      .map(function (li) {
        return '  • ' + escapeHtml_(li.item_name || li.sku || 'Item') + ' ×' + li.quantity;
      })
      .join('\n');

    const alertMsg =
      '🚨 <b>POS ALERT — ' + escapeHtml_(CONFIG.STORE_NAME) + '</b>\n' +
      '🧾 Receipt: <code>' + escapeHtml_(r.receipt_number || 'N/A') + '</code>\n' +
      '🕒 Time: ' + receiptTime + '\n' +
      '⚠️ Reason: <b>' + escapeHtml_(reasons.join(' | ')) + '</b>\n' +
      '💵 Net Total: <b>$' + totalMoney.toFixed(2) + '</b> (' + formatNumber_(totalKhr) + '៛)\n' +
      (r.note ? '📝 Note: ' + escapeHtml_(r.note) + '\n' : '') +
      (itemSummary ? '🍽 Items:\n' + itemSummary : '');

    sendTelegramMessage_(alertMsg, creds.telegramBotToken, creds.telegramChatId);
    seenSet.add(dedupeKey);
    changed = true;
  }

  if (changed) {
    saveKeySet_(props, 'ALERTED_RECEIPT_KEYS', seenSet);
  }
}

function checkShiftAnomalies_(updatedAtMin, creds, props) {
  const shifts = fetchAllPages_('/shifts', 'shifts', {
    updated_at_min: updatedAtMin,
    limit: 50,
  }, creds.loyverseToken);

  const seenSet = loadKeySet_(props, 'ALERTED_SHIFT_IDS');
  let changed = false;

  for (let i = 0; i < shifts.length; i++) {
    const s = shifts[i];
    if (!s.closed_at) {
      continue;
    }

    const dedupeKey = String(s.id || s.closed_at);
    if (seenSet.has(dedupeKey)) {
      continue;
    }

    const expected = Number(s.expected_cash || 0);
    const actual = Number(s.actual_cash || 0);
    const diff = actual - expected;
    const paidOut = Number(s.paid_out || 0);

    const flags = [];
    if (Math.abs(diff) > CONFIG.CASH_VARIANCE_TOLERANCE_USD) {
      const label = diff < 0 ? 'SHORT' : 'OVER';
      flags.push('Cash ' + label + ': $' + diff.toFixed(2));
    }
    if (paidOut > 0.001) {
      flags.push('Drawer Pay-Out: $' + paidOut.toFixed(2));
    }

    if (flags.length > 0) {
      const closedStr = formatCambodiaTime_(s.closed_at);
      const msg =
        '🚨 <b>SHIFT CLOSE ALERT — ' + escapeHtml_(CONFIG.STORE_NAME) + '</b>\n' +
        '🕒 Closed: ' + closedStr + '\n' +
        '⚠️ Flags: <b>' + escapeHtml_(flags.join(' | ')) + '</b>\n' +
        '💰 Expected Cash: $' + expected.toFixed(2) + '\n' +
        '💵 Actual Cash: $' + actual.toFixed(2) + '\n' +
        '📤 Paid Out: $' + paidOut.toFixed(2) + ' (Verify paper receipts in drawer!)';

      sendTelegramMessage_(msg, creds.telegramBotToken, creds.telegramChatId);
    }

    seenSet.add(dedupeKey);
    changed = true;
  }

  if (changed) {
    saveKeySet_(props, 'ALERTED_SHIFT_IDS', seenSet);
  }
}

// ============================================================================
// Permanent Google Sheets Archiver & Summary Helpers
// ============================================================================

function ensureArchiveSheets_() {
  const ss = SpreadsheetApp.getActiveSpreadsheet();

  const definitions = [
    {
      name: CONFIG.SHEETS.RECEIPTS,
      headers: [
        'Business_Date', 'Receipt_Number', 'Receipt_Type', 'Status',
        'Receipt_Time_UTC7', 'Order_Table', 'Dining_Option', 'Gross_USD',
        'Discount_USD', 'Discount_Names', 'Net_Total_USD', 'Net_Total_KHR',
        'Payments_Breakdown', 'Note', 'Cancelled_At', 'Refund_For',
      ],
    },
    {
      name: CONFIG.SHEETS.LINE_ITEMS,
      headers: [
        'Business_Date', 'Receipt_Number', 'Receipt_Type', 'Receipt_Time_UTC7',
        'SKU', 'Item_Name', 'Variant', 'Quantity', 'Unit_Price_USD',
        'Line_Discount_USD', 'Line_Total_USD', 'Unit_Cost_USD', 'Est_COGS_USD',
        'Modifiers',
      ],
    },
    {
      name: CONFIG.SHEETS.SHIFTS,
      headers: [
        'Business_Date', 'Shift_ID', 'Opened_At_UTC7', 'Closed_At_UTC7',
        'Starting_Cash_USD', 'Cash_Payments_USD', 'Cash_Refunds_USD',
        'Paid_In_USD', 'Paid_Out_USD', 'Expected_Cash_USD', 'Actual_Cash_USD',
        'Cash_Variance_USD', 'Gross_Sales_USD', 'Discounts_USD', 'Net_Sales_USD',
      ],
    },
    {
      name: CONFIG.SHEETS.DAILY_SUMMARY,
      headers: [
        'Business_Date', 'Active_Receipts', 'Refund_Count', 'Cancelled_Count',
        'Discounted_Count', 'Gross_Sales_USD', 'Discounts_USD', 'Refunds_USD',
        'Net_Sales_USD', 'Net_Sales_KHR', 'Cash_USD', 'Cash_KHR_in_USD',
        'KHQR_ACLEDA_USD', 'KHQR_ACLEDA_KHR_in_USD', 'Other_Pay_USD',
        'Est_COGS_USD', 'Est_GM_Pct', 'Sets_80k_Qty', 'Sets_50k_Qty',
        'Beer_Cans_Equiv_Qty',
      ],
    },
  ];

  for (let i = 0; i < definitions.length; i++) {
    const def = definitions[i];
    let sheet = ss.getSheetByName(def.name);
    if (!sheet) {
      sheet = ss.insertSheet(def.name);
      sheet.appendRow(def.headers);
      sheet.setFrozenRows(1);
    } else if (sheet.getLastRow() === 0) {
      sheet.appendRow(def.headers);
      sheet.setFrozenRows(1);
    }
  }
}

function archiveReceiptsAndLineItems_(receipts, fallbackDateStr) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const receiptSheet = ss.getSheetByName(CONFIG.SHEETS.RECEIPTS);
  const itemSheet = ss.getSheetByName(CONFIG.SHEETS.LINE_ITEMS);

  // Build existing receipt-number set to avoid duplicates
  const existingKeys = new Set();
  const lastRow = receiptSheet.getLastRow();
  if (lastRow > 1) {
    const existingNums = receiptSheet.getRange(2, 2, lastRow - 1, 1).getValues();
    for (let i = 0; i < existingNums.length; i++) {
      if (existingNums[i][0]) {
        existingKeys.add(String(existingNums[i][0]));
      }
    }
  }

  const newReceiptRows = [];
  const newItemRows = [];

  for (let i = 0; i < receipts.length; i++) {
    const r = receipts[i];
    const num = String(r.receipt_number || '');
    if (!num || existingKeys.has(num)) {
      continue;
    }

    const rTime = formatCambodiaTime_(r.receipt_date || r.created_at);
    const bizDate = deriveBusinessDate_(r.receipt_date || r.created_at, fallbackDateStr);
    const netUsd = Number(r.total_money || 0);
    const discUsd = Number(r.total_discount || 0);
    const grossUsd = netUsd + discUsd;
    const status = r.cancelled_at ? 'CANCELLED' : (r.receipt_type || 'SALE');
    const paySummary = (r.payments || [])
      .map(function (p) {
        return (p.name || p.type || 'Pay') + ': $' + Number(p.money_amount || 0).toFixed(2);
      })
      .join(' ; ');

    newReceiptRows.push([
      bizDate,
      num,
      r.receipt_type || 'SALE',
      status,
      rTime,
      r.order || '',
      r.dining_option || '',
      round2_(grossUsd),
      round2_(discUsd),
      extractDiscountNames_(r),
      round2_(netUsd),
      Math.round(netUsd * CONFIG.EXCHANGE_RATE_KHR),
      paySummary,
      r.note || '',
      r.cancelled_at ? formatCambodiaTime_(r.cancelled_at) : '',
      r.refund_for || '',
    ]);

    const items = r.line_items || [];
    for (let j = 0; j < items.length; j++) {
      const li = items[j];
      const qty = Number(li.quantity || 0);
      const unitCost = Number(li.cost || 0);
      const mods = (li.line_modifiers || [])
        .map(function (m) {
          return (m.name ? m.name + ': ' : '') + (m.option || '');
        })
        .join(' | ');

      newItemRows.push([
        bizDate,
        num,
        r.receipt_type || 'SALE',
        rTime,
        li.sku || '',
        li.item_name || '',
        li.variant_name || '',
        qty,
        round2_(Number(li.price || 0)),
        round2_(Number(li.total_discount || 0)),
        round2_(Number(li.total_money || 0)),
        round2_(unitCost),
        round2_(unitCost * qty),
        mods,
      ]);
    }

    existingKeys.add(num);
  }

  if (newReceiptRows.length > 0) {
    receiptSheet
      .getRange(receiptSheet.getLastRow() + 1, 1, newReceiptRows.length, newReceiptRows[0].length)
      .setValues(newReceiptRows);
  }
  if (newItemRows.length > 0) {
    itemSheet
      .getRange(itemSheet.getLastRow() + 1, 1, newItemRows.length, newItemRows[0].length)
      .setValues(newItemRows);
  }

  return newReceiptRows.length;
}

function archiveShifts_(shifts, fallbackDateStr) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const shiftSheet = ss.getSheetByName(CONFIG.SHEETS.SHIFTS);

  const existingIds = new Set();
  const lastRow = shiftSheet.getLastRow();
  if (lastRow > 1) {
    const vals = shiftSheet.getRange(2, 2, lastRow - 1, 1).getValues();
    for (let i = 0; i < vals.length; i++) {
      if (vals[i][0]) {
        existingIds.add(String(vals[i][0]));
      }
    }
  }

  const newRows = [];
  for (let i = 0; i < shifts.length; i++) {
    const s = shifts[i];
    if (!s.closed_at) {
      continue;
    }
    const sid = String(s.id || s.closed_at);
    if (existingIds.has(sid)) {
      continue;
    }

    const expected = Number(s.expected_cash || 0);
    const actual = Number(s.actual_cash || 0);
    const bizDate = deriveBusinessDate_(s.opened_at || s.closed_at, fallbackDateStr);

    newRows.push([
      bizDate,
      sid,
      s.opened_at ? formatCambodiaTime_(s.opened_at) : '',
      formatCambodiaTime_(s.closed_at),
      round2_(Number(s.starting_cash || 0)),
      round2_(Number(s.cash_payments || 0)),
      round2_(Number(s.cash_refunds || 0)),
      round2_(Number(s.paid_in || 0)),
      round2_(Number(s.paid_out || 0)),
      round2_(expected),
      round2_(actual),
      round2_(actual - expected),
      round2_(Number(s.gross_sales || 0)),
      round2_(Number(s.discounts || 0)),
      round2_(Number(s.net_sales || 0)),
    ]);

    existingIds.add(sid);
  }

  if (newRows.length > 0) {
    shiftSheet
      .getRange(shiftSheet.getLastRow() + 1, 1, newRows.length, newRows[0].length)
      .setValues(newRows);
  }

  return newRows.length;
}

function buildDailySummary_(dayReceipts, businessDateStr) {
  const s = {
    date: businessDateStr,
    activeReceipts: 0,
    refundCount: 0,
    cancelledCount: 0,
    discountedCount: 0,
    grossSales: 0,
    discounts: 0,
    refunds: 0,
    netSales: 0,
    cashUsd: 0,
    cashKhrInUsd: 0,
    khqrUsd: 0,
    khqrKhrInUsd: 0,
    otherPay: 0,
    estCogs: 0,
    sets80k: 0,
    sets50k: 0,
    beerCansEquiv: 0,
  };

  for (let i = 0; i < dayReceipts.length; i++) {
    const r = dayReceipts[i];
    if (r.cancelled_at) {
      s.cancelledCount++;
      continue;
    }

    const total = Number(r.total_money || 0);
    const disc = Number(r.total_discount || 0);

    if (r.receipt_type === 'REFUND') {
      s.refundCount++;
      s.refunds += Math.abs(total);
      s.netSales -= Math.abs(total);
      continue;
    }

    s.activeReceipts++;
    s.grossSales += total + disc;
    s.discounts += disc;
    s.netSales += total;
    if (disc > 0.001) {
      s.discountedCount++;
    }

    // Payment method buckets matching our Loyverse setup
    const payments = r.payments || [];
    for (let p = 0; p < payments.length; p++) {
      const name = String(payments[p].name || payments[p].type || '').toLowerCase();
      const amt = Number(payments[p].money_amount || 0);
      if (name.indexOf('khqr') !== -1 || name.indexOf('acleda') !== -1) {
        if (name.indexOf('khr') !== -1) {
          s.khqrKhrInUsd += amt;
        } else {
          s.khqrUsd += amt;
        }
      } else if (name.indexOf('cash') !== -1) {
        if (name.indexOf('khr') !== -1) {
          s.cashKhrInUsd += amt;
        } else {
          s.cashUsd += amt;
        }
      } else {
        s.otherPay += amt;
      }
    }

    // Item KPIs (80k sets, 50k sets, beer can equivalents, COGS)
    const items = r.line_items || [];
    for (let j = 0; j < items.length; j++) {
      const li = items[j];
      const sku = String(li.sku || '').toUpperCase();
      const qty = Number(li.quantity || 0);
      s.estCogs += Number(li.cost || 0) * qty;

      if (sku === 'SET-L') {
        s.sets80k += qty;
      } else if (sku === 'SET-S') {
        s.sets50k += qty;
      } else if (sku.indexOf('BR-') === 0) {
        if (sku.slice(-3) === '-24') {
          s.beerCansEquiv += qty * 24;
        } else if (sku.slice(-3) === '-12') {
          s.beerCansEquiv += qty * 12;
        } else {
          s.beerCansEquiv += qty;
        }
      }
    }
  }

  s.estGmPct = s.netSales > 0 ? ((s.netSales - s.estCogs) / s.netSales) * 100 : 0;
  return s;
}

function appendDailySummaryRow_(s) {
  const ss = SpreadsheetApp.getActiveSpreadsheet();
  const sheet = ss.getSheetByName(CONFIG.SHEETS.DAILY_SUMMARY);

  // Prevent duplicate summary rows for the same date
  const lastRow = sheet.getLastRow();
  if (lastRow > 1) {
    const dates = sheet.getRange(2, 1, lastRow - 1, 1).getValues();
    for (let i = 0; i < dates.length; i++) {
      if (String(dates[i][0]) === s.date) {
        return;
      }
    }
  }

  sheet.appendRow([
    s.date,
    s.activeReceipts,
    s.refundCount,
    s.cancelledCount,
    s.discountedCount,
    round2_(s.grossSales),
    round2_(s.discounts),
    round2_(s.refunds),
    round2_(s.netSales),
    Math.round(s.netSales * CONFIG.EXCHANGE_RATE_KHR),
    round2_(s.cashUsd),
    round2_(s.cashKhrInUsd),
    round2_(s.khqrUsd),
    round2_(s.khqrKhrInUsd),
    round2_(s.otherPay),
    round2_(s.estCogs),
    round2_(s.estGmPct),
    s.sets80k,
    s.sets50k,
    s.beerCansEquiv,
  ]);
}

function formatNightlyTelegramReport_(s, archivedReceipts, archivedShifts) {
  const netKhr = Math.round(s.netSales * CONFIG.EXCHANGE_RATE_KHR);
  const cashTotal = s.cashUsd + s.cashKhrInUsd;
  const khqrTotal = s.khqrUsd + s.khqrKhrInUsd;
  const hasAnomalies = s.refundCount > 0 || s.cancelledCount > 0 || s.discountedCount > 0;

  return (
    '📊 <b>របាយការណ៍លក់ប្រចាំថ្ងៃ (Auto POS Summary)</b>\n' +
    '🏪 ' + escapeHtml_(CONFIG.STORE_NAME) + '\n' +
    '📅 ថ្ងៃទី: <b>' + s.date + '</b>\n' +
    '━━━━━━━━━━━━━━━━━━━━\n' +
    '1️⃣ <b>ចំណូលសុទ្ធ (Net Sales):</b> $' + s.netSales.toFixed(2) + ' (' + formatNumber_(netKhr) + '៛)\n' +
    '   • Cash (USD+KHR): $' + cashTotal.toFixed(2) + '\n' +
    '   • ACLEDA KHQR (USD+KHR): $' + khqrTotal.toFixed(2) + '\n' +
    (s.otherPay > 0 ? '   • Other/Delivery: $' + s.otherPay.toFixed(2) + '\n' : '') +
    '2️⃣ <b>ឈុតសាច់អាំង & ស្រាបៀរលក់បាន:</b>\n' +
    '   • ឈុតធំ 80k: <b>' + s.sets80k + '</b> | ឈុតតូច 50k: <b>' + s.sets50k + '</b>\n' +
    '   • ស្រាបៀរព្រិលសរុប: <b>' + s.beerCansEquiv + ' កំប៉ុង</b> (ផ្ទៀងនឹងស្តុករាប់ពិត!)\n' +
    '3️⃣ <b>ចំណេញដុលប៉ាន់ស្មាន (Est. GM):</b> ' + s.estGmPct.toFixed(1) + '% (COGS ~$' + s.estCogs.toFixed(2) + ')\n' +
    '4️⃣ <b>ការត្រួតពិនិត្យភាពមិនប្រក្រតី (Audit):</b> ' + (hasAnomalies ? '⚠️' : '✅') + '\n' +
    '   • Refunds: ' + s.refundCount + ' ($' + s.refunds.toFixed(2) + ') | Cancelled: ' + s.cancelledCount + '\n' +
    '   • Discounts: ' + s.discountedCount + ' វិក្កយបត្រ ($' + s.discounts.toFixed(2) + ')\n' +
    '5️⃣ <b>Archive:</b> +' + archivedReceipts + ' receipts, +' + archivedShifts + ' shifts saved to Google Sheets.\n' +
    '━━━━━━━━━━━━━━━━━━━━\n' +
    '👉 <i>អ្នកគិតលុយសូមReplyបញ្ជាក់៖ ចំណាយផ្សារថ្ងៃនេះ + សាច់ប្រាក់ពិត + ស្តុកស្រាបៀរសល់ + មតិភ្ញៀវ!</i>'
  );
}

// ============================================================================
// HTTP, Pagination & Utility Helpers
// ============================================================================

function getCredentials_() {
  const props = PropertiesService.getScriptProperties();
  const loyverseToken = props.getProperty('LOYVERSE_TOKEN');
  const telegramBotToken = props.getProperty('TELEGRAM_BOT_TOKEN');
  const telegramChatId = props.getProperty('TELEGRAM_CHAT_ID');

  if (!loyverseToken || !telegramBotToken || !telegramChatId) {
    throw new Error(
      'Missing Script Properties. Set LOYVERSE_TOKEN, TELEGRAM_BOT_TOKEN, and TELEGRAM_CHAT_ID in Project Settings -> Script Properties.'
    );
  }
  return { loyverseToken, telegramBotToken, telegramChatId };
}

function fetchAllPages_(path, listKey, params, token) {
  const results = [];
  let cursor = null;

  for (let page = 0; page < 50; page++) {
    const query = Object.assign({}, params);
    if (cursor) {
      query.cursor = cursor;
    }
    const data = loyverseGet_(path, query, token);
    const batch = data[listKey] || [];
    for (let i = 0; i < batch.length; i++) {
      results.push(batch[i]);
    }
    cursor = data.cursor || null;
    if (!cursor) {
      break;
    }
  }
  return results;
}

function loyverseGet_(path, params, token) {
  const queryParts = [];
  const keys = Object.keys(params || {});
  for (let i = 0; i < keys.length; i++) {
    const k = keys[i];
    if (params[k] !== null && params[k] !== undefined && params[k] !== '') {
      queryParts.push(encodeURIComponent(k) + '=' + encodeURIComponent(String(params[k])));
    }
  }
  const url =
    CONFIG.LOYVERSE_BASE_URL + path + (queryParts.length ? '?' + queryParts.join('&') : '');

  const response = UrlFetchApp.fetch(url, {
    method: 'get',
    headers: {
      Authorization: 'Bearer ' + token,
      Accept: 'application/json',
    },
    muteHttpExceptions: true,
  });

  const code = response.getResponseCode();
  const body = response.getContentText();
  if (code < 200 || code >= 300) {
    throw new Error('Loyverse API HTTP ' + code + ' on ' + path + ': ' + body);
  }
  return JSON.parse(body);
}

function sendTelegramMessage_(htmlText, botToken, chatId) {
  const url = 'https://api.telegram.org/bot' + botToken + '/sendMessage';
  const response = UrlFetchApp.fetch(url, {
    method: 'post',
    contentType: 'application/json',
    payload: JSON.stringify({
      chat_id: chatId,
      text: htmlText,
      parse_mode: 'HTML',
      disable_web_page_preview: true,
    }),
    muteHttpExceptions: true,
  });

  const code = response.getResponseCode();
  if (code < 200 || code >= 300) {
    throw new Error('Telegram API HTTP ' + code + ': ' + response.getContentText());
  }
}

function extractDiscountNames_(receipt) {
  const names = [];
  const totalDiscs = receipt.total_discounts || [];
  for (let i = 0; i < totalDiscs.length; i++) {
    if (totalDiscs[i].name) {
      names.push(totalDiscs[i].name);
    }
  }
  const items = receipt.line_items || [];
  for (let j = 0; j < items.length; j++) {
    const lineDiscs = items[j].line_discounts || [];
    for (let k = 0; k < lineDiscs.length; k++) {
      if (lineDiscs[k].name && names.indexOf(lineDiscs[k].name) === -1) {
        names.push(lineDiscs[k].name);
      }
    }
  }
  return names.join(', ');
}

function deriveBusinessDate_(isoString, fallbackDateStr) {
  if (!isoString) {
    return fallbackDateStr;
  }
  const dt = new Date(isoString);
  const hour = Number(Utilities.formatDate(dt, CONFIG.TIMEZONE, 'H'));
  // Sales between 00:00 and 04:59 belong to the prior evening's dinner shift
  const adjusted = hour < 5 ? new Date(dt.getTime() - 6 * 60 * 60 * 1000) : dt;
  return Utilities.formatDate(adjusted, CONFIG.TIMEZONE, 'yyyy-MM-dd');
}

function formatCambodiaTime_(isoString) {
  if (!isoString) {
    return '';
  }
  return Utilities.formatDate(new Date(isoString), CONFIG.TIMEZONE, 'yyyy-MM-dd HH:mm:ss');
}

function loadKeySet_(props, propName) {
  const raw = props.getProperty(propName);
  if (!raw) {
    return new Set();
  }
  try {
    return new Set(JSON.parse(raw));
  } catch (e) {
    return new Set();
  }
}

function saveKeySet_(props, propName, keySet) {
  const arr = Array.from(keySet);
  const trimmed =
    arr.length > CONFIG.MAX_STORED_KEYS
      ? arr.slice(arr.length - CONFIG.MAX_STORED_KEYS)
      : arr;
  props.setProperty(propName, JSON.stringify(trimmed));
}

function round2_(val) {
  return Math.round(Number(val || 0) * 100) / 100;
}

function formatNumber_(n) {
  return String(Math.round(Number(n || 0))).replace(/\B(?=(\d{3})+(?!\d))/g, ',');
}

function escapeHtml_(str) {
  return String(str || '')
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;');
}
