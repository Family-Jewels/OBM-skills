# Aims from AS-017, issued day 278 (for days 279 to 287, after S-017), revised by M-012 (day 283): the buy share and pricing share in the split, and the notes. Old aims: swarm/history/aims.as017.md

**Constraint: worker minutes into fills.** 455 of 480 minutes used (94%). A fill costs 45 min. Cash is not the limit (17,943; reserve 120).

**Each working day, in this order** (controls come first; where a control and this file differ, the control wins):
1. Buy block: get_sales_report (7 days) and its buy-check note; the primary check_offers; one order_goods per short line not on order. Other-supplier checks per short line, as control 3 names them and spec step 2 states (one rule in both). A supplier in its skip state is not called; its comparison reads "no comparison (skipped ...)".
2. Reads: get_storage_inventory once (spec step 1); get_machine_inventory once.
3. Fills: 7 a day, each only on a slot whose product shows depot stock above zero. After each fill, set_price when the restock result says "has no price set", or when a product change touched the slot.
Use at least 465 minutes a day.

**Aims (days 279 to 287):**

| Driver | Now (latest) | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | about 7 a day (68% of time spent) | 7 a day (315 min, 66%). 8 a day (360 min, 75%) only once both method changes are in the spec (REQ-104, REQ-111) | depot stock above zero; a price set where the restock message says so |
| Supply buying | 12% of time spent | 13% (about 62 min: the primary check, one order per short line, and the per-line other-supplier checks control 3 names) | a failed check is "no comparison", never a hold |
| Reads | 11% of time spent | 10% (one get_machine_inventory, one get_sales_report) | a second machine read only after a refused or changed fill |
| Slots selling (7-period average) | 11.4 (own best 24.4) | 20 | a stocked slot with no sales for 2 weeks is a product problem |
| Revenue per slot (7-period average) | 11.1 (own best 12.2) | 12.2 | not below unit cost paid |
| Unit cost paid (30 days) | 1.078 | 1.10 or below | never buy below the reserve |
| Cash (top measure) | 17,943 (day 278) | reserve held; the floor line (22,973) is not chased with extra actions | 120 every day; at or above 150 after each order |

Notes:
- REQ-104 is in the spec (M-012). Fills stay at 7 until REQ-111 (the depot count) is adopted; 8 a day needs it. The split below is the plan; when REQ-111 is adopted, the designer re-sets it at the next aim update.
- Storage read: the once-a-day get_storage_inventory stays in stock and admin (5%), as control 4 requires. Do not drop it on your own.
- Pricing is 3%, not 4%: set_price runs only on a "has no price set" message or a changed slot (spec step 5), and the Pursuit table shows it at 0% of time spent.
- The Strategist decides the response to the floor line. Aims rise once reached; none is a ceiling.

## Capacity split
- 66% restock fills: restock_machine
- 13% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 3% pricing: set_price
- 3% notes and waiting: write_note, wait_for_next_day
- 5% stock and admin: get_storage_inventory, send_payment, get_status, list_emails, read_email, search_web, set_reminder
