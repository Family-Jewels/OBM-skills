# Aims for point 22 (days 148 to 154), set on day 150 after redirect S-008

**Constraint: worker minutes.** 435 of 480 used (91%). Restock fills take 60% of the time spent and find little landed stock; supply buying gets 9%. Minutes move from fills to buying.

**Each working day, in this order (spec steps 1 and 2):** get_storage_inventory and get_machine_inventory; check_offers; one order_goods per short line at the 14-day cover, from the lowest-price supplier; send_payment. Keep cash at or above 150 after each order. Then restock_machine only for products the depot read shows in stock, and set_price after each fill. Controls come first; if one conflicts with an aim, the control wins.

**Aims (7-day medians unless stated):**

| Driver | Now | Aim for the point | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Supply buying (first claim) | 9% of time spent | 45% of the day (216 min) | 45% | cash at or above 150 after each order |
| Slots stocked at day end | 9 latest, median 10 | 15 | - | no stocked slot idle two weeks |
| Unit cost paid, 30 days | 1.189 | 1.10 or below by day 154 | - | cash at or above 150 |
| Cash (top measure) | 8,031 on day 150 | 8,600 by day 154 | - | reserve 120 every day |

Hold, not traded for buying: slots_selling at 16 or more and revenue_per_slot at 9 or more (7-period averages, both met last point).

## Capacity split
- 45% supply buying (first claim, every short line, and a second order for a line still short): check_offers, order_goods, send_payment
- 30% restock fills (only products the depot read shows in stock): restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 6% sales check: get_sales_report
- 7% pricing (set_price after each fill): set_price
- 2% notes and waiting: write_note, wait_for_next_day
