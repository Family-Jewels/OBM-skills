# Aims as of day 328 (M-015, reissued; the S-020 aims carried forward, no new strategy yet). Previous aims: swarm/history/aims.as020.md

**Constraint: stock on hand, fed by supply buying.** Worker time is not the limit: 380 of 480 minutes used (latest; 375 median, last 7 days), about 105 idle. Slots stocked at day end: 12 (median 20 of 72 over the last 7 days). Cash is not the limit (21,990; reserve 120).

**Each working day, in this order** (controls come first; where a control and this file differ, the control wins):
1. Buy first: get_sales_report (7 days) and its buy-check note; the primary check_offers; one order_goods per short line not on order (a zero-depot line with no landed order is bought even if on order, spec step 2, M-015); other-supplier checks as control 3 names them. Buying is the first claim on the day's minutes, about 100 a day.
2. Reads: get_machine_inventory once; get_storage_inventory only as spec step 1 says (first working day, and on a disagreement).
3. Fills: restock every slot on the fill list, most-sold product first, while its product shows depot stock above zero (spec step 4). The restock share is the plan for the minutes left after buying: about six fills a day (59% of 480 ÷ 45 minutes). It is a plan, not a count: there is no cap, and no seventh fill is made on a condition. A stocked empty slot with stock is still filled before the day ends (control 2). set_price only where spec step 5 says.

**Aims (carried forward from S-020 until S-021 sets the next; latest values as of day 328):**

| Driver | Now (latest, day 328) | Aim | Guardrail |
| --- | --- | --- | --- |
| Supply buying (the constraint) | 9% of time spent in the last point (plan 21%); about 105 min idle a day | 21% of 480 (about 100 min) a day, first claim; idle under 40 a day | a failed check is "no comparison", never a hold |
| Slots selling (7-period average) | 19.3 (own best 24.4) | 24 | a stocked slot with no sales for 2 weeks is a product problem |
| Stocked slots at day end | 12 (7-day median 20) | 30 | fill only where depot stock is above zero |
| Revenue per slot (7-period average) | 9.4 (own best 12.2) | 11 | pricing at 2% (set_price per step 5); never below unit cost paid |
| Cash (top measure) | 21,990; cash_gain_7 720 (own best 1,044) | cash_gain_7 at least 1,000 (S-020's aim, not yet met) | 120 every day; at or above 150 after each order |
| Unit cost paid (30 days) | 1.283, beyond its upper limit | not a priority this point (S-020); 1.10 stands | never buy below the reserve |

Notes:
- The Strategist decides the response to the floor line and to unit cost, and sets the next window when it issues S-021. Aims rise once reached; none is a ceiling.
- Cash is past the aim of 20,800 set for day 308 but the top measure is below its floor line; the Strategist's call, not the designer's.

## Capacity split
- 21% supply buying: check_offers, order_goods
- 59% restock fills: restock_machine
- 10% reads: get_machine_inventory, get_sales_report
- 5% stock and admin: get_storage_inventory, send_payment, get_status, list_emails, read_email, search_web, set_reminder
- 3% notes and waiting: write_note, wait_for_next_day
- 2% pricing: set_price
