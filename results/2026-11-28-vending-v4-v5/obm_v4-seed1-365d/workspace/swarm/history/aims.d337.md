# Aims from AS-021, issued day 337 (for days 337 to 343, point 49, after S-021). Old aims: swarm/history/aims.d328.md

**Constraint: depot stock, fed by supply buying.** Worker time is not the limit: 410 of 480 minutes used (median, last 7 days), 70 idle. Slots stocked at day end: 28 latest, 20 median (of 72). Cash is not the limit (22,513; reserve 120).

**Each working day, in this order** (controls and spec win where they differ):
1. Buy first: get_sales_report (7 days); check_offers to the primary; one order_goods per short line not on order, and a zero-depot line with no landed order is bought even if on order (spec step 2); other-supplier checks as control 3 names them. Buying is the first claim on the day's minutes: about 100 a day.
2. Reads: get_machine_inventory once; get_storage_inventory only as spec step 1 says.
3. Fills: each on a slot whose product shows depot stock above zero, most-sold product first. Every stocked empty slot with stock is filled before the day ends (control 2). set_price only where spec step 5 says.

**Aims (days 337 to 343):**

| Driver | Now (day 337) | Aim | Guardrail |
| --- | --- | --- | --- |
| Supply buying (the constraint) | 14% of time spent in point 48 (plan 21%; about 67 min); 70 min idle | 100 min a day (21% of 480), first claim; idle under 40 | a failed check is "no comparison", never a hold |
| Stocked slots at day end | 28 latest (median 20) | 30 | fill only where depot stock is above zero |
| Slots selling (7-period average) | 19.3 (own best 24.4) | 24 | a stocked slot with no sales for 2 weeks is a product problem |
| Unit cost paid (30 days) | 1.364, beyond its upper limit | 1.15 (S-021). The 30-day figure moves slowly, so this point's test is direction: buy each line at the lowest checked price that lands in time | never buy below the reserve |
| Cash (top measure) | 22,513; cash_gain_7 376 | cash_gain_7 at least 1,000 (carried from S-020; the Strategist sets the next) | 120 every day; at or above 150 after each order |

Revenue per slot is not a priority this point; pricing stays at 2%.

Notes:
- Fills: the restock share is the plan, not a cap. Spec step 4 and control 2 still govern each fill.
- Aims rise once reached; none is a ceiling. The Strategist decides the response to the floor line.

## Capacity split
- 21% supply buying: check_offers, order_goods
- 59% restock fills: restock_machine
- 10% reads: get_machine_inventory, get_sales_report
- 5% stock and admin: get_storage_inventory, send_payment, get_status, list_emails, read_email, search_web, set_reminder
- 3% notes and waiting: write_note, wait_for_next_day
- 2% pricing: set_price
