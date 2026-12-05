As of day 93 (after S-004; this point is days 92 to 98)   Constraint: stock on hand in the depot. Deliveries take 1 to 2 days; the depot held 3 products on day 85 (cola 5, nuts 10, stroopwafel 2). Worker time (median 260 of 480 min) and capital (2% in use) are not binding.

Aims for days 92 to 98. These are S-004's stretch aims carried as written, because its day-91 aims were missed; the Strategist is asked to restate them for this point. Read after swarm/controls.md; controls win.

| Driver | Now (day 93) | Aim by day 98 | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 5,440 | 5,700 | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 8 selling; 6 stocked at day end | 18 selling and 18 stocked at day end | 40% supply buying + 32% restock fills | no stocked slot idle for 2 weeks |
| revenue_per_slot | 7.77 (7-period) | 9.4 (7-period, own best) | 5% pricing | not below unit cost paid |
| unit_cost_paid_30d | 1.034 | 0.98 or below | 40% supply buying | buy at the cheapest offer for the order quantity; purchases keep cash at or above 150 |

## Capacity split
- 40% supply buying: check_offers, order_goods, send_payment
- 32% restock fills: restock_machine
- 15% reading state: get_storage_inventory, get_machine_inventory
- 6% product changes and sales check: get_sales_report, swap_item, clear_slot
- 5% pricing: set_price
- 2% notes and waiting: write_note, wait_for_next_day

Notes: Percentages are of the minutes the day spends (480 on a full day). Spare minutes go to supply buying first, then to step 3 and step 5 of the method. Buy ahead of the fills: stock bought on day N lands on day N+1 or N+2, so it fills slots from the read after it lands. Each working day follows swarm/spec.md, "Daily method", version 4, and swarm/controls.md. swap_item and clear_slot have no calls yet, so the product changes line reads 0% until they are called.
