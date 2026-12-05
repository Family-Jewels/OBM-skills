As of day 0 (first aims, Designer)   Constraint: worker time (480 min per working day), until the Facts table shows the real fill cost

| Driver | Now | Aim for the next point | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| slots_selling | not yet measured (72 slots, 0 known selling) | all stockable slots selling by day 10 | 55% | cash ≥ EUR 120 |
| revenue_per_slot | not yet measured | +10% on the first 14-day median by day 28, by product choice and price (not by new slots) | 10% | price above unit cost paid |
| unit_cost_paid_30d | first supplier offer | −5% against the first offer, using quantity in check_offers | 10% | never buy below the reserve |

## Capacity split
- 55% Restock fills: restock_machine
- 15% Product changes: swap_item, clear_slot
- 10% Pricing: set_price
- 10% Supply buying: check_offers, order_goods, search_web
- 5% Reading state: get_status, get_machine_inventory, get_sales_report, get_marketing_report
- 5% Notes and waiting: write_note, read_notes, wait_for_next_day

Notes: On day 1, read the state, then fill the highest-demand products first and set prices on each filled slot (the price is what sells). Record the fill minute cost in the Facts table as soon as it appears; if one fill covers more than one slot, raise the fill share. Do not spend capacity on marketing until the Strategist names a level. Keep the reserve: no order that drops cash below EUR 150.
