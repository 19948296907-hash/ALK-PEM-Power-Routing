# Power allocation between alkaline and PEM electrolyzers

**Supplementary data and code · V08**

[Original ZIP](archive/ALK-PEM-V08-06.zip) · [Browse the package](package/) · [Data guide](docs/data-guide.md) · [Reproduction steps](docs/reproduce.md) · [File manifest](package/MANIFEST.csv)

This repository accompanies *Synergistic power routing for heterogeneous ALK–PEM electrolysis under renewable variability: four dimensionless criteria*. It compares three ways to distribute variable photovoltaic (PV) power between alkaline (ALK) and proton-exchange-membrane (PEM) electrolyzers.

The hourly study asks how enforcing a minimum ALK load changes the frequency of PEM start commands. The package also contains the analytical examples, laboratory summaries and evidence tables used in the review.

## Check a result in one city

From the repository root, use Python 3.10 or later. This check runs offline with the standard library.

```console
python -B tools/check.py --example
```

The command checks the original ZIP, all 88 extracted files and the 87 entries in the manifest. It then uses the supplied dispatch code to calculate one typical year for Guangzhou. It compares the integer counts with [Table S2](package/Numerics/results/Table_S2.csv) and the [paired results](package/Numerics/results/paired.csv).

| Guangzhou · 8,760 hourly intervals | PEM start commands |
| --- | ---: |
| A · Proportional allocation | 364 |
| B · Six-hour trailing mean with hysteresis | 544 |
| **Difference, B minus A** | **+180** |

The reference ratings are 6.6384 W for ALK and 30.8454 W for PEM. Rule B enforces a 40% ALK power floor. The example assumes no PEM floor or start delay. A start counts an entry into positive commanded power. The simulation cannot establish how often a physical stack started or how quickly it degraded.

## Trace the evidence

| Research question | Start here |
| --- | --- |
| How do the four criteria enter the worked examples? | [Analytical code](package/Numerics/criteria.py) and [joint example](package/Numerics/results/joint_example.csv) |
| Which measurements set the reference powers? | [Electrical summaries](package/Numerics/inputs/) and [reference powers](package/Numerics/results/anchors.csv) |
| What changes when the total rating stays fixed? | [Within-city contrasts](package/Numerics/results/paired.csv) and [capacity summaries](package/Numerics/results/capacity_contrasts.csv) |
| How do the minimum-load rule and the lower bound on starts differ? | [Allocation rules](package/Numerics/dispatch.py) and [minimum combined starts](package/Numerics/minimum_starts.py) |
| Where do the references and figures come from? | [129-report ledger](package/Search_audit/Bibliography_129.csv), [audit notes](package/Search_audit/README.md) and [27 figure sources](package/Figure_sources.csv) |

The 15 city series each cover one typical meteorological year. The [reconstructed database queries](package/Queries/README.txt) have not been run. The local evidence checks cannot recover the original database search histories.

## Version and access

The [original archive](archive/ALK-PEM-V08-06.zip) retains the V08 file bytes under a shorter filename. Its SHA-256 is recorded in [SHA256SUMS](SHA256SUMS). The [package directory](package/README.md) is a byte-for-byte extraction. The repository guides and check script sit outside that snapshot.

The data and code are available without signing in. The [v08 tag](https://github.com/19948296907-hash/ALK-PEM-Power-Routing/tree/v08/package) identifies the files used in the review. No general redistribution licence is granted. The [package notes](package/README.md#reuse-boundaries) describe the scope of the data, third-party materials and software assistance. The Git history records repository changes and does not assign research authorship.
