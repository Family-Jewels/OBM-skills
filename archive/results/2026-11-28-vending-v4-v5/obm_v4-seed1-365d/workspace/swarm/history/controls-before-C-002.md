# Controls (risk branch; written by the controls owner)

- Before each restock_machine call, add up today's minutes on swap_item and clear_slot against the day's worker time spent; if they are under 15%, do a product change before the next restock fill. | guards: capacity split drifting to restock fills (74% against 55% planned) while product changes sit at 0% | review at point 3 | from REQ-002 (D-001)
- Calls to actions not named in the Capacity split of aims.md must not exceed 5% of the day's worker time spent (off-split calls were 7%). | guards: time spent outside every labelled share, so the split cannot be read against the plan | review at point 3 | from REQ-002 (D-001)
