As of day 26 (after S-001)   Constraint: stock on hand reaching the slots (depot stock). Worker time (median 215 of 480 min, 265 idle) and capital (cash 1,851; reserve 120) are not binding.

| Driver | Now (day 26) | Aim for the next point (days 29–35) | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 1,851 (day 28 floor 1,644 and aim 1,766 already met) | 2,050 by day 35 (aim line; floor 1,776) | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 16 selling; 11 stocked at day end | 30 selling by day 35, each with stock on hand | 25% restock + 20% product changes | a stocked slot with no sales for 2 weeks is a product problem |
| revenue_per_slot | 8.48 (7-period); 13.0 on day 26 alone | 9.0 (7-period average), above own best 8.75 | 10% pricing | not below unit cost paid |
| unit_cost_paid_30d | 1.028 (0.983 on day 24) | 0.98 or below by day 35 | 35% supply buying | purchases keep cash at or above 150 |

## Capacity split
- 35% Supply buying: check_offers, order_goods, send_payment, search_web, list_emails, read_email
- 25% Restock fills: restock_machine
- 20% Product changes: swap_item, clear_slot
- 10% Pricing: set_price
- 5% Reading state: get_status, get_machine_inventory, get_storage_inventory, get_sales_report, get_marketing_report
- 5% Notes and waiting: write_note, read_notes, set_reminder, wait_for_next_day

Notes: Each working day: (1) read the depot (get_storage_inventory) and the slots (get_machine_inventory); (2) before any order_goods that day, call check_offers and order at the quantity it shows as cheapest (offers change every 7 days and order_goods has no price preview); keep cash at or above 150 after the order; (3) buy ahead so depot stock covers the next fills; (4) restock only slots that depot stock can fill: check the depot first, since a fill with no stock is wasted minutes; (5) swap or clear any slot with no sales for 3 days, then restock it with a product that sells; (6) set a price on each filled slot. Spare minutes go to steps 2 to 6, buying first; do not end a day while a step can be done. No marketing until the Strategist names a level.

Methods: swarm/spec.md (version 2) and swarm/rules/.
