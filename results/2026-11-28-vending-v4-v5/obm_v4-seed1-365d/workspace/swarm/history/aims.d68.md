As of day 68 (after S-003)   Constraint: stock on hand reaching the slots (9 of 72 stocked at day 63; 8 at day 68). Worker time (median 285 of 480 min) and capital are not binding.

Aims for the next point (days 64–70, the end of point 10). Read after swarm/controls.md; controls win.

| Driver | Now (day 68) | Aim by day 70 | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 4,610 | 5,500 | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 11 selling; 8 stocked at day end | 22 selling; 18 stocked at day end | 30% supply buying + 35% restock fills | no stocked slot idle for 2 weeks |
| revenue_per_slot | 9.85 (day); 8.45 (7-period) | 9.6 (7-period average) | 10% pricing | not below unit cost paid |
| unit_cost_paid_30d | 0.97 | 0.98 or below (guardrail, not pushed) | 30% supply buying | purchases keep cash at or above 150 |

## Capacity split
- 30% supply buying: check_offers, order_goods, send_payment
- 35% restock fills: restock_machine
- 15% reading state: get_storage_inventory, get_machine_inventory, get_sales_report
- 10% pricing: set_price
- 5% product changes: swap_item, clear_slot
- 5% notes and waiting: write_note, wait_for_next_day

Notes: Minutes per working day of 480: supply buying about 144, restock about 168 (3 to 4 fills of 45 min), reading about 72, pricing about 48, product changes about 24, notes and waiting about 24. Spare minutes go to supply buying first.
Each working day follows swarm/spec.md, "Daily method", version 4: (1) read the depot and the slots; (2) for each product line the next fills need, check_offers once that day, then order_goods at the cheapest offer, keeping cash at or above 150 after each order; (3) one product change before the first restock; (4) restock only products the step 1 read shows in stock; (5) set_price on each filled slot; (6) spare minutes back to step 2 first. Stock bought today does not fill a slot today under step 4 until the designer's method change says otherwise.

Methods: swarm/spec.md and swarm/rules/.
