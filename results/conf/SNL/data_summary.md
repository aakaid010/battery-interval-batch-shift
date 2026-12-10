# SNL: data summary (confirmatory)

* Cells in zip: 61; kept: 48; dropped: 13
* Features used (10): Q2, Q10, Q100, Qmax_minus_Q2, slope_91_100, intercept_91_100, chg_time_2_6, T_max, T_mean, T_min
* dQ features dropped: Qdlin usable in 0/48 kept cells (< 90%)
* Cycle life (kept): min 138, median 388, max 3771
* Agreement with BatteryLife labels: 5/47 identical; median diff -14, max abs diff 393 cycles (diagnostic only)
* Isolated EOL crossings (next-5-cycle median above threshold): 6/48 kept cells (diagnostic only)
* Nominal capacity (Ah): [1.1, 2.7, 2.88, 3.0, 3.2]

| group | cells | kept | dropped | cycle life min | median | max |
|---|---|---|---|---|---|---|
| 15C | 9 | 8 | 1 | 138 | 178 | 518 |
| 25C | 34 | 24 | 10 | 153 | 386 | 3121 |
| 35C | 18 | 16 | 2 | 228 | 529 | 3771 |

Drop reasons: never reaches #.#% of nominal: 9, cycle life # <= #: 4
