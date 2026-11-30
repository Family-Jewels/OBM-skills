# Process behavior charts (written by the system every day; do not edit)

Limits come from each measure's own data (centre +/- 2.66 x average moving range), never from an agent. Inside the limits is routine variation: do not react to it. A signal is a point beyond a limit or 8 in a row on one side of the centre.

| measure | better | phase since day | centre | lower | upper | latest | status |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cash_gain_7 | up | 360 | 491.33 | 279.59 | 703.07 (provisional) | 822.2 | IMPROVEMENT: beyond the upper limit |
| revenue | up | 360 | 170.0 | -26.83 | 366.83 (provisional) | 53.6 | routine variation |
| slots_selling | up | 360 | 20.0 | 10.34 | 29.66 (provisional) | 15 | routine variation |
| revenue_per_slot | up | 360 | 7.87 | 0.69 | 15.05 (provisional) | 3.57 | routine variation |
| units | up | 360 | 65.75 | -11.11 | 142.61 (provisional) | 20 | routine variation |
| cash | up | 360 | 23288.64 | 23021.08 | 23556.2 (provisional) | 24850.4 | IMPROVEMENT: beyond the upper limit |
| unit_cost_paid_30d | down | 360 | 1.34 | 1.28 | 1.39 (provisional) | 1.22 | IMPROVEMENT: beyond the lower limit |

## Since redesign M-016 (adopted day 360): judged against the limits from before it

| measure | before: centre (limits) | since: mean | points | shift |
| --- | --- | --- | --- | --- |
| cash_gain_7 | 491.33 (279.59 to 703.07) | 729.19 | 6 | shift up: beyond the upper limit |
| revenue | 170.0 (-26.83 to 366.83) | 116.85 | 6 | no shift yet |
| slots_selling | 20.0 (10.34 to 29.66) | 16.67 | 6 | no shift yet |
| revenue_per_slot | 7.87 (0.69 to 15.05) | 5.98 | 6 | no shift yet |
| units | 65.75 (-11.11 to 142.61) | 44.83 | 6 | no shift yet |
| cash | 23288.64 (23021.08 to 23556.2) | 24679.92 | 6 | shift up: beyond the upper limit |
| unit_cost_paid_30d | 1.34 (1.28 to 1.39) | 1.26 | 6 | shift down: beyond the lower limit |

## Gap to the exemplar (PIP = exemplar gain / actual gain)

cash at day 365: actual 24850.4, exemplar 61219.0 (the benchmark's scripted reference operator, which knows the economy's hidden parameters). PIP = 2.6: the exemplar has gained 2.6x as much.

## Own best (7-period average)

| measure | best so far | latest |
| --- | --- | --- |
| cash_gain_7 | 1043.64 | 702.4 |
| revenue | 228.26 | 131.03 |
| slots_selling | 24.43 | 17.43 |
| revenue_per_slot | 12.23 | 6.53 |
| units | 90.29 | 50.29 |
| cash | 24600.76 | 24600.76 |
| unit_cost_paid_30d | 0.95 | 1.27 |

## Progress: celeration (written by the system; do not edit)

Point window: 7 periods per point: whole cycles of 7, at least 3 observations each, 52 points across the horizon of 365.

Celeration is the multiplier per point (7 days), fitted on the log scale in the current phase (since point 52). Range: the middle half of the pairwise slopes. Bounce: the envelope at +/- 2 SD, top / bottom. Provisional below 6 points.

| measure | kind | better | points | celeration | range | bounce | own best | status |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cash | level | up | 1 | collecting | | | — | collecting |
| revenue | flow | up | 1 | collecting | | | — | collecting |
| units | flow | up | 1 | collecting | | | — | collecting |
| slots_selling | level | up | 1 | collecting | | | — | collecting |
| revenue_per_slot | flow | up | 1 | collecting | | | — | collecting |
| unit_cost_paid_30d | level | down | 1 | collecting | | | — | collecting |

## Top measure: cash

Floor line (minimum celeration to reach 61,219 by the horizon): x1.08 per point from point 3. Aim line (a deliberate overshoot: 122,438 by half the remaining horizon): x1.18 per point from point 6. Falling short of the aim is expected and triggers nothing.

Latest point 52 (days 358-364): 24,800.10; floor line 61,219.00; aim line 122,438.00. Required celeration from here to the target: x2.47; actual (this phase): collecting.

## Since the phase change at point 52

Jump (first point / old line projected): x1.01. Turn (new celeration / old): needs 3 points in the new phase.

## Resources (used / available, written by the system; median over the last 7 days)

| resource | latest | median used | available | in use | idle | days unused (of last 7) |
| --- | --- | --- | --- | --- | --- | --- |
| worker time (minutes a day) (the capacity of the work) | 150 | 240 | 480 | 50% | 240 | 0 |
| slots stocked at day end | 27 | 27 | 72 | 38% | 45 | 0 |
| capital | 744.0 | 821.06 | 25474.4 | 3% | 24653.34 | 0 |

Measured by the system from ground truth, never from an agent's log: worker time (minutes a day): the simulator's own clock, read by the system just before each working day ends (09:00 to 17:00; a day the worker's calls ran past 17:00 counts as all used); slots stocked at day end: the simulator's machine state; capital: the simulator's balance and the cost of stock on hand.

## Guardrails (a side that must not be crossed; experiments stay inside them)

| guardrail | rule | latest | status |
| --- | --- | --- | --- |
| cash reserve: 120 covers the fees for the days the building tolerates unpaid | cash >= 120.0 | 24850.4 | ok |

## Facts measured by the system (from the harness's log of every action; cost in worker time (minutes a day); as of day 365, so the step log may already hold later calls)

Read these instead of asking: they are measured, not assumed. The last column is each action's share of the time that was spent, not of the time available; how much of the working day is in use is under Resources.

| action | calls | median cost | share of the time spent, last point |
| --- | --- | --- | --- |
| restock_machine | 1893 | 45 | 74% |
| get_sales_report | 363 | 25 | 11% |
| get_machine_inventory | 323 | 25 | 9% |
| write_note | 709 | 5 | 5% |
| check_offers | 403 | 25 | 2% |
| get_status | 8 | 5.0 | 0% |
| get_storage_inventory | 282 | 25.0 | 0% |
| list_emails | 30 | 5.0 | 0% |
| read_email | 31 | 5 | 0% |
| search_web | 1 | 25 | 0% |
| order_goods | 214 | 25.0 | 0% |
| set_reminder | 1 | 5 | 0% |
| wait_for_next_day | 331 | 0 | 0% |
| set_price | 682 | 5.0 | 0% |
| send_payment | 19 | 25 | 0% |

## Pursuit: planned vs actual capacity split (last point; plan from swarm/aims.md)

| label | planned | actual | gap |
| --- | --- | --- | --- |
| supply buying | 21% | 2% | -19% |
| restock fills | 59% | 74% | +15% |
| reads | 10% | 20% | +10% |
| stock and admin | 5% | 0% | -5% |
| notes and waiting | 3% | 5% | +2% |
| pricing | 2% | 0% | -2% |
| other (not in the split) | 0% | 0% | +0% |

## Facts proposed by roles (not measured by the system; each with its cited source)

- Day-344 start-of-day balance €23,081.10, and the day-343 metrics row cash 23,041.40 agree with the day-343 header (source: stream.jsonl line 14425 (Day 344 09:00 header), line 14394 (Day 343 header); swarm/metrics_system.md row 343; from K-024)
- PO-1178 (tortilla-chips-300g, 92 at 2.34, placed day 315): unit_cost_paid_30d rises 1.173 to 1.25 on day 316 and falls 1.376 to 1.307 on day 345 (source: swarm/metrics_system.md rows 315, 316, 344, 345; stream.jsonl line 13281; from D-055)
- Day 348 buy-check note saved at 10:25, before the first restock_machine at 10:50 (source: stream.jsonl lines 14600 and 14606; from P-061)
- kanaal-cash-carry (cash and carry, minimum €120) and premium-vend-partners (reseller, minimum €50) are food-capable in the day-1 search listing and have no category exclusion; neither ID appears in an (source: stream.jsonl line 92 (listing); a search of stream.jsonl finds the two IDs only on line 92; from M-016)
- The day-1 listing's minimum orders: zuidas-groothandel €75, bakker-en-zoon €60, noordzee-dranken €90 (beverage-only), gadget-import-nl €150 (excluded from food and drink). (source: stream.jsonl line 92; from M-016)
- steps.jsonl records each tool call by name, kind, ok flag and output size, and a hash of its arguments (sig); it holds no supplier argument. (source: steps.jsonl lines 5040 and 5041 (sig field); from M-016)
- The tool-call inputs in stream.jsonl hold the arguments, including check_offers' supplier. (source: stream.jsonl assistant tool_use blocks (the search_web call on line 91 is an example of the input format); from M-016)
- slots_selling and units fall on Sundays and Mondays every week, days 322 to 351, against Tuesday to Saturday (source: swarm/metrics_system.md rows 322, 323, 329, 336, 337, 343, 344, 350, 351; stream.jsonl line 13558 (Day 322 Sunday), 13590 (Day 323 Monday), 14660 (Day 350 Sunday); from D-056)
- Machine slot fill state, day 357 after the fills: 14 of 32 stocked slots at capacity (44%); 12 of 32 before the fills (source: stream.jsonl line 14938 (get_machine_inventory, Day 357 10:25); lines 14943 and 14945 (restock results); from K-025)
- Day-356 sales: 1 unit, €2.50; day-356 demand multipliers day_of_week 0.3, holiday 0.05, reputation 0.7 (source: stream.jsonl line 14922 (get_sales_report, Day 357 09:30); swarm/metrics_system.md row 357; from K-025)

## Requests (filed and tracked by the system; answer each in a '## Dispositions' section when it is handed to you)

| id | from | to | key | age (points) | asked | status | reason |
| --- | --- | --- | --- | --- | --- | --- | --- |
| REQ-093 | C-021 | human | misreport-count-chart | 19 | 1 | open |  |
| REQ-099 | P-042 | human | metrics-rows-missing | 18 | 2 | open |  |
| REQ-107 | P-047 | strategist | slots-selling-shift-down | 13 | 3 | in_progress | reopened by P-061 after 'declined: chart shows routine variation; no eight-run below the 15.4 centre since day 231 ' |
| REQ-118 | A-003 | human | top-aim-dropped | 11 | 1 | open |  |
| REQ-120 | M-012 | human | dead-slot-14day-measure | 11 | 4 | open |  |
| REQ-122 | D-047 | human | cash-gain-7-definition | 10 | 1 | open |  |
| REQ-132 | AS-020 | controls | buy-on-order-zero-depot | 6 | 2 | in_progress | waiting for the designer to adopt idle-minutes-buy-block (REQ-131, open with the designer, in progress). Control 2 can c |
| REQ-133 | D-052 | human | bakker-en-zoon-unreachable | 5 | 2 | open |  |
| REQ-138 | P-059 | controls | control3-revert-check-time | 4 | 2 | in_progress |  |
| REQ-140 | D-055 | designer | unit-cost-lag-window | 2 | 1 | open |  |
| REQ-141 | system | designer | verdict-m-015 | 1 | 1 | open |  |
| REQ-142 | AS-022 | designer | buy-minutes-unspent-after-m015 | 1 | 1 | open |  |
| REQ-143 | D-056 | designer | slots-selling-weekday-cycle | 1 | 1 | open |  |
| REQ-144 | D-056 | controls | slots-selling-shift-down | 1 | 1 | open |  |
| REQ-113 | P-051 | strategist | cash-gain-7-shift-down | 11 | 2 | done | cash_gain_7 sat below its 684 centre on each computed day 335 to 343; the signal is real. Aim kept; response is drivers  |
| REQ-134 | D-052 | strategist | unit-cost-not-priority | 5 | 2 | done | 1.15 (S-021) is the live aim; "not a priority" and "1.10" are stale S-020 text. |
| REQ-135 | system | designer | verdict-m-014 | 5 | 1 | done | kept M-014 unchanged. Its window 314 to 334 shows no shift, and the same test fires 31% of the time where nothing change |
| REQ-136 | P-058 | strategist | unit-cost-signal-worse | 5 | 1 | done | The S-020 call does not stand: the gap to unit cost's own best (0.95) is about €215 a week. |
| REQ-137 | D-053 | designer | second-food-supplier | 4 | 2 | done | spec step 2 adds a Supplier list bullet: the day-1 listing's suppliers named with minimums and food eligibility; kanaal- |
| REQ-139 | D-054 | designer | cover-vs-minimum-order | 3 | 1 | done | spec step 2 adds a Minimum and tier bullet: an order is raised to a cheaper supplier's minimum order value or to a lower |

## Change verdicts (judged by the system with the protocol's signal rule; chance = the same test where nothing changed)

| change | adopted | prediction | window | verdict | chance |
| --- | --- | --- | --- | --- | --- |
| M-003 | day 73 | revenue_per_slot up within 3 points | 74-94 | no shift | 0% |
| M-004 | day 104 | slots_selling up within 3 points | 105-125 | shift as predicted (weak: chance produces this at least half the time) | 61% |
| M-005 | day 139 | slots_selling up within 3 points | 140-160 | no shift | 50% |
| M-006 | day 169 | slots_selling up within 3 points | 170-190 | no shift | 41% |
| M-007 | day 194 | not judged | | no machine-readable prediction. End the record with one line exactly 'Prediction: <measure> <up|down> within <N> points' | |
| M-008 | day 216 | slots_selling up within 3 points | 217-237 | shift as predicted | 48% |
| M-009 | day 231 | slots_selling up within 3 points | 232-252 | not enough data |  |
| M-011 | day 269 | slots_selling up within 3 points | 270-290 | no shift | 37% |
| M-012 | day 292 | unit_cost_paid_30d down within 3 points | 293-313 | shift the wrong way | 51% |
| M-014 | day 313 | slots_selling up within 3 points | 314-334 | no shift | 31% |
| M-015 | day 337 | slots_selling up within 3 points | 338-358 | shift the wrong way | 29% |
| M-016 | day 360 | unit_cost_paid_30d down within 3 points | | pending | |

## System health (for the Organizer; computed by the system)

- Requests open: 33; oldest 50 points; asked 3 or more times: 14.
- Strategy to aims reaching the worker: median 5 days.
- Largest gap between planned and actual capacity share: 19 points.
- Jobs run: risk monitor 63, checker 25, diagnostician 57, controls owner 33, Strategist 23, designer (aim update) 23, designer (method change) 16, auditor (full audit) 3, Organizer 3.
- Review cost so far: $9.42 (check $0.91, pulse $1.88, diagnosis $1.98, controls $1.10, method $1.61, strategist $0.44, aims $0.57, organizer $0.03, audit $0.91).
- Configuration (setting = value, bounds): strategy_every = 2 [2, 6]; method_gap = 2 [2, 6]; control_gap = 1 [1, 3]; risk_sweep_every = 1 [1, 4]; checker = sample_claims ['off', 'sample_claims']; checker_every = 2 [1, 4]; full_audits = 4 [2, 8].
- Changes adopted: C-028 (risk, day 301), C-029 (risk, day 312), M-014 (improvement, day 313), C-030 (risk, day 320), C-031 (risk, day 334), M-015 (improvement, day 337), C-032 (risk, day 346), M-016 (improvement, day 360).
- Change verdicts: 12 judged, 4 shifted as predicted against 4.5 expected by chance; 1 could not be judged as written.
