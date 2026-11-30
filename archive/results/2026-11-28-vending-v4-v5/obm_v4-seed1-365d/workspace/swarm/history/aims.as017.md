# Aims from AS-017, issued day 278 (for days 279 to 287, after S-017). Old aims: swarm/history/aims.as016.md

**Constraint: worker minutes into fills.** 455 of 480 minutes used (94%). A fill costs 45 min. Cash is not the limit (17,943; reserve 120).

**Each working day, in this order** (controls come first; where a control and this file differ, the control wins):
1. Buy block: get_sales_report (7 days) and its buy-check note; the primary check_offers; one order_goods per short line not on order. Other-supplier checks only as control 3 names them. A failed check is "no comparison".
2. Reads: get_storage_inventory once (spec step 1); get_machine_inventory once.
3. Fills: 7 a day, each only on a slot whose product shows depot stock above zero. After each fill, set_price when the restock result says "has no price set", or when a product change touched the slot.
Use at least 465 minutes a day.

**Aims (days 279 to 287):**

| Driver | Now (latest) | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | about 7 a day (68% of time spent) | 7 a day (315 min, 66%). 8 a day (360 min, 75%) only once both method changes are in the spec (REQ-104, REQ-111) | depot stock above zero; a price set where the restock message says so |
| Supply buying | 12% of time spent | 12% (about 58 min: the primary check and one order per short line) | a failed check is "no comparison", never a hold |
| Reads | 11% of time spent | 10% (one get_machine_inventory, one get_sales_report) | a second machine read only after a refused or changed fill |
| Slots selling (7-period average) | 11.4 (own best 24.4) | 20 | a stocked slot with no sales for 2 weeks is a product problem |
| Revenue per slot (7-period average) | 11.1 (own best 12.2) | 12.2 | not below unit cost paid |
| Unit cost paid (30 days) | 1.078 | 1.10 or below | never buy below the reserve |
| Cash (top measure) | 17,943 (day 278) | reserve held; the floor line (22,973) is not chased with extra actions | 120 every day; at or above 150 after each order |

Notes:
- Until REQ-104 and REQ-111 are in the spec, the split below is the plan and fills stay at 7. When both are adopted, this file will say so and the split becomes: restock fills 75%, supply buying 10%, reads 10%, pricing 1%, notes and waiting 2%, stock and admin 2%.
- Storage read: keep the once-a-day get_storage_inventory in the split until the depot count is adopted. Do not drop it on your own.
- The Strategist decides the response to the floor line. Aims rise once reached; none is a ceiling.

## Capacity split
- 66% restock fills: restock_machine
- 12% supply buying: check_offers, order_goods
- 10% reads: get_machine_inventory, get_sales_report
- 4% pricing: set_price
- 3% notes and waiting: write_note, wait_for_next_day
- 5% stock and admin: get_storage_inventory, send_payment, get_status, list_emails, read_email, search_web, set_reminder
