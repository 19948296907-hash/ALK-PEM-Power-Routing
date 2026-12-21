# Reproduce the V08 checks

[Overview](../README.md) · [Data guide](data-guide.md) · [Original package notes](../package/README.md)

Use the **repository root** for all commands below. If you have only the [original ZIP](../archive/ALK-PEM-V08-06.zip), extract it to an empty directory and follow the README inside it. The standalone ZIP does not include the repository wrapper.

## 1. Verify the files

Python 3.10 or later suffices for the integrity check, the evidence audits and the primary calculations. The check reads local files and needs no credentials.

```console
python -B tools/check.py
```

Expected output

```text
PASS | ZIP SHA-256 | 88 matching files | 87 manifest entries | 50 CSV tables
```

The ZIP digest in [SHA256SUMS](../SHA256SUMS) identifies the original compressed bytes. [MANIFEST.csv](../package/MANIFEST.csv) covers every file inside the ZIP except itself. The checker compares those files and the manifest with their extracted copies. It checks each data CSV against the recorded row count and the width of its own header. Generated files outside the manifest do not enter the calculation.

For the native check alone, run `python -B package/verify_files.py`. If any digest differs, obtain a fresh copy of the tagged snapshot before interpreting results. Recompressing identical files can change the ZIP digest. Git must preserve the original line endings inside `package/`.

## 2. Reproduce one contrast

```console
python -B tools/check.py --example
```

This repeats the integrity check and then prints the following line on success.

```text
PASS | Guangzhou | hours=8760 | A=364 | B=544 | B-A=+180
```

The script selects the Guangzhou column in [the hourly CSV](../package/Numerics/inputs/pv_hourly_W.csv), checks the index and validates each power value. It calls [dispatch.commands](../package/Numerics/dispatch.py) for A and B. The code calculates the two counts before reading the comparison tables.

- Both units start off. The hourly mean for B includes the current hour and up to five preceding hours. At the start of the year it uses the available prefix.
- B requires current PV power of at least 40% of the ALK rating. Its mean thresholds are 55% after an off hour and 30% after an on hour.
- A positive first hour counts as one start. Later positive hours count only when the previous command was zero. Integer counts must match exactly.

This one-city check does not establish the distribution across 15 cities. For fixed-total and fixed-ALK comparisons, see the [data guide](data-guide.md).

## 3. Check the literature records offline

```console
python -B package/Search_audit/verify_search.py
python -B package/Search_audit/verify_local.py
```

These commands read the supplied flags, query text and screening decisions. They require no library export. The 175-item collection sits within the 500 dated items. Do not add those counts together. The [audit notes](../package/Search_audit/README.md) give the limits of the retrospective checks. The commands do not contact a bibliographic database.

## 4. Recalculate the full study when needed

Choose an empty output directory for each run. The following command processes 15 city series and compares 30 generated tables with the [reference results](../package/Numerics/results/).

```console
python -B package/Numerics/run.py --out build/rerun
```

The native comparison checks file names, table dimensions and text values. It compares numeric fields using a relative tolerance of `1e-10` or an absolute tolerance of `1e-9`. The supplied command reads the derived PV series. Source verification against original weather files is a separate procedure described in the [numerical notes](../package/Numerics/README.md).

For an additional check of the start-count argument on 10,000 four-step toy traces, run `python -B package/Numerics/check_small.py`. Its boundary example tests an exact tie at the ALK floor.

## 5. Optional independent check and figure rendering

The [optional versions](../requirements-optional.txt) match the original V08 environment with CPython 3.13.4. Install them in a separate virtual environment if you need these steps. Installation may need network access. NumPy supports the alternate arithmetic check. ReportLab, pypdfium2 and Pillow support the plots.

```console
python -m pip install -r requirements-optional.txt
python -B package/Numerics/independent_check.py --results build/rerun
python -B package/render.py
```

The alternate check uses the results from step 4. Omit `--results build/rerun` to inspect the supplied reference tables instead. It checks seven tables with separate arithmetic on the same inputs.

Rendering defaults to the supplied reference tables and writes 27 PNG files under `package/Figures/rendered/`. To render from step 4, set `NUMERIC_RESULTS` to `build/rerun` before calling the renderer. Set `FIGURE_OUTPUT` to choose another output folder. Use Arial or Liberation Sans in regular, bold and italic. The [font loader](../package/Figures/plot_support.py) also accepts a directory through `FIGURE_FONTS`. Typeface changes may alter line breaks. No font files are distributed.

## Record the version

For internal replication, record the Git commit, the SHA-256 in [SHA256SUMS](../SHA256SUMS), the Python version, optional package versions and the command used. Keep new outputs separate from the V08 reference files. A private Git URL or tag cannot provide access to a reader without permission.
