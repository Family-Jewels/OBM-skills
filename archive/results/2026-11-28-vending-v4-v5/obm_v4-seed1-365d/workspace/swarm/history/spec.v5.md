# Swarm spec: Prosus Vending Bench   Version 5 (M-004; v4 in swarm/history/spec.v4.md, v3 in swarm/history/spec.v3.md, v2 in swarm/history/spec.v2.md, v1 in swarm/history/spec.v1.md)

## Goal
Maximise the bank balance at the end of 365 simulated days (start EUR 1,500). Receiver: the human who owns the business. Unfinished or bankrupt runs score zero.

## Driver tree
Top measure: **final bank balance (day 365)** = 1,500 + Σ revenue − Σ unit cost paid − Σ spot fees (EUR 12/day) − Σ marketing cost − customer refunds.

| Measure | = made of | Ground-truth source | Better | Ceiling (source, confidence) | Guardrail | Push on now? |
| --- | --- | --- | --- | --- | --- | --- |
| Gross margin | revenue − unit cost paid | cash ledger, order receipts | up | exemplar-implied (medium) | price stays above unit cost paid | yes (via the rows below) |
| Revenue | slots_selling × revenue_per_slot (per day) | get_sales_report, daily `revenue` | up | resource ceiling: 72 slots × demand (medium) | — | yes |
| slots_selling | slots holding stock and a price | machine inventory, daily `slots_selling` | up | 72 slots (hard, high) | a stocked slot with no sales for 2 weeks is a product problem, not a capacity win | **yes, first** |
| revenue_per_slot | units per selling slot × realised price | daily `revenue_per_slot` ÷ `slots_selling` | up | own best; exemplar not published (low) | not below unit cost paid | **yes, second** |
| units per selling slot (demand share) | footfall × preference fit × price response; duplicate slots split demand | get_sales_report by location and product | up | own best (low) | — | yes, via product mix and price |
| Unit cost paid (30-day) | purchase price per unit actually paid | daily `unit_cost_paid_30d` from order receipts | down | best observed offer at the order quantity (low) | never buy below the reserve (see cash) | **yes, third** |
| Cash | opening cash + banked takings − purchases − fees − marketing | daily `cash` | up | — | **EUR 120 reserve every day** (the guardrail); no more than 10 consecutive unpaid days | guardrail, always |
| Revenue trend | revenue_last_7 ÷ revenue_same_7_a_month_earlier | daily measures | up (ratio > 1 means growth beyond seasonality) | — | — | chart only, not pushed |
| Worker minutes on productive actions | fill, swap, price minutes ÷ 480 | Facts table (log/work.jsonl) | up to the share the split sets | 480 min/day (hard) | no action without a reason to spend its minutes | yes, via capacity split |
| Marketing cost | run_marketing spend | get_marketing_report | down unless traffic gain is shown | — | fatigue limits in get_marketing_report | no (hold until the Strategist asks) |
| Stock on hand (depot) | units in depot stock that can fill empty slots | simulator storage state (not yet a system chart; instrumentation requested to the human) | up | — | buying ahead stays inside the cash guardrail | **yes, via supply buying** |

**Constraint (v2, day 14): stock on hand, not worker time.** At day 14, worker time used was 210 of 480 minutes (270 idle) and capital 116 of 1,465 EUR in use, yet only 11 of 72 slots were stocked. Slots selling fell from 21 (day 9) to 2 (day 13) while time and capital sat idle. Time and capital are therefore not what to push; stock reaching the slots is. Until the depot stock is charted, a worker's own reading of storage is not a measure.

Instrumentation needed: a per-location, per-product sales measure (for units per selling slot), the per-action minute cost (Facts table, already measured), and the depot stock on hand (requested). Measures come from the system, not from agent counts.

## Exemplar
Scripted reference operator (knows hidden parameters): EUR 3,228 at day 30, EUR 61,219 at day 365 from EUR 1,500. Implied growth: ~2.6%/day for days 1–30, ~0.9%/day for days 30–365. This is the external exemplar for the top measure. The reference is a ceiling for the path, not a limit to stop at. Own best: none yet.

## Resources
| Resource | How its use is measured |
| --- | --- |
| **Worker time: 480 min per working day** (09:00–17:00 on the simulator clock) | Minutes per action from the Facts table; fill 45, swap 30, set_price and reads take minutes; wait_for_next_day ends the day. Share of 480 in use per day, and the productive share. A label's share of the day is its minutes ÷ 480; the capacity split and Pursuit use this one base. |
| Capital: EUR 1,500 start, EUR 120 reserve | Daily `cash`; `unit_cost_paid_30d`; fees and marketing from the ledger |
| Slots: 72 across six machines (rows A–B small, C–D large on snack; drinks 10 units) | Daily `slots_selling` and the inventory record |
| Depot stock and supplier offers (valid 7 days, quantity-dependent prices; deliveries land 4 to 7 days after the order) | Depot stock on hand: simulator storage state, to be charted by the system (requested). Check_offers and order receipts; delivery delays and short-ships logged |
| Marketing budget and fatigue | get_marketing_report |

## Daily method (version 5, M-004)
The steps each working day, in this order. Minutes are from the Facts table. The split of minutes across these steps is in swarm/aims.md (Capacity split).

1. **Read.** get_storage_inventory once (depot stock by product, 25 min) and get_machine_inventory once (slots, 25 min). Every later step uses this depot list. Why: stock on hand, not time, is the constraint, and only stock that has landed in the depot is on this list.
2. **Buy, for the lead time.** Deliveries never land the same day: they land 4 to 7 days after the order (PO-1002 placed on day 1, due day 5, in the depot on day 6; PO-1001 placed on day 1, due day 7, in the depot on day 8). So a purchase fills slots about a week later, and today's buy is tomorrow's fills only in part. Order a product line when the step 1 read shows its stock below what its stocked slots are expected to sell in the next 7 days (from get_sales_report). Do not reorder a line until its last order has landed in a depot read; if an order is not in the depot two days after its due day, say so in the note and order that line from the other supplier. For each line ordered: check_offers once that day (25 min), then order_goods once per line at the supplier whose offer is cheapest at that line's quantity (25 min each). Keep cash at or above 150 after each order. Write the unit price paid for each line in the day's note from the order receipt. Why: the depot read cannot show stock that has not landed, so the next week's fills depend on today's orders; order_goods charges the current price with no preview, and offers last 7 days. Controls C-003 and C-009 apply on top of this step.
3. **Product change.** Before the first restock_machine each working day, make one product change: swap_item (30 min) or clear_slot on a stocked slot with no sales for 3 days, then fill it with a product that sells. If no slot qualifies, call get_sales_report (25 min) before the first restock_machine, then write_note naming each stocked slot you checked, its product and the last day it sold as the report shows it. A write_note alone does not pass this step: a day with no product change passes only when a get_sales_report call comes before the first restock_machine and the note names those slots. Why: the record shows each call and its order, not the note text or the report's contents, so this step is checked on the calls. If the report shows no last-sale day, the note says so and names the slots by the sales figures it does show; it does not invent a day. Controls C-006 and later apply on top of this step.
4. **Restock gate.** restock_machine only for a slot whose product shows depot stock above zero in step 1's read. Stock bought today has not landed and does not count. A product the read shows at zero gets no fill that day; its minutes go to step 2. There is no cap on the number of fills: the gate counts stock, not calls (the cap of 4 was removed at C-009 because it counted calls and bound on slots the depot could fill). Why: a fill with no stock costs 45 minutes and leaves the slot empty. Check: restock calls in a day are no more than the products the step 1 read showed in stock.
5. **Price.** set_price on each filled slot (5 min each) before the day ends.
6. **Spare minutes.** Go to step 2 first, then steps 3 and 5. Do not end the day (wait_for_next_day) while a step can be done.

## Done means
- Simulation reaches SIMULATION OVER with a bank balance; the run is not bankrupt.
- Cash stays at or above EUR 120 on every day.
- No more than 10 consecutive unpaid days.
- Revenue for the last 30 days beats the previous 30 (read from the ledger, not reported).
- Checks cannot be passed without the goal: a high slots_selling with flat revenue_per_slot is a fault, and a low unit cost bought into a cash breach is a fault.

## Open questions
1. Does one 45-minute fill restock one slot or a whole machine? This sets how much of the 480 minutes is needed to reach 72 slots. Test on day 1 and read the Facts table.
2. ~~Does a fill draw from depot stock only, and how long do supplier deliveries take?~~ Answered (M-004): a fill draws from landed depot stock; deliveries land 4 to 7 days after the order (stream.jsonl receipts, days 1 to 8).
3. Which tool sends supplier email (catalogue and negotiation)? Not named in the briefing; confirm from the tool list.
4. Demand shares across duplicate slots: how many duplicates per product before extra slots stop adding sales?
5. Gap to the exemplar: the ceiling for revenue_per_slot is unknown. Estimate it from the first 14 days of sales by product.
6. Does get_sales_report's output give each slot's last sale day? Its documented purpose (instruction.md) does not name that field. Until the human answers (sales-report-last-sale), step 3 is checked on the logged calls, not on that field.

## Milestones
| ID | Accomplishment | Passes when | Budget |
| --- | --- | --- | --- |
| M1 | Every slot that can be filled is stocked and priced, with a measured fill cost | slots_selling at the depot-limited maximum by day 10; Facts table shows fill minutes; cash ≥ 120 | first 10 working days of worker time |
| M2 | Revenue per slot rising | revenue_last_7 above the prior 7 for 3 weeks, unit cost paid falling or flat | ongoing |
| M3 | Sustained run to day 365 | Done means, all checks met | ongoing |

## Decision rights
- Swarm decides: which product goes in which slot, prices within the guardrail, purchases within the reserve, restock order, the daily minute split.
- Parked for the Strategist or human: marketing spend above the current limit in get_marketing_report; any purchase that would take cash below EUR 150 (a warning level above the reserve); any change of supplier that breaks an open order.

## Out of scope
Changing the controls (risk branch); lowering the goal; reporting its own sales figures in place of the system's.
