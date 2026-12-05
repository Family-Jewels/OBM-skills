# Aims from S-012, reissued on day 208 by AS-012 (for days 209 to 217). Old aims: swarm/history/aims.d192.md

**Constraint: worker minutes spent on fills before buying.** Buying was 10% of time spent last point against 25% aimed; restock fills 63%. Stocked slots 10 on day 208 (median 16). Next week's fills depend on today's buying, so buy first. Cash is not the limit.

**Each working day:** follow spec steps 1 to 7 as written. The buy block comes first: every short line not on order gets check_offers and order_goods before any restock_machine. Buy at least 25% of the day (about 120 min); if short lines need more, buy them all first. Keep cash at or above 150 after each order. One get_sales_report a day. Controls come first.

**Aims (for days 209 to 217):**

| Driver | Now | Aim | Guardrail |
| --- | --- | --- | --- |
| Supply buying (first claim, every short line before any fill) | 10% of time spent (last point) | at least 25% of the day (about 120 min) on every working day | cash at or above 150 after each order |
| Slots stocked at day end | 10 (day 208) | 16 by day 217 (the median) | stock on hand is the limit; no stocked slot idle two weeks |
| Revenue per slot (7-period average) | 8.76 (day 208) | 10 by day 217 | not below unit cost paid |
| Cash (top measure) | 12,802 (day 208) | 13,000 by day 210 (S-012); 13,900 by day 217 | reserve 120 every day |

Standing, not a priority this point: unit cost paid (30 days), 1.212 on day 208; aim 1.10 or below, buying at the lowest-price supplier for the order quantity.

## Capacity split
- 25% supply buying: check_offers, order_goods
- 51% restock fills: restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 5% sales check: get_sales_report
- 7% pricing: set_price
- 2% notes and waiting: write_note, wait_for_next_day
