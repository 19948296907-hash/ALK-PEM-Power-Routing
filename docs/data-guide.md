# Data guide

[Overview](../README.md) · [Reproduction steps](reproduce.md) · [Original methods](../package/Numerics/README.md) · [Machine-readable inventory](../package/MANIFEST.csv)

Use this guide to connect a manuscript result to a file. Paths in the original package notes start in [`package/`](../package/). The original CSVs use UTF-8. Retain `ratio`, station identifiers and DOIs as text when importing tables.

## Six input tables

| File | Unit of observation | How to read it |
| --- | --- | --- |
| [stations.csv](../package/Numerics/inputs/stations.csv) | 15 stations | `city` joins to the hourly column name. `epw_sha256` refers to the decompressed weather file. Annual irradiation is in kWh/m², PV electricity in Wh and capacity factor as a fraction. |
| [pv_hourly_W.csv](../package/Numerics/inputs/pv_hourly_W.csv) | 8,760 hours × 15 cities | Each column after `hour_1based` contains modeled PV power in W. Hour 1 ends at 01:00 local standard time on 1 January. Treat each station as a separate typical year. |
| [alk_scans.csv](../package/Numerics/inputs/alk_scans.csv) | 52 scan settings | Two scans at 26 matched voltage settings. Pair on `point` across scans. Voltage is in V, current in A and current density in mA/cm². |
| [alk_windows.csv](../package/Numerics/inputs/alk_windows.csv) | 52 retained windows | Join on `scan` and `point`. Each row reports the count after the initial cut, current range and voltage and current means. |
| [pem_segments.csv](../package/Numerics/inputs/pem_segments.csv) | 5 segments | The reference PEM power gives each segment equal weight. Record counts support the alternative weighting. |
| [pem_endpoints.csv](../package/Numerics/inputs/pem_endpoints.csv) | 15 endpoint comparisons | Use `segment` and `n_each_end`. Each comparison takes 3, 5 or 10 readings at each end. The three windows reuse readings. |

The reference powers come from different devices. They define a calculation scenario. The laboratory summaries do not describe a coupled plant test. The weather series derive from Chinese Standard Weather Data in EnergyPlus format. The [numerical notes](../package/Numerics/README.md) give the PV conversion and the optional weather-file checks.

## Reading a within-city contrast

The three rules share an hourly PV trace. A allocates power in proportion to rated capacity. B uses a trailing mean with different ALK start and retention thresholds. C retains the proportional ALK command only when that command reaches the ALK floor. Under B and C, PEM can receive the balance up to its rating.

1. Choose `city`, `basis` and `ratio` in [paired.csv](../package/Numerics/results/paired.csv). The label `1:4.65` denotes the rounded ALK-to-PEM reference split.
2. Match the same keys in [capacity.csv](../package/Numerics/results/capacity.csv) and select the two `rule` rows. In the reference Guangzhou case, subtract 364 PEM entries under A from 544 under B.
3. Read `BA_pem_starts` as B minus A for that city. Aggregate paired differences only after subtraction. The two sweeps share the reference split, so pooling their rows would count the reference twice.

| What stays fixed? | Rating ratios, ALK to PEM | Median annual change in PEM start commands, B minus A |
| --- | --- | ---: |
| ALK power at 6.6384 W | 1:2 / 1:4.65 / 1:8 | +180 / +180 / +180 |
| Total power at 37.4838 W | 1:2 / 1:4.65 / 1:8 | +292 / +180 / +97 |

The supplied [capacity contrasts](../package/Numerics/results/capacity_contrasts.csv) cover 15 paired cities per setting with no PEM minimum. Holding ALK fixed also changes the total rating. Only the second row isolates a change of split at constant total rating.

### Field conventions

- `_W` and `_kWh` distinguish power from energy. `_h` denotes hours, `_pct` percent and `_pp` percentage points. In `controls.csv`, `floor`, `start` and `retain` are fractions of the ALK rating.
- `alk_low_h` counts positive ALK commands strictly below the floor. `alk_floor_h` counts equality. `alk_upper_pct` divides rated hours by positive ALK hours.
- `runs_neg`, `runs_zero` and `runs_pos` classify contiguous positive ALK runs by their minimum signed clearance. Each run contributes once.
- `pv_use_pct` measures the share of available PV energy assigned to the two stacks. It does not measure conversion efficiency.
- `dp_minimum` counts the minimum combined number of ALK and PEM entries under the stated target and constraints. A simultaneous start counts twice.

## Where to find the 30 reference tables

| Topic | Files and interpretation |
| --- | --- |
| Section 3.5 | [Fig. 6a](../package/Numerics/results/Fig6a_data.csv), [6b](../package/Numerics/results/Fig6b_data.csv), [7a](../package/Numerics/results/Fig7a_data.csv), [7b](../package/Numerics/results/Fig7b_data.csv) and the [joint example](../package/Numerics/results/joint_example.csv) contain analytical illustrations. The hourly traces cannot establish a complete joint test. |
| Section 7.1 and Table S9 | [Anchors](../package/Numerics/results/anchors.csv), [Fig. 26a](../package/Numerics/results/Fig26a_data.csv), [26b](../package/Numerics/results/Fig26b_data.csv), [endpoint changes](../package/Numerics/results/pem_end_changes.csv) and [alternative weights](../package/Numerics/results/weighting.csv) trace the reference powers and sensitivity to processing. |
| Sections 7.2–7.3 | [Capacity](../package/Numerics/results/capacity.csv), [paired differences](../package/Numerics/results/paired.csv) and [summaries](../package/Numerics/results/capacity_contrasts.csv) underpin [Table 4](../package/Numerics/results/Table_4.csv), [Table 5](../package/Numerics/results/Table_5.csv), [S2](../package/Numerics/results/Table_S2.csv) and [S3](../package/Numerics/results/Table_S3.csv). |
| Control assumptions | [Controls](../package/Numerics/results/controls.csv), [Table S4](../package/Numerics/results/Table_S4.csv), [ALK clearance](../package/Numerics/results/clearance.csv) and [PEM floor](../package/Numerics/results/pem_floor.csv) separate switching assumptions from capacity choice. |
| Plot inputs | [Fig. 10](../package/Numerics/results/Fig10_data.csv) shows selected hours. [Fig. 16](../package/Numerics/results/Fig16_data.csv), [17](../package/Numerics/results/Fig17_data.csv) and [27](../package/Numerics/results/Fig27_data.csv) show annual or across-city contrasts. |
| Table S10 | [Current-information schedules](../package/Numerics/results/causal_starts.csv), [full-trace benchmark](../package/Numerics/results/offline_starts.csv) and [300-case grid](../package/Numerics/results/minimum_grid.csv) address the fixed power target. Only the full-trace construction uses future information to choose the schedule. |
| Conditional examples | [Fig. 21](../package/Numerics/results/Fig21_data.csv) compares assumed damage per hour with damage per start. A blank threshold means no positive crossover in that example. [Conditional yields](../package/Numerics/results/conditional_yields.csv) apply assumed yield differences to electricity shifts. Neither table reports measured plant outcomes. |

## Evidence and figures

The [original 117 reports](../package/Evidence_117.csv), three additions from [six decisions](../package/Update_6.csv) and [nine additional reports](../package/Additional_9.csv) lead to the [129-reference ledger](../package/Search_audit/Bibliography_129.csv). Reports can share apparatus or authors. The [audit notes](../package/Search_audit/README.md) describe the nested local collections, evidence limits and unavailable historical records.

Use [Figure_sources.csv](../package/Figure_sources.csv) to find the script and evidence for each figure. Some plots use values embedded in a script or separate inputs under [Figures](../package/Figures/). A blank licence field conveys no grant of permission. Raw weather files, individual instrument logs, private library exports and third-party articles are outside this distribution.
