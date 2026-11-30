# Aims for point 20 (days 134 to 140), set on day 137 after redirect S-007

**Constraint: depot stock that has landed.** Stock lands only from supply buying, and buying is the short step: 9% of the day against a 45% plan. Restock fills take most of the time spent, but the depot is empty, so they find little to load. Worker time is not the limit (400 of 480 minutes, median). Capital is 7% in use.

**Buy first, every working day (spec step 2):** check_offers, then one order_goods per short line at the 14-day cover, before the first restock_machine. Keep cash at or above 150 after each order. Then fills, from the depot read.

**Stretch aims (7-day medians unless stated):**
1. Supply buying: 40% of the day (192 min), first claim, on every short line. From 9%.
2. Slots stocked at day end: 12 (from 10; latest 7). Orders placed from day 134 land on days 138 to 147, so most of the gain shows after day 140.
3. slots_selling: 16 (7-period average; latest 17). Guardrail: no stocked slot idle two weeks.
4. revenue_per_slot: 9 or more (7-period average 9.15). Guardrail: not below unit cost paid.
5. unit_cost_paid_30d: 1.10 or below by day 140 (from 1.124; 1.147 on day 133). Basis: chart centre 1.09. Guardrail: cash at or above 150 after each order.
- Top measure, cash: 8,000 by day 140 (stretch; latest 7,626 on day 137). Reserve 120.

## Capacity split
- 47% supply buying (first claim, before any fill): check_offers, order_goods, send_payment
- 28% restock fills (only products the depot read shows in stock): restock_machine
- 10% reading state: get_storage_inventory, get_machine_inventory
- 6% sales check: get_sales_report
- 7% pricing (set_price after each fill): set_price
- 2% notes and waiting: write_note, wait_for_next_day
