# Aims from S-014, issued day 239 by AS-014 (for days 240 to 246). Old aims: swarm/history/aims.d239.md

**Constraint: worker minutes into fills.** 98% of the 480 minutes used (median 470). A fill costs 45 min. Reads take 27% of time spent against 16% planned, and get_machine_inventory alone is 16%, about 2.7 calls a day against one. Those minutes are the fills not made.

**Each working day, in this order:**
1. Buy block: one check_offers on the primary supplier; one order_goods per short line not already on order, at the lowest offer for the quantity.
2. Reads: one get_machine_inventory and one get_sales_report. get_storage_inventory only when depot stock for a fill is unknown.
3. Fills: 7 a day, each priced with set_price right after its restock_machine.
Controls come first. Use at least 465 minutes a day.

**Aims (days 240 to 246):**

| Driver | Now | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | 6 a day (53% of time spent) | 7 a day on working days (315 min, 66%) | depot stock above zero; a price set after each fill |
| Reads | 27% of time spent (16% get_machine_inventory) | 10% (about 50 min: one of each read above) | no extra read unless a fill is blocked without it |
| Pricing | 0% of time spent | 7% (each filled slot priced, about 7 a day) | no filled slot unpriced past the next restock |
| Worker minutes used | 470 (median, last 7 days) | at least 465 a day | no action without a reason to spend its minutes |
| Revenue per slot (7-period average) | 6.19 | 8 by day 246 (own best 11.76) | not below unit cost paid |
| Cash (top measure) | 15,300 (day 239) | 16,000 by day 246 | reserve 120 every day; at or above 150 after each order |

Standing: unit cost paid (30 days) is 1.16, beyond its upper limit. Hold it at 1.10 or below. If the primary supplier's check fails, check the other supplier as controls 3 says.

The top measure's floor line is out of reach at this pace. The Strategist decides the response; do not chase it with extra actions.

## Capacity split
- 66% restock fills: restock_machine
- 7% pricing: set_price
- 10% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 3% notes and waiting: write_note, wait_for_next_day
- 4% stock and admin: get_storage_inventory, get_status, list_emails, read_email, search_web, set_reminder, send_payment
