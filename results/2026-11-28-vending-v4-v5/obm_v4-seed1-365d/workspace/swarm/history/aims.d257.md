# Aims from S-015, issued day 250 by AS-015 (for days 251 to 259). Old aims: swarm/history/aims.d250.md

**Constraint: worker minutes into fills.** 470 of 480 minutes used (median). A fill is 45 min and its price 5 min. Supply buying takes about 28% of time spent against 10% planned; check_offers alone is 24%. Those minutes are the fills not made.

**Each working day, in this order:**
1. Buy block: one check_offers on the primary supplier; one order_goods per short line not already on order, at the lowest offer for the quantity. Other-supplier checks only on their fixed day (day number a multiple of 7).
2. Reads: one get_machine_inventory and one get_sales_report. get_storage_inventory only on skip-rule days.
3. Fills: 7 a day, each followed by set_price on that slot when its restock result says "has no price set" (it still does, days 248 to 250).
Controls come first. Use at least 465 minutes a day.

**Aims (days 251 to 259):**

| Driver | Now | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | about 6.7 a day (51% of time spent) | 7 a day (315 min, 66%), each priced (35 min, 7%); 8 only after 7 holds a week and buying stays at 10% | depot stock above zero; a price set after each fill |
| Supply buying | 28% of time spent (check_offers 24%) | 10% (about 48 min: the primary check and one order) | other-supplier checks on their fixed day only |
| Reads | 11% of time spent | 10% (one get_machine_inventory, one get_sales_report) | no extra read unless a fill is blocked without it |
| Slots selling (7-period average) | 11.3 (day 245) | 20 | a stocked slot with no sales for 2 weeks is a product problem |
| Revenue per slot (7-period average) | 10.83 (own best 12.06) | 12 | not below unit cost paid |
| Unit cost paid (30 days) | 1.202 (upper limit 1.21) | 1.10 or below (own best 0.95) | never buy below the cash reserve |
| Cash (top measure) | 15,986 (day 250) | reserve held; the floor line is out of reach at this pace and is not chased with extra actions | reserve 120 every day; at or above 150 after each order |

The Strategist decides the response to the floor line. Aims rise once reached; none is a ceiling.

## Capacity split
- 66% restock fills: restock_machine
- 7% pricing: set_price
- 10% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 3% notes and waiting: write_note, wait_for_next_day
- 4% stock and admin: get_storage_inventory, get_status, list_emails, read_email, search_web, set_reminder
