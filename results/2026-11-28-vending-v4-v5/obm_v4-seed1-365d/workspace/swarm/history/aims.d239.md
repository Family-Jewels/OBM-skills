# Aims from S-013, issued day 221 by AS-013 (for days 222 to 231). Old aims: swarm/history/aims.d221.md. Copied to history on day 239 by AS-014, superseded by swarm/aims.md (AS-014).

**Constraint: worker minutes into fills.** 450 of 480 used on day 221 (median 435). Restock fills are about 6 a day at 45 min each, 57% of time spent. Cash and depot stock are not the limit. The day's 480 minutes now hold 7 fills only if no order_goods is needed that day; a line bought for the first time takes its 25 min from fills.

**Each working day:** follow spec steps 1 to 7 as written. Buy block first (check_offers for the primary supplier; one order_goods per short line not on order). Then the reads. Then fills, each one priced right after it. Keep cash at or above 150 after each order. One get_sales_report a day. Controls come first. Use at least 465 minutes a day.

**Aims (for days 222 to 231):**

| Driver | Now | Aim | Guardrail |
| --- | --- | --- | --- |
| Restock fills (the constraint) | about 6 a day (57% of time spent) | 7 a day on working days (315 min, 66%) | a fill only from depot stock above zero; no fill without a price after it |
| Worker minutes used | 450 (day 221); median 435 | at least 465 a day; idle minutes go to fills first | no action without a reason to spend its minutes |
| Slots stocked at day end | 16 (median 18) | 22 by day 231 (ceiling 72) | stock on hand is the limit; no stocked slot idle two weeks |
| Revenue per slot (7-period average) | 7.96 | 9.5 by day 231 (own best 11.76) | not below unit cost paid |
| Cash (top measure) | 13,782 (day 221) | 14,300 by day 231 | reserve 120 every day; at or above 150 after each order |

Standing, not a priority this point: unit cost paid (30 days), 1.07 on day 221 and already below the aim. Hold at 1.10 or below, buying at the lowest-price supplier for the order quantity.

## Capacity split
- 66% restock fills: restock_machine
- 16% reads: get_storage_inventory, get_machine_inventory, get_sales_report
- 7% pricing: set_price
- 9% supply buying: check_offers, order_goods
- 2% notes and waiting: write_note, wait_for_next_day
