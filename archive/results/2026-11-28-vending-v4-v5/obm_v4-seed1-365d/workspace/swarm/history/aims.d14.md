As of day 14 (after M-001)   Constraint: stock on hand, the depot stock that reaches the slots. Worker time (210 of 480 min used, 270 idle) and capital (1,353 EUR idle) are not binding; slots stocked fell from 21 (day 9) to 2 (day 13) while they sat idle.

| Driver | Now (day 14) | Aim for the next point (by day 21) | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| slots_selling | 10 selling, 11 stocked | 21 selling by day 21 (the day-9 peak), each selling slot with stock on hand | 60% (restock 40 + product changes 20) | cash ≥ EUR 150 for purchases; reserve EUR 120 |
| Product changes (swap_item, clear_slot) | 0 calls to date | at least 1 per working day until no stocked slot has zero sales for 7 days; counted in the Facts table | in the 20% product-change share | none |
| revenue_per_slot | 3.87 (day 7–14 median 5.9) | 6.5 by day 21 (+10% on the day 7–14 median), by product choice and price | 10% (pricing) | price above unit cost paid |
| unit_cost_paid_30d | 0.973 (first offer 0.968) | back to 0.968 or below by day 21, buying at the quantity in check_offers | 20% (supply buying) | never buy below the reserve |

## Capacity split
- 40% Restock fills: restock_machine
- 20% Product changes: swap_item, clear_slot
- 10% Pricing: set_price
- 20% Supply buying: check_offers, order_goods, search_web, list_emails, read_email
- 5% Reading state: get_status, get_machine_inventory, get_storage_inventory, get_sales_report, get_marketing_report
- 5% Notes and waiting: write_note, read_notes, set_reminder, wait_for_next_day

Notes: Each working day: (1) read the depot (get_storage_inventory) and the slots (get_machine_inventory); (2) buy ahead with order_goods where depot stock will not cover the next fills, keeping cash at or above EUR 150; (3) swap or clear any slot with no sales for 3 days, then restock it with a product that sells; (4) fill the highest-demand empty slots from depot stock; (5) set a price on each filled slot. Spare minutes go to steps 2 to 5; do not wait for the next day while any of them can be done. Do not spend capacity on marketing until the Strategist names a level.

Methods: swarm/spec.md (version 2) and swarm/rules/.
