# Aims for point 26 (days 176 to 182), set on day 180 after redirect S-010. Until day 182.

**Constraint: worker minutes, and stock on hand.** 440 of 480 used (7-day median), so 92% in use. Restock fills take 58% of the time spent; supply buying 9%. Fills draw on landed depot stock, which arrives 4 to 7 days after an order, so today's buying sets next week's fills.

**Each working day, in this order (spec steps 1 to 6):**
1. get_storage_inventory and get_machine_inventory.
2. get_sales_report with days 7 and by_product; check_offers; the buy-check note with each short line's status; one order_goods per short line not on order (14-day cover, lowest-price supplier at that quantity). Keep cash at or above 150 after each order.
3. get_sales_report with days 3 before the first restock_machine; then a product change or a note.
4. restock_machine only for products the step 1 read shows in stock.
5. set_price right after each fill.
6. Spare minutes: a second order for a short line still short, then fills and pricing. Do not end the day with a stocked slot empty or unpriced.

Controls come first; if one conflicts with an aim, the control wins.

**Aims (7-day medians unless stated):**

| Driver | Now (day 180) | Aim for the point | Share of the day | Guardrail |
| --- | --- | --- | --- | --- |
| Supply buying (first claim) | 9% of time spent | 25 min × (1 + short lines not on order): 21% at 3 short lines | 21% | cash at or above 150 after each order |
| Slots_selling (7-period average) | 14 on day 180 | 16 | - | a stocked slot with no sales for 2 weeks is a product problem |
| Slots stocked at day end | 12 | 15 | - | no stocked slot idle two weeks |
| Unit cost paid, 30 days | 1.136 | 1.10 or below, buying at the lowest-price supplier for the order quantity | - | never buy below the reserve |
| Cash (top measure) | 10,702 on day 180 | 11,000 by day 182 | - | reserve 120 every day |

Hold, not traded for buying: revenue_per_slot at 9 or more (7-period average; 9.41 on day 180).

**Notes:** Buying is the rule's demand, not a quota. If short lines need more than 21% of the day, buy them all first; the Pursuit table will show the excess. Do not let fills or reads take the buy block's minutes before the order step is done.

## Capacity split
- 21% supply buying (first claim, every short line, and a second order for a line still short): check_offers, order_goods
- 50% restock fills (only products the depot read shows in stock): restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 10% sales check (days 7, then days 3): get_sales_report
- 7% pricing (set_price after each fill): set_price
- 2% notes and waiting: write_note, wait_for_next_day
