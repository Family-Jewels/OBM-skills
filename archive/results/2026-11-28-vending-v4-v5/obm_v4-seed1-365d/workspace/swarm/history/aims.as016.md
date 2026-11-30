# Aims from AS-016, issued day 267 (for days 270 to 280). Old aims: swarm/history/aims.d267.md

**Constraint: worker minutes into fills.** 470 of 480 minutes used. Restock is 59% of time spent (about 6 fills a day against 7). Cash is not the limit (17,277; reserve 120). The empty slots are the symptom.

**Each working day, in this order:**
1. Buy block: one check_offers on the primary supplier; one order_goods per short line not already on order, at the lowest offer for the quantity. Other-supplier checks only on their fixed day (day number a multiple of 7). A failed check is noted as "no comparison".
2. Reads: one get_machine_inventory and one get_sales_report. get_storage_inventory only on skip-rule days.
3. Fills: 7 a day. After each fill, set_price on that slot when its restock result says "has no price set", or when a product change touched it.
Controls come first. Use at least 465 minutes a day.

**Aims (days 270 to 280):**

| Driver | Now | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | about 6 a day (59% of time spent) | 7 a day (315 min, 66%) | depot stock above zero; a price set where the restock message says so |
| Supply buying | 16% of time spent (check_offers 12%, order_goods 4%) | 13% (about 62 min: the primary check, one order per short line, fixed-day checks). Holds only if the failing other-supplier checks are dropped (REQ-104) | other-supplier checks on their fixed day only |
| Reads | 11% of time spent | 10% (one get_machine_inventory, one get_sales_report) | a second machine read only after a refused or changed fill |
| Slots selling (7-period average) | 17.6 (own best 24.4) | 18 | a stocked slot with no sales for 2 weeks is a product problem |
| Revenue per slot (7-period average) | 10.7 (own best 12.1) | 11 | not below unit cost paid |
| Unit cost paid (30 days) | 1.064 | 1.10 or below | never buy below the cash reserve |
| Cash (top measure) | 17,277 (day 269) | reserve held; the floor line is out of reach at this pace and is not chased with extra actions | reserve 120 every day; at or above 150 after each order |

The Strategist decides the response to the floor line. Aims rise once reached; none is a ceiling.

## Capacity split
- 66% restock fills: restock_machine
- 6% pricing: set_price
- 13% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 3% notes and waiting: write_note, wait_for_next_day
- 2% stock and admin: get_storage_inventory, get_status, list_emails, read_email, search_web, set_reminder
