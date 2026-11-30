# Aims from AS-018, issued day 292 (for days 293 to 301, after S-018). Old aims: swarm/history/aims.d292.md

**Constraint: worker minutes into fills.** 455 of 480 minutes used (95%). A fill costs 45 min. Cash is not the limit (18,987; reserve 120).

**Each working day, in this order** (controls come first; where a control and this file differ, the control wins):
1. Buy block: get_sales_report (7 days) and its buy-check note; the primary check_offers; one order_goods per short line not on order; other-supplier checks per short line as control 3 names them. A supplier in its skip state is not called; its comparison reads "no comparison (skipped ...)".
2. Reads: get_storage_inventory once (spec step 1); get_machine_inventory once.
3. Fills: 7 a day, each only on a slot whose product shows depot stock above zero. After a fill, set_price only when the restock result says "has no price set", or when a product change touched the slot.

Use at least 465 minutes a day.

**Aims (days 293 to 301):**

| Driver | Now (latest) | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | 7 a day (68% of time spent) | 7 a day (315 min, 66%). 8 a day only when REQ-111 (depot count) is in the spec | depot stock above zero |
| Supply buying | 12% of time spent | 13% (about 62 min) | a failed check is "no comparison", never a hold |
| Reads | 11% of time spent | 10% | a second machine read only after a refused or changed fill |
| Pricing | 0% of time spent | 2% | set_price only where step 3 says |
| Slots selling (7-period average) | 18.1 (own best 24.4) | 20 | a stocked slot with no sales for 2 weeks is a product problem |
| Revenue per slot (7-period average) | 10.3 (own best 12.2) | 12 | not below unit cost paid |
| Unit cost paid (30 days) | 1.166 (1.08 on day 278) | 1.10 or below | never buy below the reserve |
| Cash (top measure) | 18,987 (day 292) | reserve held; the floor line (26,712) is not chased with extra actions | 120 every day; at or above 150 after each order |

Notes:
- REQ-104 is in the spec (M-012). Fills stay at 7 until REQ-111 is adopted; then the designer re-sets the split at the next aim update.
- Unit cost has risen 1.08 to 1.17 in 14 days with the buy rule unchanged. Do not change the buy rule on your own; the Strategist has the question (AS-018 Requests).
- Storage read: the once-a-day get_storage_inventory stays in stock and admin, as control 4 requires.
- The Strategist decides the response to the floor line. Aims rise once reached; none is a ceiling.

## Capacity split
- 66% restock fills: restock_machine
- 13% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 2% pricing: set_price
- 3% notes and waiting: write_note, wait_for_next_day
- 6% stock and admin: get_storage_inventory, send_payment, get_status, list_emails, read_email, search_web, set_reminder

Methods: swarm/spec.md and swarm/rules/.
