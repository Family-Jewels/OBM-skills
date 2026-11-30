# Aims for point 23 (days 155 to 161): S-008's aims carried by M-006 (day 154) until S-009 restates them

**Constraint: worker minutes.** 435 of 480 used (91%) at point 22. Restock fills take 60% of the time spent and find little landed stock; supply buying gets 9%. Minutes move from fills to buying, and the buy block now counts its own calls (see the split).

**Each working day, in this order (spec steps 1, 2 and 3):** get_storage_inventory and get_machine_inventory; get_sales_report with days 7 and by_product; check_offers for each supplier and quantity not checked this week; one order_goods per short line not on order, at the 14-day cover, from the lowest-price supplier; write each order's day and due day in the note; get_sales_report with days 3 and by_product (step 3); then restock_machine only for products the depot read shows in stock, and set_price after each fill. Controls come first; if one conflicts with an aim, the control wins.

**Aims (7-day medians unless stated):**

| Driver | Now | Aim | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Supply buying (order step) | 9% of time spent | 47% of the day (225 min at 8 short lines) | 47% | cash at or above 150 after each order |
| Slots stocked at day end | 9 latest, median 10 | 15 | - | no stocked slot idle two weeks |
| Unit cost paid, 30 days | 1.189 | 1.10 or below by day 161 | - | cash at or above 150 |
| Cash (top measure) | 8,031 on day 150 | 8,600 by day 161 | - | reserve 120 every day |

S-008's aims were for days 148 to 154. They are carried to day 161 with the same numbers until S-009 restates them. Hold, not traded for buying: slots_selling at 16 or more and revenue_per_slot at 9 or more (7-period averages, both met last point).

## Capacity split
- 47% supply buying (order step: check_offers, and one order_goods per short line not on order, 25 min each; 225 min at 8 short lines, the planning count): check_offers, order_goods
- 10% sales check (the 7-day read of the order step and the 3-day read of step 3, 25 min each): get_sales_report
- 10% reading state (50 min): get_storage_inventory, get_machine_inventory
- 28% restock fills (only products the depot read shows in stock; the minutes the day leaves after the buy block, about three fills): restock_machine
- 3% pricing (set_price after each fill, 5 min): set_price
- 2% notes and waiting: write_note, wait_for_next_day

Notes: the split is the order step's minutes plus the reads, derived each day from the call counts in spec step 2 (25 min × (1 + short lines not on order), plus the 7-day and 3-day reads). When the day's short-line count differs from 8, the buy share moves by 25 min per line, and the fill share takes the difference.
