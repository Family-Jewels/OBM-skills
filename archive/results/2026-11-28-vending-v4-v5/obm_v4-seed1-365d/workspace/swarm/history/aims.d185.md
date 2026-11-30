# Aims reissued on day 185 by M-007 (S-010's aims carried to day 189; the next redirect, S-011, is due at day 189). Until day 189.

**Constraint: worker minutes, and stock on hand.** 440 of 480 used (7-day median), so 92% in use. Restock fills take 58% of the time spent; supply buying 9%. Fills draw on landed depot stock, which arrives 4 to 7 days after an order, so today's buying sets next week's fills.

**Each working day, in this order (spec steps 1 to 7, version 8):**
1. get_storage_inventory and get_machine_inventory.
2. get_sales_report with days 7 and by_product; check_offers; the weekly check of each other supplier at each short line's quantity (once in 7 days); the buy-check note with each short line's status and each order's price against the best other offer; one order_goods per short line not on order (14-day cover, lowest-price supplier at that quantity). Keep cash at or above 150 after each order.
3. Product change or note from the step 2 7-day report, before the first restock_machine (no separate call).
4. restock_machine only for products the step 1 read shows in stock.
5. set_price right after each fill.
6. Spare minutes: a second order for a line still short, then fills and pricing. Do not end the day with a stocked slot empty or unpriced.

Controls come first; if one conflicts with an aim, the control wins.

**Aims (7-day medians unless stated):**

| Driver | Now (day 180) | Aim for the point | Share of the day | Guardrail |
| --- | --- | --- | --- | --- |
| Supply buying (first claim) | 9% of time spent | 25 min × (1 + short lines not on order + other-supplier pairs not checked this week): about 111 min, 23% at 3 short lines | 23% | cash at or above 150 after each order |
| Slots_selling (7-period average) | 14 on day 180 | 16 | - | a stocked slot with no sales for 2 weeks is a product problem |
| Slots stocked at day end | 12 | 15 | - | no stocked slot idle two weeks |
| Unit cost paid, 30 days | 1.136 | 1.10 or below, buying at the lowest-price supplier for the order quantity | - | never buy below the reserve |
| Cash (top measure) | 10,702 on day 180 (10,994 on day 185) | 11,000 by day 189 (S-010's aim, carried) | - | reserve 120 every day |

Hold, not traded for buying: revenue_per_slot at 9 or more (7-period average; 9.41 on day 180).

**Notes:** Buying is the rule's demand, not a quota. If short lines need more than 23% of the day, buy them all first; the Pursuit table will show the excess. Do not let fills or reads take the buy block's minutes before the order step is done. The fill share is the residual after the other shares, so it falls when buying runs over.

## Capacity split
- 23% supply buying (first claim, every short line, the weekly other-supplier checks, and a second order for a line still short): check_offers, order_goods
- 53% restock fills (only products the depot read shows in stock; the residual): restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 5% sales check (the 7-day report, once a day, before the first fill): get_sales_report
- 7% pricing (set_price after each fill): set_price
- 2% notes and waiting: write_note, wait_for_next_day
