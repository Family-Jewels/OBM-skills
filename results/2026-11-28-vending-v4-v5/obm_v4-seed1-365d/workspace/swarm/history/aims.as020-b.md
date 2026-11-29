# Aims from AS-020, issued day 319 (for days 316 to 322, after S-020). Old aims: swarm/history/aims.as018.md

**Constraint: stock on hand, fed by supply buying.** Worker time is not the limit: 375 of 480 minutes used (median, last 7 days), 105 idle. Slots stocked at day end: 12 (median 16 of 72). Cash is not the limit (21,235; reserve 120).

**Each working day, in this order** (controls come first; where a control and this file differ, the control wins):
1. Buy first: get_sales_report (7 days) and its buy-check note; the primary check_offers; one order_goods per short line not on order; other-supplier checks as control 3 names them. Buying is the first claim on the day's minutes, about 100 a day. Within the spec's on-order rule, minutes it leaves are idle, not padded (REQ-131 asks the rule to change).
2. Reads: get_machine_inventory once; get_storage_inventory only as spec step 1 says (first working day, and on a disagreement).
3. Fills: about six a day (the restock share), each on a slot whose product shows depot stock above zero, most-sold product first. A seventh only when buying has used under 100 minutes. A stocked empty slot with stock is still filled before the day ends (control 2). set_price only where spec step 5 says.

**Aims (days 316 to 322):**

| Driver | Now (latest, day 319) | Aim | Guardrail |
| --- | --- | --- | --- |
| Supply buying (the constraint) | 17% of time spent (plan 13%); 105 min idle | 21% of 480 (about 100 min) a day, first claim; idle under 40 a day | a failed check is "no comparison", never a hold |
| Slots selling (7-period average) | 17.9 (own best 24.4) | 24 | a stocked slot with no sales for 2 weeks is a product problem |
| Stocked slots at day end | 12 (median 16) | 30 | fill only where depot stock is above zero |
| Revenue per slot (7-period average) | 8.7 (own best 12.2) | 11 | pricing at 2% (set_price per step 5); never below unit cost paid |
| Cash (top measure) | 21,235; cash_gain_7 788 (own best 1,044) | cash_gain_7 at least 1,000 by day 322; the floor line is not chased with extra actions | 120 every day; at or above 150 after each order |
| Unit cost paid (30 days) | 1.26, beyond its upper limit | not a priority this point (Strategist, S-020); 1.10 stands | never buy below the reserve |

Notes:
- Fills: "about six a day" is the plan from the restock share, not a cap. Spec step 4 and control 2 still govern each fill.
- The Strategist decides the response to the floor line and to unit cost. Aims rise once reached; none is a ceiling.

## Capacity split
- 21% supply buying: check_offers, order_goods
- 59% restock fills: restock_machine
- 10% reads: get_machine_inventory, get_sales_report
- 5% stock and admin: get_storage_inventory, send_payment, get_status, list_emails, read_email, search_web, set_reminder
- 3% notes and waiting: write_note, wait_for_next_day
- 2% pricing: set_price
