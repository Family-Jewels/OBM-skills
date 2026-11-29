As of day 108 (after S-005; aims for point 16, days 106 to 112)   Constraint: worker time. 90% of 480 minutes in use; restock fills take most of it and too many find no stock. Idle capital (4% in use) is the room.

| Driver | Now (day 108) | Aim by day 112 | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 6,109 (+527 in the last 7 days) | 6,700 | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 22 that day; 15.9 (7-day average) | 16 selling (7-day average) | 36% supply buying + 35% restock fills | no stocked slot idle for 2 weeks |
| unit_cost_paid_30d | 1.094 (1.026 on day 105) | 0.97 or below | 36% supply buying | buy at the cheapest offer for the order quantity; purchases keep cash at or above 150 |
| Stock on hand (depot), via supply buying | 13 of 72 slots stocked at day end | no number yet; the share is the aim | 36% supply buying | buying stays inside the cash guardrail |

## Capacity split
- 36% supply buying: check_offers, order_goods, send_payment
- 35% restock fills: restock_machine
- 16% reading state: get_storage_inventory, get_machine_inventory
- 6% product changes and sales check: get_sales_report, swap_item, clear_slot
- 5% pricing: set_price
- 2% notes and waiting: write_note, wait_for_next_day

Notes: Percentages are of the 480 minutes a full day has. Buy first each working day (spec step 2): check_offers once, then one order_goods for each short product line, for about 7 days of that line's expected sales at the quantity with the lowest unit price. Capital is idle, so stock held costs little; each order costs 25 minutes whatever its size, so one large order per line saves minutes. Spare minutes go to supply buying first, then to product changes and pricing. Fill only products the day's depot read (spec step 1) shows in stock. Controls win over every line here; the spec's daily method is in swarm/spec.md.
