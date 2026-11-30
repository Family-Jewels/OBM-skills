# Aims for point 24 (days 162 to 168), set on day 166 after redirect S-009. Until day 168.

**Constraint: worker minutes.** 460 of 480 used (96%, 7-day median). Restock fills take 60% of the time spent; supply buying 9%. Minutes move from fills to buying, and buying is the first claim each day.

**Each working day, in this order (spec steps 1 to 3):** get_storage_inventory and get_machine_inventory; get_sales_report with days 7 and by_product; check_offers; the buy-check note; one order_goods per short line not on order (14-day cover, lowest-price supplier at that quantity); send_payment. Keep cash at or above 150 after each order. Then get_sales_report with days 3 (step 3) and the product change or note; restock_machine only for products the depot read shows in stock; set_price after each fill. Controls come first; if one conflicts with an aim, the control wins.

**Short line:** a product whose depot stock in the step 1 read is below its units sold in the last 7 days (spec step 2).

**Aims (7-day medians unless stated):**

| Driver | Now (day 166) | Aim for the point | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Supply buying (first claim) | 9% of time spent | The rule's demand: 25 min × (1 + short lines not on order), planned at 20% of the day (about 96 min) | 20% | cash at or above 150 after each order |
| Slots stocked at day end | 5 at day 166; 7-day median 11 | 14 | - | no stocked slot idle two weeks |
| Unit cost paid, 30 days | 1.21 | 1.10 or below by day 168, buying at the lowest-price supplier for the order quantity | - | cash at or above 150 |
| Cash (top measure) | 9,525 on day 166 | 9,700 by day 168 | - | reserve 120 every day |

Hold, not traded for buying: slots_selling at 16 or more (7-period average, now 15.1) and revenue_per_slot at 9 or more (7-period average, now 11.4).

**Notes:** Buying is the rule's demand, not a quota. If short lines need more than 20% of the day, buy them all first; the Pursuit table will show the excess. Spare minutes go to a second order for a short line still short (inside buying), then to fills and pricing. Do not end the day while a stocked slot is empty or unpriced.

## Capacity split
- 20% supply buying (first claim, every short line, and a second order for a line still short): check_offers, order_goods, send_payment
- 50% restock fills (only products the depot read shows in stock): restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 6% sales check: get_sales_report
- 7% pricing (set_price after each fill): set_price
- 2% notes and waiting: write_note, wait_for_next_day
