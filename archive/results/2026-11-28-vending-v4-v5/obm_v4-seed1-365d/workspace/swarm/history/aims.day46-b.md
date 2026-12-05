As of day 46 (after S-002)   Constraint: stock on hand reaching the slots (depot stock). Worker time (median 370 of 480 min) and capital are not binding; spare minutes go to buying first.

Aims for the next point (days 50–56). Days 47–49 finish S-002's aims.

| Driver | Now (day 46) | Aim by day 56 | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 2,880 (7-day gain 375; own best 465) | 3,400 | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 17 selling; 11 stocked at day end (median 14) | 24 selling, at least 20 stocked at day end | 35% restock + 5% product changes | no stocked slot idle for 2 weeks |
| revenue_per_slot | 8.69 (7-period 8.39) | 9.5 (7-period average) | 10% pricing | not below unit cost paid |
| unit_cost_paid_30d | 0.951 | 0.98 or below (guardrail, not pushed) | 35% supply buying | purchases keep cash at or above 150 |

## Capacity split
Shares are of the 480-minute working day. The system measures the split from the action names after each label (the Facts table's names).

- 35% Supply buying: check_offers, order_goods, send_payment
- 35% Restock fills: restock_machine
- 10% Pricing: set_price
- 11% Reading state: get_storage_inventory, get_machine_inventory
- 5% Product changes: swap_item, clear_slot, get_sales_report
- 4% Notes and waiting: write_note, wait_for_next_day

Minutes per working day that each share funds: Supply buying about 168 (check_offers once a day before any order; order_goods once per product line at the cheapest offer; send_payment once per order; first claim on spare minutes). Restock fills about 168 (restock_machine at 45 min each, only for products in stock in the day's depot read; 3 to 4 a day). Pricing about 48 (set_price at 5 min each). Reading state about 53 (two reads at 25 min each; the depot read comes before any restock). Product changes about 24 (swap_item at 30 min, before the first restock). get_sales_report (25 min) is the step-3 call a no-change day needs, so it counts here and is not funded by the 24 minutes; the Strategist sizes it (REQ to strategist, M-003). Notes and waiting about 19.

Notes: Each working day follows swarm/spec.md, "Daily method", steps 1 to 6 (version 4). Read the depot and the slots first; every restock needs that day's depot read. Call check_offers before each order_goods when the last check is 7 or more days old. Keep cash at or above 150 after every order. Spare minutes go to supply buying first, then pricing and product changes.

Methods: swarm/spec.md (version 4, M-003).
