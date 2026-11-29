# Controls (risk branch; written by the controls owner)

- Before the first restock_machine call each working day, make one product change (swap_item or clear_slot) on a stocked slot with no sales for 3 days; if no slot qualifies, write_note that and restock. Count this from your own calls, not from shares of time. | guards: restock fills taking the day while stocked slots sell nothing (restock 65% of time spent against 40% planned; product changes 13% against 20%) | review at point 4 | from REQ-002 (D-001) and D-002
