# Aims from AS-022, issued day 354 (for days 355 to 364, the last two points; old: swarm/history/aims.d337.md)

**Constraint: depot stock, fed by supply buying.** Buying ran at 12% of time spent (plan 21%). 70 minutes a day sit idle. Slots stocked at day end: 24 (of 72). Cash is not the limit (23,893; reserve 120).

**Horizon:** 11 days left. Stock still in the depot on day 365 earns nothing. From day 358, buy only what lands by day 363 and can sell before day 365.

**Each working day, in this order** (controls and spec win where they differ):
1. Buy first: get_sales_report (7 days); check_offers to the primary; one order_goods per short line not on order (zero-depot lines with no landed order are bought even if on order); other-supplier checks as control 3 names them. Buying is the first claim on the day's minutes.
2. Reads: get_machine_inventory once; get_storage_inventory only as spec step 1 says.
3. Fills: each on a slot whose product shows depot stock above zero, most-sold product first. Every stocked empty slot with stock is filled before the day ends (control 2). set_price only where spec step 5 says.
4. Spare minutes: go back to step 1 for a second order if cash allows. Do not pad with reads or notes.

**Aims (days 355 to 364):**

| Driver | Now (day 354) | Aim | Guardrail |
| --- | --- | --- | --- |
| Supply buying (the constraint) | 12% of time spent (about 58 min); 70 min idle | 100 min a day, first claim; idle under 40 | a failed check is "no comparison", never a hold |
| Stocked slots at day end | 24 | 30 | fill only where depot stock is above zero |
| Slots selling (7-period average) | 19.6 (own best 24.4) | 24 | a stocked slot with no sales for 2 weeks is a product problem |
| Unit cost paid (30 days) | 1.315 | 1.30 | never buy below the reserve |
| Cash_gain_7 (top measure's weekly gain) | 500 | 1,000 | 120 every day; at or above 150 after each order |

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
