# Tongji: data summary (confirmatory)

* Cells in zip: 130; kept: 92; dropped: 38
* Features used (7): Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6
* dQ features dropped: Qdlin usable in 0/92 kept cells (< 90%)
* T_max dropped: NaN for every kept cell
* T_mean dropped: NaN for every kept cell
* T_min dropped: NaN for every kept cell
* Cycle life (kept): min 118, median 364, max 546
* Agreement with BatteryLife labels: 0/0 identical; median diff nan, max abs diff nan cycles (diagnostic only)
* Isolated EOL crossings (next-5-cycle median above threshold): 1/92 kept cells (diagnostic only)
* Nominal capacity (Ah): [2.5, 3.5]

| group | cells | kept | dropped | cycle life min | median | max |
|---|---|---|---|---|---|---|
| Tongji1 | 66 | 47 | 19 | 118 | 207 | 450 |
| Tongji2 | 55 | 36 | 19 | 194 | 386 | 546 |
| Tongji3 | 9 | 9 | 0 | 425 | 459 | 474 |

Drop reasons: never reaches #.#% of nominal: 29, cycle life # <= #: 9
