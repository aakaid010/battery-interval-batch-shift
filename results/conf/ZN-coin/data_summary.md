# ZN-coin: data summary (confirmatory)

* Cells in zip: 140; kept: 95; dropped: 45
* Features used (7): Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6
* dQ features dropped: Qdlin usable in 0/95 kept cells (< 90%)
* T_max dropped: NaN for every kept cell
* T_mean dropped: NaN for every kept cell
* T_min dropped: NaN for every kept cell
* Cycle life (kept): min 102, median 184, max 1460
* Agreement with BatteryLife labels: 2/95 identical; median diff -2, max abs diff 45 cycles (diagnostic only)
* Isolated EOL crossings (next-5-cycle median above threshold): 1/95 kept cells (diagnostic only)
* Nominal capacity (Ah): [0.0002, 0.0003, 0.0004, 0.0005] ...

| group | cells | kept | dropped | cycle life min | median | max |
|---|---|---|---|---|---|---|
| package1 | 98 | 73 | 25 | 102 | 172 | 1460 |
| package2 | 31 | 12 | 19 | 138 | 378 | 742 |
| package3 | 11 | 10 | 1 | 106 | 217 | 364 |

Drop reasons: cycle life # <= #: 23, never reaches #.#% of nominal: 22
