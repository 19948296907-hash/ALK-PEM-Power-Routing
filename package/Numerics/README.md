# Reproducing the analytical examples and hourly allocation study

## Quick start

Use Python 3.10 or later. Only the standard library is required. In this folder run

    python run.py

The default run reads the six CSV inputs, writes a separate `rerun/` directory and checks it against all 30 CSVs in `results/`. To choose a fresh output directory use `python run.py --out trial`. The script checks row and column counts and compares text exactly. For numeric values it allows a relative tolerance of 10⁻¹⁰ or an absolute tolerance of 10⁻⁹. Import capacity ratios as text in spreadsheets.

This numerical package supplies the plot values and table calculations. The parent directory contains the figure register in `Figure_sources.csv` and the literature checks in `Search_audit/`. Run `python ../Search_audit/verify_search.py` from this folder to check the recorded search counts. The calculations do not require access to laboratory instruments or a weather server.

## Laboratory summaries and Section 7.1

`inputs/alk_scans.csv` contains the retained-window summaries at 26 matched voltage settings in each of two alkaline cell scans. The instrument summaries exclude the first 10 seconds at a setting. For the 15 cm² cell, `anchors.py` computes the absolute current difference at each setting as 100 × |I₂ − I₁| / I₁. The mean, median and maximum across settings are 4.866%, 4.919% and 7.339%.

At each set point, average measured voltage and current separately across scans. Select the 16 settings from 1.70 to 2.00 V, which also satisfy the current density cutoff of 23 mA/cm². Fit current on measured voltage by ordinary least squares. The fit is I = 10.00627950 V − 16.85242192. Rearranging gives V = 1.68418461 + 0.09993724 I with R² = 0.99057289. The slope describes the selected operating range. The 2.00 V setting gives 2.001 V and 3.31755 A, whose product is 6.63841755 W.

`inputs/pem_segments.csv` contains counts, means and extrema for the five PEM segments at 3.5 V. Each segment receives equal weight when calculating mean current and voltage. Multiply these two means to obtain 30.84543562 W. The sample standard deviation uses four degrees of freedom. Weighting the mean currents by record count instead gives 8.98051 A over 240 records.

The summary files permit recalculation of the electrical reference powers. The product of mean current and mean voltage need not equal the mean of instantaneous powers. We do not interpret either product as a measured hydrogen yield. The analysis uses the rounded powers in `results/anchors.csv` and the data in `results/Fig26a_data.csv` and `results/Fig26b_data.csv`.

### Measurement windows and alternative weights (Table S9)

* `inputs/alk_windows.csv` reports the retained count, current range and more precise voltage and current means by setting. We counted 10,217 and 10,204 records before the 10 s cut at each setting, excluding conditioning. After the cut 7,650 and 7,647 remain. The 52 pairs of means agree with the instrument summaries to four decimal places. Both ways of calculating the power at the 2.00 V setting give 6.6384 W to four decimal places.
* `inputs/pem_endpoints.csv` gives elapsed time from first to last reading and the means of the first and last 3, 5 and 10 readings of each segment. The five-reading differences range from 0.0674 to 0.5198 A. All three window lengths give a positive difference in every segment. Sampling intervals and durations differ. Positive changes alone cannot establish the cause, a drift rate or equilibration. See `results/pem_end_changes.csv`.
* `anchor_checks.py` weights both means by segment size as an alternative to equal segment weights. Weighting all records equally changes the share of the 140-reading segment from 20% to 58.3% and gives 31.4234 W. The two sets of weights apply to the same measurements. With ALK at 6.6384 W the new total is 38.0618 W. This comparison changes total rating.
* `results/weighting.csv` pairs the two cases by city. Reweighting increases A's positive ALK hours below the floor by 16–30 and decreases the minimum combined starts by 4–13. The PEM start differences B minus A and C minus A remain unchanged. These comparisons assume a 40% ALK floor and zero PEM floor.

The original logs and timestamps are outside the archive. The code checks the supplied summaries and endpoint means. It cannot reconstruct individual readings, validate the choice of time windows or calibrate transient response, gas purity or service life.

## PV inputs and optional source check

The 15 EnergyPlus Chinese Standard Weather Data (CSWD) files represent one typical year per station. `inputs/stations.csv` records city, study group, station code, relative ZIP path, SHA-256 of the decompressed EPW, annual horizontal irradiation, modeled PV energy and capacity factor. The climate groups are the strata used in the study. See the [EnergyPlus description of Chinese Standard Weather Data](https://bigladdersoftware.com/epx/docs/9-1/auxiliary-programs/source-weather-data-formats.html) for the source dataset from Tsinghua University and the China Meteorological Bureau.

`inputs/pv_hourly_W.csv` contains derived available PV power in watts, one column per city and 8,760 consecutive rows. Hour 1 ends at 01:00 on 1 January, local standard time. Each city starts with the units off. There is no wraparound between years. The station file supplies annual irradiation for Table S2 in the offline run.

Original meteorological files are excluded. To independently verify source hashes, dates, annual irradiation and every modeled hourly input, place the matching station ZIPs under their listed relative paths and run

    python run.py --weather CHN_China --out from_epw

The argument is the parent directory of the provincial subfolders. The EPW reader skips eight header lines and checks the time sequence, station code and missing-value bounds. Hourly mean irradiance G in W/m² has the same numerical value as the hourly global horizontal irradiation in Wh/m² (column 14). Dry-bulb temperature Ta in °C comes from column 7, counting columns from one. The assumed nominal operating cell temperature is 45 °C.

    Tc = Ta + 25 G / 800
    v  = 46.851 (G / 1000) max(0, 1 − 0.004 (Tc − 25))

Summing the hourly powers over one-hour intervals yields annual Wh. The capacity factor divides annual energy by 46.851 W × 8,760 h. The scenario uses horizontal radiation and does not model tilted modules, plant outages or auxiliary loads.

## Hourly commands and Sections 7.2–7.3

`dispatch.py` uses ALK rating a = 6.6384 W and PEM rating b = 30.8454 W at the reference split. These rounded anchors came from different devices. Their ratio, labeled 1:4.65, defines one scenario. Each rule receives the same PV input v and sends the remainder after ALK allocation to PEM, capped at b. Excess power is curtailed. At the reference setting F = 0.40.

* A divides v proportionally up to rated power. ALK receives min(a, va/(a+b)). The equivalent complementary fraction calculates the PEM share.
* B uses a trailing six-hour mean including the current hour, with the available prefix at the start of the year. ALK can operate when v ≥ Fa and the mean reaches 0.55a after an off hour or 0.30a after an on hour. ALK then receives min(v, a, max(Fa, mean)). Otherwise it receives zero.
* C keeps the proportional ALK command only when it reaches Fa. Otherwise ALK receives zero.

One start means entry into strictly positive commanded power after a zero hour or a positive first hour. Neither a zero hour nor entry into it counts as a start. A start is a command transition. The reference case assumes no minimum PEM power. The stress test below changes this assumption. All cases omit restart delay, standby consumption, grid exchange and storage. PV utilization divides electricity assigned to the two stacks by total available PV energy.

| Results | Interpretation |
| --- | --- |
| `capacity.csv`, `Table_4.csv`, `Table_5.csv` | 270 city, capacity and rule combinations. One sweep fixes ALK, the other fixes total capacity at 37.4838 W. Count the common reference split once. |
| `paired.csv`, `capacity_contrasts.csv` | 90 within-city differences and six summaries. XY means X minus Y. The suffix pp denotes percentage points. Values smaller than 10⁻¹⁰ pp in magnitude arise from rounding. |
| `Table_S2.csv`, `Table_S3.csv` | Reference city results and the sweep at fixed ALK capacity. |
| `controls.csv`, `Table_S4.csv` | 330 rows for A and B under 11 listed settings. Each group includes the same reference case. The floor sweep scales the two mean thresholds to 1.375F and 0.75F. |
| `clearance.csv` | Each uninterrupted positive ALK run contributes one minimum signed clearance to the classification. A negative run can also touch rated power. No reference run touches the exact lower limit. |
| `conditional_yields.csv` | Conditional B minus C output changes under a 1 g/kWh advantage for either technology. Both columns apply assumed constant yields to the modeled electricity shift. |

All paired differences precede aggregation across cities. The 1 h mean equals the current PV value exactly. Computing each window directly avoids counting tiny residuals as positive PEM power. A Boolean state check verifies this case independently of residual subtraction. The additional PEM starts under B versus A range from 237 to 486 for 1 h and from 127 to 253 for 6 h. C adds none at the reference split with no PEM minimum.

### Figure data from the hourly results

* Figure 10 uses Guangzhou, the city with the median B minus A increase in PEM starts. The selected day is the first with continuous daytime PV, one PEM entry under each of A and C and more than one under B. The calculation retains the prior state across midnight.
* Figure 16 divides rated ALK hours by positive ALK hours for each rule. The companion panel shows the change in annual electricity.
* Figure 17 reports minimum, median and maximum changes in PEM starts across cities. Figure 27 shows paired changes under the capacity sweeps.
* Figure 21 assumes equal starting histories and budgets for one damage mechanism, constant loss r > 0 per positive ALK hour and extra loss w ≥ 0 per start. Damage under B minus C equals r ΔH − w ΔN. ΔH counts B minus C hours and ΔN counts C minus B starts. Ten cities have a positive threshold w/r = ΔH/ΔN. In the other five, B adds both hours and starts, so the threshold field is blank. These calculations supply no measured damage rates.

## Analytical checks in Section 3.5

`criteria.py` calculates the curves in Figures 6 and 7 and the two examples in `joint_example.csv` using the stated illustrative assumptions.

* Figure 6a divides sinusoidal peak ramp demand by 0.020 kW/s with 60 s recovery. This term alone does not test tracking error. Figure 6b uses fixed 4 and 10 kW production limits, normalized by 10 kW.
* Figure 7a plots 100/N percent of remaining allowance per equal-weight additional event. For the separate illustration of Ex, other exposure consumes 80% and each extra event consumes 0.5% of the initial remainder. Only the event counts come from the city calculations.
* Figure 7b adds two sinusoidal loads with mean 0.4 and amplitude 0.2 each, at available capacity fractions 1 and 0.9. The joint example assumes that the two auxiliary loads can shift independently and that tracking error stays below the ramp term.

The joint example yields DF = 1.20 for aligned loads and 0.927 for opposing loads. The hourly records cannot establish Ro, tracking error, gas purity, calibrated exposure or simultaneous auxiliary demand. The joint test remains incomplete for the three city rules.

## Minimum combined starts (Table S10)

The reference comparison fixes d = min(v, a + b) at every hour. ALK is either off or in [L, a] with L = 0.40a. PEM can take any value in [0, b]. Initially both units are off. Each entry counts once, so simultaneous starts count twice. There is no minimum on-time, start delay or terminal penalty. Here b > a > L > 0, and no supplied v equals L. Rules B and C attain the same hourly plant target at the reference split. A violates the ALK floor.

### A minimum attainable without forecasts

Let R count maximal runs with v > 0 and K count maximal blocks with v > L containing an hour with v > b. Each positive run requires at least one start. In a run with a counted block, PEM must start because ALK alone cannot absorb the target when v > b > a. Each counted block forces an additional ALK start because the target then exceeds b, and ALK must be off between blocks. Thus the combined count is at least R + K.

Start ALK at the first v > b. Keep it on until v < L. When ALK is off, set its command x to zero. When on, define lo = max(L, d − b) and hi = min(a, d). Low assigns x = lo and Mid assigns x = (lo + hi)/2. PEM always receives d − x. At d = a + b set x = a exactly. These rules require only the current PV value and one bit of ALK history. Both keep PEM positive at every positive v and start ALK once per counted block. They attain R + K with the same two on/off sequences.

A four-state dynamic program checks the count in `minimum_starts.py`. Both off is feasible only for d = 0, PEM alone for 0 < d ≤ b, ALK alone for L ≤ d ≤ a and both on for L < d ≤ a + b. Each step minimizes the previous cost plus the number of newly active units over feasible predecessor states. At the end, take the least cost across final states.

* `results/causal_starts.csv` gives the 15 reference comparisons. R = 5,534 and K = 2,275 pooled across sites. The minimum per city ranges from 449 to 619 with median 515. Low spends 12,585 of 16,261 active ALK hours at the floor and Mid spends zero. Both reach the upper ALK limit for 1,250 h. Mid gives positive clearance in 1,503 runs. The remaining 772 include full plant power, forcing both stacks to their ratings. Per-stack electricity differs under the two schedules.
* `results/minimum_grid.csv` crosses 15 series, the five distinct rating pairs in Table 5 and four ALK floor fractions (20%, 30%, 40%, 50%). The bound, dynamic program and constructed counts agree for all 300 cases. They reuse the same 15 PV series. Comparisons against B and C use only the reference split and 40% ALK floor. For other settings B can miss the target.
* `offline_starts.py` also uses the full PV trace. It assigns the lower endpoint throughout each counted block, even before the first v > b. This earlier construction reaches the same count with 22,233 of 25,909 active ALK hours at the floor. See `results/offline_starts.csv` for the paired excess over the minimum. The minimum, median and maximum excesses are 280, 379, 506 for B and 145, 223, 309 for C.

These statements concern entries into positive commands. They provide no optimum for gas purity, operating life, yield or cost. A positive PEM floor or delayed starting can make the hourly target infeasible.

### Additional verification

    python check_small.py
    python independent_check.py --results rerun
    python independent_check.py --results rerun --weather CHN_China

The first command enumerates complete feasible state paths on 10,000 four-step toy traces, using a = 4, b = 7, L = 2 and the ten values listed in the script. A separate boundary example shows why an exact tie must be handled explicitly. At v = (8, 2, 8), both devices must run at the two ends. At least one must stop in the middle. The minimum is three starts. Treating the whole v ≥ L interval as one uninterrupted two-unit block would give a wrong count.

The other two commands are alternatives. They require NumPy. Omit `--results rerun` to use the supplied reference tables. The script imports none of the dispatch code. It scales W by 9 × 10¹² to use integer comparisons for the ratings, windows and switching thresholds in the supplied cases. It uses the most recent on and off threshold crossings, and a forward and reverse pass for the full-block case. Energy aggregation uses floating point. With original weather archives it also verifies exact agreement of the scaled PV series, using dry-bulb temperature in hundredths of a degree. It checks 12,075 fields in seven tables. These are overlapping verification checks on the same results, not extra measurements.

### Sensitivity to the minimum PEM command

`pem_floor.py` keeps each original ALK command. Let y be the original capped PEM command. Retain y when y ≥ gb and set it to zero otherwise, curtailing any rejected power without reallocating it. The assumed fractions g = 0, 0.05 and 0.10 are stress tests. They do not represent measured limits. The first case recovers the reference comparison. The two positive floors are 1.54227 W and 3.08454 W. No start-up delay, standby demand or minimum on-time is imposed.

`results/pem_floor.csv` reports each city and fraction separately. The suffix pp denotes percentage points. Extra curtailment is measured against the same rule with g = 0. Median PEM starts under B minus A are 180, 89 and 39 for the three fractions. C minus A spans 0, −6 to +5 and −3 to +13, respectively. At the 10% floor, C has fewer starts than A in two cities, the same count in five and more starts in eight. PV utilization under C exceeds that under B by 0.152 to 1.139 percentage points in this case. The positive floors change both switching and energy use.

## Additional analytical examples

In Section 4.3, two identical loads of 0.4 and 0.1 kW over successive intervals face capacities of 1.0 and 0.5 kW. The peak ratio is max(0.8/1.0, 0.2/0.5) = 0.8. Reversing one load gives max(0.5/1.0, 0.5/0.5) = 1.0.

For the first-order illustration in Section 8, the steady sinusoidal amplitude of x is |K|A divided by √(1 + (2πτ/T)²). The mean absolute value of a unit sine over one cycle is 2/π. Multiplying gives the stated cycle mean. The illustrative time constant is independent of the definition of a recovery test.
