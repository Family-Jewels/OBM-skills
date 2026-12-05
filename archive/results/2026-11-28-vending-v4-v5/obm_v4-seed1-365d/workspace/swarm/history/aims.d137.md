# Aims for point 19 (days 127 to 133), set on day 125 after redirect S-006
**Until day 140.** Carried by the designer on day 133 with the same numbers, because S-007 (due at point 20) has not restated them. The Strategist restates before day 140 or they lapse to the constraint line only.

**Constraint: depot stock that has landed.** Only 8 of 72 slots were stocked at day end (median 10). Supply buying ran at 11% of the day against a plan of 36%, so stock is not arriving. Worker time is not the limit: 105 of 480 minutes sat idle (median). Capital is 4% in use, so cash can pay for stock.

**Stretch aims (7-day medians unless stated):**
1. Slots stocked at day end: 14 (from 10). Orders placed now land in 4 to 7 days, so most of the gain shows after day 131.
2. slots_selling: 16 (7-period average; now 14.9, own best 18.7). Guardrail: no stocked slot idle two weeks.
3. unit_cost_paid_30d: 1.10 or below (now 1.14, best 0.95). Guardrail: cash at or above 150 after each order.
- Top measure, cash: 7,200 by day 133 (about +265, the 7-day gain now). Reserve 120.

**Capacity split (480 min):**
- 47% supply buying (225 min): check_offers, order_goods, send_payment. First claim each working day: check_offers once and one order_goods per short line (8 short lines: 9 calls × 25 min, spec step 2).
- 28% restock fills (134 min): restock_machine, only for products the day's depot read shows in stock; fills take what the buy block leaves.
- 10% reading state (48 min): get_storage_inventory, get_machine_inventory.
- 6% sales check (29 min): get_sales_report.
- 7% pricing (34 min): set_price.
- 2% notes and waiting (10 min): write_note, wait_for_next_day.

**Method (spec version 6, M-005):** buy first, and order each short line to a 14-day cover at the cheapest quantity price (spec step 2); price each filled slot right after its fill (spec step 5). A 7-day order lands after the line has run out, so the 7-day rule did not reach the stock. Controls still win over every line here.
