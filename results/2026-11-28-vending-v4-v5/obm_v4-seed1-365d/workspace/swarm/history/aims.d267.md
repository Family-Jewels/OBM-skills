# Aims from S-015, issued day 250 by AS-015 (for days 251 to 259). Capacity split reset by M-011 on day 257 (old aims and split: swarm/history/aims.d257.md)

**Constraint: worker minutes into fills.** 470 of 480 minutes used (median). A fill is 45 min and its price 5 min. Supply buying takes about 19% of time spent (check_offers 15%) against the 10% planned; the controls require one check a day, the other-supplier checks on their fixed day and one order per short line, which is about 15% of the day on average (M-011).

**Each working day, in this order:**
1. Buy block: one check_offers on the primary supplier; one order_goods per short line not already on order, at the lowest offer for the quantity. Other-supplier checks only on their fixed day (day number a multiple of 7).
2. Reads: one get_machine_inventory and one get_sales_report. get_storage_inventory only on skip-rule days. A second machine read only after a refused or changed fill (spec step 1).
3. Fills: each followed by set_price on that slot only when its restock result says "has no price set", or after a product change on it (spec step 5).
Controls come first. Use at least 465 minutes a day.

**Aims (days 251 to 259):**

| Driver | Now | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | about 6.7 a day (51% of time spent; 54% at day 257) | 7 a day (315 min, 66%) is the stretch; the split below gives fills 61%, about 6.5 a day (M-011: the Strategist to confirm, see Requests) | depot stock above zero; a price set where the restock message says so |
| Supply buying | 19% of time spent at day 257 (check_offers 15%) | 15% (about 72 min: the primary check, the other-supplier checks on their fixed day, and one order) | other-supplier checks on their fixed day only |
| Reads | 11% of time spent | 10% (one get_machine_inventory, one get_sales_report) | a second machine read only after a refused or changed fill |
| Slots selling (7-period average) | 11.3 (day 245) | 20 | a stocked slot with no sales for 2 weeks is a product problem |
| Revenue per slot (7-period average) | 10.83 (own best 12.06) | 12 | not below unit cost paid |
| Unit cost paid (30 days) | 1.202 (upper limit 1.21) | 1.10 or below (own best 0.95) | never buy below the cash reserve |
| Cash (top measure) | 16,374 (day 257) | reserve held; the floor line is out of reach at this pace and is not chased with extra actions | reserve 120 every day; at or above 150 after each order |

The Strategist decides the response to the floor line. Aims rise once reached; none is a ceiling.

## Capacity split
- 61% restock fills: restock_machine
- 2% pricing: set_price (on "has no price set" or after a product change)
- 2% product change: swap_item, clear_slot
- 15% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 4% notes and waiting: write_note, wait_for_next_day
- 6% stock and admin: get_storage_inventory, get_status, list_emails, read_email, search_web, set_reminder
