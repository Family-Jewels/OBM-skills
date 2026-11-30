# Aims from S-011, reissued on day 192 by AS-011 (for days 193 to 203; the next redirect is due at day 196). Old aims: swarm/history/aims.d185.md

**Constraint: worker minutes spent on buying, which gates depot stock.** 440 of 480 minutes used. Supply buying 9% of time spent against 23% planned; the sales check took 12% against 5% planned (a second get_sales_report in a day). Restock fills take 57%. Stocked slots fell to 11 on day 192 (median 15). Fills draw only on stock that has landed, which arrives 4 to 7 days after an order, so today's buying sets next week's fills. Cash is not the limit.

**Each working day, in this order (spec steps 1 to 7, version 8):**
1. get_storage_inventory and get_machine_inventory.
2. get_sales_report (days 7, by_product) once, then check_offers; the buy-check note with each short line's status; one order_goods per short line not on order, before any restock_machine. Keep cash at or above 150 after each order.
3. Product change or note from that 7-day report, before the first restock_machine. No second sales report in the day.
4. restock_machine only for products the step 1 read shows in stock.
5. set_price right after each fill.
6. Spare minutes: a second order for a line still short, then fills and pricing. Do not end the day with a stocked slot empty or unpriced.

Controls come first; if one conflicts with an aim, the control wins.

**Aims (for the next point):**

| Driver | Now | Aim | Share of the day | Guardrail |
| --- | --- | --- | --- | --- |
| Supply buying (first claim, every short line before any fill) | 9% of time spent (day 189 Pursuit) | at least 20% of the day (about 96 min) on every working day | 20% | cash at or above 150 after each order; each order's price against the best other offer checked this week |
| Slots stocked at day end | 11 (day 192) | 15 by day 196; 22 by day 203 | - | stock on hand is the limit; no stocked slot idle two weeks |
| Revenue per slot (7-period average) | 8.5 (day 189) | 10 by day 196 | - | not below unit cost paid |
| Cash (top measure) | 11,497 (day 192) | 12,050 by day 196 | - | reserve 120 every day |

Standing, not a priority this point: unit cost paid (30 days), 1.197 on day 192; aim 1.10 or below, buying at the lowest-price supplier for the order quantity.

**Notes:** The buy block is the rule's demand, not a quota: if short lines need more than 20% of the day, buy them all first. The 11 points moved to buying come from reading state, the second sales report, notes and other actions; fills stay the residual at 57%. Do not let a fill or a read take the buy block's minutes before the order step is done.

## Capacity split
- 20% supply buying: check_offers, order_goods
- 57% restock fills: restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 5% sales check: get_sales_report
- 6% pricing: set_price
- 2% notes and waiting: write_note, wait_for_next_day

Methods: swarm/spec.md and swarm/rules/.
