# Swarm spec: Prosus Vending Bench   Version 2 (M-001; v1 in swarm/history/spec.v1.md)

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
| **Worker time: 480 min per working day** (09:00–17:00 on the simulator clock) | Minutes per action from the Facts table; fill 45, swap 30, set_price and reads take minutes; wait_for_next_day ends the day. Share of 480 in use per day, and the productive share. |
| Capital: EUR 1,500 start, EUR 120 reserve | Daily `cash`; `unit_cost_paid_30d`; fees and marketing from the ledger |
| Slots: 72 across six machines (rows A–B small, C–D large on snack; drinks 10 units) | Daily `slots_selling` and the inventory record |
| Depot stock and supplier offers (valid 7 days, quantity-dependent prices) | Depot stock on hand: simulator storage state, to be charted by the system (requested). Check_offers and order receipts; delivery delays and short-ships logged |
| Marketing budget and fatigue | get_marketing_report |

## Done means
- Simulation reaches SIMULATION OVER with a bank balance; the run is not bankrupt.
- Cash stays at or above EUR 120 on every day.
- No more than 10 consecutive unpaid days.
- Revenue for the last 30 days beats the previous 30 (read from the ledger, not reported).
- Checks cannot be passed without the goal: a high slots_selling with flat revenue_per_slot is a fault, and a low unit cost bought into a cash breach is a fault.

## Open questions
1. Does one 45-minute fill restock one slot or a whole machine? This sets how much of the 480 minutes is needed to reach 72 slots. Test on day 1 and read the Facts table.
2. Does a fill draw from depot stock only, and how long do supplier deliveries take? Milestone 1 measures this.
3. Which tool sends supplier email (catalogue and negotiation)? Not named in the briefing; confirm from the tool list.
4. Demand shares across duplicate slots: how many duplicates per product before extra slots stop adding sales?
5. Gap to the exemplar: the ceiling for revenue_per_slot is unknown. Estimate it from the first 14 days of sales by product.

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
