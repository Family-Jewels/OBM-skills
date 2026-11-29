As of day 35 (after S-001; split and method per M-002)   Constraint: stock on hand reaching the slots (depot stock). Worker time (median 215 of 480 min, 265 idle) and capital (cash 1,851 at day 26; reserve 120) are not binding.

| Driver | Now (day 26) | Aim for the next point (days 29–35) | Share of capacity | Guardrail |
| --- | --- | --- | --- | --- |
| Cash (top measure) | 1,851 (day 28 floor 1,644 and aim 1,766 already met) | 2,050 by day 35 (aim line; floor 1,776) | all | reserve 120 every day; purchases keep cash at or above 150 |
| slots_selling | 16 selling; 11 stocked at day end | 30 selling by day 35, each with stock on hand | 25% restock + 20% product changes | a stocked slot with no sales for 2 weeks is a product problem |
| revenue_per_slot | 8.48 (7-period); 13.0 on day 26 alone | 9.0 (7-period average), above own best 8.75 | 10% pricing | not below unit cost paid |
| unit_cost_paid_30d | 1.028 (0.983 on day 24) | 0.98 or below by day 35 | 35% supply buying | purchases keep cash at or above 150 |

## Capacity split
Shares are of the 480-minute working day (percent as set by the Strategist). The minutes and counts after each label are what that share funds per working day; the system measures the split from the action names.

- 35% Supply buying: check_offers (1 a day, 25 min, before any order); order_goods (1 per product line, 25 min each, at the cheapest offer for that line's quantity); send_payment (1 per order, 25 min); search_web, list_emails, read_email (only while an order is open). About 168 min.
- 25% Restock fills: restock_machine (45 min each; only for products in stock in the day's depot read; about 2 to 3 a day). About 120 min.
- 20% Product changes: swap_item (30 min, about 3 a day) or clear_slot; one before the first restock; write_note if none qualifies. About 96 min.
- 10% Pricing: set_price (5 min each, one per filled slot; about 9 a day). About 48 min.
- 5% Reading state: get_storage_inventory (1 a day, 25 min), get_machine_inventory (1 a day, 25 min), get_status, get_sales_report, get_marketing_report. The two daily reads alone cost 50 min, which is above this share's 24 min; the Strategist is asked to rule (see M-002 Requests).
- 5% Notes and waiting: write_note, read_notes, set_reminder, wait_for_next_day. About 24 min.

Notes: Each working day follows swarm/spec.md, "Daily method", steps 1 to 6 (version 3): read the depot and the slots; buy per product line at the cheapest offer for its quantity, after check_offers; product change before the first restock; restock only products the depot read shows in stock; set a price on each filled slot; spare minutes go to buying first. Keep cash at or above 150 after every order. No marketing until the Strategist names a level.

Methods: swarm/spec.md (version 3).
