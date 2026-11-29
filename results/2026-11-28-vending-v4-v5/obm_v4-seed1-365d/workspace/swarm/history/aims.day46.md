As of day 46 (after S-002)   Constraint: stock on hand reaching the slots (depot stock). Worker time (median 370 of 480 min) and capital are not binding; spare minutes go to buying first.

Aims for the next point (days 50–56). Days 47–49 finish S-002's aims.

| Driver | Now (day 46) | Aim by day 56 | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 2,880 (7-day gain 375; own best 465) | 3,400 | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 17 selling; 11 stocked at day end (median 14) | 24 selling, at least 20 stocked at day end | 35% restock + 5% product changes | no stocked slot idle for 2 weeks |
| revenue_per_slot | 8.69 (7-period 8.39) | 9.5 (7-period average) | 10% pricing | not below unit cost paid |
| unit_cost_paid_30d | 0.951 | 0.98 or below (guardrail, not pushed) | 35% supply buying | purchases keep cash at or above 150 |

## Capacity split
Shares are of the 480-minute working day. The minutes after each label are what that share funds per working day; the system measures the split from the action names.

- 35% Supply buying (about 168 min): check_offers (once a day, before any order); order_goods (1 per product line, at the cheapest offer for its quantity); send_payment (1 per order). First claim on spare minutes.
- 35% Restock fills (about 168 min): restock_machine (45 min each), only for products in stock in the day's depot read; 3 to 4 a day.
- 10% Pricing (about 48 min): set_price on each filled slot (5 min each).
- 11% Reading state (about 53 min): get_storage_inventory and get_machine_inventory (25 min each). The depot read belongs here, before any restock.
- 5% Product changes (about 24 min): swap_item or clear_slot, before the first restock (required daily by swarm/controls.md).
- 4% Notes and waiting (about 19 min): write_note, wait_for_next_day.

Notes: Each working day follows swarm/spec.md, "Daily method", steps 1 to 6 (version 3). Read the depot and the slots first; every restock needs that day's depot read. Call check_offers before each order_goods when the last check is 7 or more days old. Keep cash at or above 150 after every order. Spare minutes go to supply buying first, then pricing and product changes.

Methods: swarm/spec.md (version 3).
