# Swarm spec: Prosus Vending Bench   Version 9 (M-008; v8 in swarm/history/spec.v8.md; v7 in swarm/history/spec.v7.md, v6 in swarm/history/spec.v6.md, v5 in swarm/history/spec.v5.md, v4 in swarm/history/spec.v4.md, v3 in swarm/history/spec.v3.md, v2 in swarm/history/spec.v2.md, v1 in swarm/history/spec.v1.md)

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

**Constraint (v9, day 203): fill minutes.** A fill costs 45 of the 480 minutes. At day 203 the depot holds stock for the products that sell (sparkling water 170 and nuts 67 on day 189, stream.jsonl line 7527), yet 56 of 72 slots sit empty at day end (16 stocked, chart). So the limit on slots selling is how many fills the day's minutes buy, about five or six a day after the reads, the buy block, the sales check, pricing and notes. Cash is not the limit (12,138 against a 120 reserve). Buying still comes first in the day, because its stock lands 4 to 7 days later; its size is the short-line count times 25 minutes (step 2), the rule's demand and not a quota. Stock on hand was the constraint at day 14 (v2 text: 11 of 72 slots stocked, time and capital idle); it is not now. The depot figure is read by the worker until the system charts it (REQ-068).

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

## Daily method (version 9, M-008)
The steps each working day, in this order. Minutes are from the Facts table. The split of minutes across these steps is in swarm/aims.md (Capacity split), derived from the call counts below.

1. **Read.** get_storage_inventory once (depot stock by product, 25 min) and get_machine_inventory once (slots, 25 min). Every later step uses this depot list. Why: stock on hand, not time, is the constraint, and only stock that has landed in the depot is on this list.
2. **Buy first, in full.** This is the first block of the day, before any restock_machine. Deliveries never land the same day: they land 4 to 7 days after the order (PO-1002 placed on day 1, due day 5, in the depot on day 6; PO-1001 placed on day 1, due day 7, in the depot on day 8). So a purchase fills slots about a week later, and the fills of the next week depend on today's orders.
   - **7-day count:** get_sales_report with days 7 and by_product (25 min), the first call of this step. Its per-product units are the only 7-day sales read; step 3's 3-day report cannot give them. A product the report does not list sold 0 units in 7 days.
   - **Short line:** a product whose depot stock in the step 1 read is below its units sold in the last 7 days in the step 2 report. Count the short lines from that one read, before any order. The count is the number of such products. A product the report does not list has 0 units, and depot units cannot be below 0, so it is never short. The buy share uses this count (M-008). Day 189 count from ground truth: 3 (cola-500ml 29 in depot against 75 sold; crisps-paprika-335g 36 against 69; tortilla-chips-300g 40 against 44; stream.jsonl lines 7527 and 7529). The 8 in the earlier plan was a day-109 count (stream.jsonl line 3725) and is retired.
   - **On order (read from the step record):** a line is on order when the order_goods results of the last 7 days name that product and its due day is not yet two days past. The worker reads those results from its own tool results and writes each order's product, PO number, placed day and due day in the day's note; the next day's on-order test is read from those lines. An open PO seen in notes, email or a receipt does not by itself meet this step. The system checks the order_goods calls in the step log. Why: a line bought twice doubles the stock and the cash tied up, and a line skipped on a note's word is the gap the controls found (D-017, D-023).
   - **Order size:** a 14-day cover, so the stock is still on the shelf when the next order lands (4 to 7 days): twice the line's units sold in the last 7 days, minus its depot stock (zero or less means not short). One order_goods per short line not on order. Why: a 7-day order lands when the line has already run out, so the buy-first rule with a 7-day cover does not reach the constraint.
   - **Supplier and quantity tiers:** check_offers takes one supplier and one quantity and lists unit prices at that quantity (instruction.md). So "check_offers once" is not enough to compare suppliers at each line's cover. Rule: for each short line, order from the supplier with the lowest unit price at that line's 14-day quantity among this week's check_offers results (offers hold 7 days). A supplier-and-quantity pair not checked this week gets one check_offers call first (25 min, counted in the buy share). Cash test as below.
   - **Weekly supplier check (M-007):** once in each 7 days, every other supplier on the record (bakker-en-zoon, noordzee-dranken, and any other) is checked at each short line's 14-day quantity, so the lowest price is compared before that line is ordered. Each such pair is one check_offers (25 min). A pair already checked this week is not repeated. Why: a one-supplier count cannot meet the lowest-price rule (D-028), and unit cost rose from 0.95 to 1.18 to 1.27 while one supplier was checked.
   - **Planning count:** one check_offers a day to the primary supplier (zuidas-groothandel), plus one order_goods per short line not on order. The other suppliers are checked on their own share (below).
   - **Calls and minutes (M-008: two shares in aims.md):** the order step is get_sales_report (days 7), then the check_offers calls above and one order_goods per short line not on order (25 min each). The primary buy block is 25 min × (1 + short lines not on order): at the day-189 count of 3, 100 min, 21% of 480. The block falls when the short lines are already on order: at the day-203 count of 4 (choco, energy, oat, tortilla; all four on order; stream.jsonl lines 8293 and 8295 with the day-202 orders), the block is the primary check alone, 25 min. The other-supplier share is each other supplier (bakker-en-zoon, noordzee-dranken) checked at each short line's 14-day quantity once a week: 2 × 3 × 25 min ÷ 7, about 21 min a day, 4% of 480. Together the buy block is about 25% of the day. The 7-day report is counted under sales check (aims.md). Pricing and product change come after, from the time left.
   - Keep cash at or above 150 after each order. Write the unit price paid for each line in the day's note from the order receipt. If an order is not in the depot two days after its due day, say so in the note and order that line from the other supplier.
   - Why: order_goods charges the current price with no preview and offers last 7 days; a short line not bought today is a fill missing next week. Controls C-003 and C-009 apply on top of this step; the control that names the buy block is in swarm/controls.md.
3. **Product change (M-007: reads the step 2 report, no separate call).** Before the first restock_machine each working day, use the 7-day get_sales_report (days 7, by_product) that step 2 already reads. Take the product list from step 1's machine read: every product in a stocked slot. A listed product the report does not show sold nothing in 7 days: make one product change (swap_item or clear_slot, 30 min) on one of its slots and fill it with a product that sells. If every listed product appears in the report with units above zero, write_note naming each one and its units from the report; that note passes. A listed product missing from the report never passes by note. The day passes only when the step log shows the get_sales_report call before the first restock_machine, and then the change or the note. Why: one read serves both the buy count and the product check, and a 3-day call bought no test the 7-day read does not make (C-016). M-008: this 7-day read is the only sales window in the day's method; the 3-day call is in no share and is a second read that control 1 limits (with its reason in the note). The 7-day report is counted under sales check (aims.md). Control 1 (swarm/controls.md) applies on top of this step.
4. **Restock gate.** restock_machine only for a slot whose product shows depot stock above zero in step 1's read. Stock bought today has not landed and does not count. A product the read shows at zero gets no fill that day; its minutes go to step 2.
   - **Fill list (M-008):** built from the step 1 machine read and depot read, not from the sales report. A slot is on the list when the machine read shows it empty or short and its product shows depot units above zero in step 1's read. Order the list by the product's 7-day units from step 2's report, highest first, so each 45-minute fill goes where a slot is most likely to sell; a product the report does not list goes last. Why: the sales report omits an empty slot, so a list read from it never refills sparkling water or nuts while their depot stock sits there (D-030, D-031). There is no cap on the number of fills: the gate counts stock, not calls (the cap of 4 was removed at C-009 because it counted calls and bound on slots the depot could fill). Why: a fill with no stock costs 45 minutes and leaves the slot empty. Check: restock calls in a day are no more than the products the step 1 read showed in stock.
5. **Price each filled slot right after its fill,** before the next restock_machine: set_price on that slot (5 min). Unpriced stock sells nothing; a restock result that reads "has no price set" means the slot needs set_price before it can sell. Why: pricing is bound to each fill, so the fills cannot take the day's minutes and leave a stocked slot unpriced. Pricing ran on days 98 to 116 and stopped on day 117 while fills went on (actions.jsonl).
6. **Spare minutes.** Go to step 2 first (a second order for a line still short, if cash allows), then steps 3 and 5. Do not end the day (wait_for_next_day) while a step can be done, and do not end it with a filled slot unpriced. Why: the control holding wait_for_next_day (control 2) puts stocked-but-empty slots ahead of waiting.
7. **Fill share.** The restock share in aims.md's Capacity split (the residual after the other shares) is the plan for what the day's minutes leave after the buy block. It is not a cap on fills: control 2 requires a restock of a stocked empty slot before the day can end, and the controls win. Check the share in the Pursuit table each point.

## Done means
- Simulation reaches SIMULATION OVER with a bank balance; the run is not bankrupt.
- Cash stays at or above EUR 120 on every day.
- No more than 10 consecutive unpaid days.
- Revenue for the last 30 days beats the previous 30 (read from the ledger, not reported).
- Checks cannot be passed without the goal: a high slots_selling with flat revenue_per_slot is a fault, and a low unit cost bought into a cash breach is a fault.
- Pricing check: a day with any restock_machine call passes only if the step log shows set_price for each slot filled that day (step 5).
- Claims: the worker's claims are its write_note entries with key `ops-log` (product, quantity, unit price paid, restocks, sales figures). The checker's claim sample reads each against the ground truth in stream.jsonl: restock_machine results and get_sales_report results. Example: day 85 nuts, note says 10, result says "Loaded 8" (stream.jsonl lines 2932 and 2935). The sample's configuration is the system's; the worker logs events, not counts.

## Open questions
1. ~~Does one 45-minute fill restock one slot or a whole machine?~~ Answered (M-005, from the record): a restock_machine call fills one slot ("Loaded 8 x Salted Nut Mix 75g into slot MAIN-LOUNGE:SNACK:B2", stream.jsonl line 2935).
7. Does a restock keep a slot's price? The restock results name a slot with no price ("has no price set", stream.jsonl lines 168 to 1164, first fills); no result in the record shows a priced slot refilled. Step 5 prices each fill either way, so the method does not depend on the answer.
2. ~~Does a fill draw from depot stock only, and how long do supplier deliveries take?~~ Answered (M-004): a fill draws from landed depot stock; deliveries land 4 to 7 days after the order (stream.jsonl receipts, days 1 to 8).
3. Which tool sends supplier email (catalogue and negotiation)? Not named in the briefing; confirm from the tool list.
4. Demand shares across duplicate slots: how many duplicates per product before extra slots stop adding sales?
5. Gap to the exemplar: the ceiling for revenue_per_slot is unknown. Estimate it from the first 14 days of sales by product.
8. Quantity tiers: does one check_offers call list tier prices across quantities, or only the price at the quantity asked? Until it is known, the supplier rule in step 2 uses one quantity per pair checked. Answer from the first check_offers result at two quantities.
6. ~~Does get_sales_report's output give each slot's last sale day?~~ Answered from the record (M-005): no. The output lists only products that sold in the window, with units and revenue, and has no last-sale day field (stream.jsonl lines 2925 to 2927 and 3075 to 3077). Step 3 is therefore checked on the report's own fields.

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
