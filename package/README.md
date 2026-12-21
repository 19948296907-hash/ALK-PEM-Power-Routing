# Supplementary data for the ALK–PEM power routing review

Companion data and code for *Synergistic power routing for heterogeneous ALK–PEM electrolysis under renewable variability: four dimensionless criteria*. This release records the checks performed up to 20 December 2026. It is a research data and code package. Local literature metadata checks, illustrative calculations, laboratory summaries and simulated command histories have different evidential roles.

## File integrity

Extract the archive before running the scripts. With Python 3.10 or later, open a terminal in the directory containing this README and run

    python verify_files.py

MANIFEST.csv lists the relative path, byte count, SHA-256 digest, file group and data row count of each distributed file except the manifest. CSV text uses UTF-8. Row counts exclude the header. Blank row counts indicate non-CSV files. All time series, sensitivity settings and results use the units in their headers and the numerical README. City and ratio are text keys. Keep the folder structure when running the code.

## Contents

The 129 references in this critical review represent reports. Some share an apparatus or a research group. Counting them cannot establish the number of independent tests.

| Reports | Register and provenance |
| --- | --- |
| [1–117] | `Evidence_117.csv` describes the submitted bibliography. Figure 2 and Table S5 refer to these reports. |
| [118–120] | `Update_6.csv` gives all six decisions from the 175-item review collection. Three rows are marked Added. |
| [121] | `Additional_9.csv` identifies a journal experiment linked to the meeting abstract [112]. We treat the reports as related evidence. |
| [122–129] | `Additional_9.csv` gives eight quantitative comparisons identified in the broader local review. `Search_audit/Screen_65.csv` documents the candidate decisions, including those carried over. |

* `Queries/` contains database-specific reconstructions for a future search and instructions for retaining search records. These queries have not been run. The original database histories and stage counts are unavailable.
* `Search_audit/` documents the 117-report crosswalk, the check of 175 local items and a broader check of 500 dated items. The larger set includes the 175. The bibliography ledger separately records public DOI metadata checks on all 129 cited reports. The [audit notes](Search_audit/README.md) explain the scope of the tables and how to verify the recorded flags.
* `known_items.py` checks terms in a separate reference export. Its scope is the original 117 DOIs.
* `Numerics/` contains the numerical inputs, analysis code and reference results for Sections 3.5 and 7.1–7.3, including the minimum-start proof, two schedules using current power, a separate schedule using future information, and the PEM floor and weighting checks. Its [README](Numerics/README.md) describes equations, source checks and limits.
* `Figure_sources.csv` links each figure to its inputs, source locations, interpretation and plotting script. The licence column records open licences identified for particular reports. A blank cell makes no statement about permission. The scripts draw new illustrations without embedding published artwork.
* `Figures/` contains the scripts for Figures 1–27 and additional numerical inputs. The manuscript contains the rendered figures.

## Verify the search audit

Run the following from the root of the extracted package.

    python Search_audit/verify_search.py
    python Search_audit/verify_local.py

This checks the recorded counts, links and term groups. It tests the text of the four reconstructed searches without querying a database. It cannot recover the historical screening or repeat the original metadata search without an external export.

## Recalculate the numerical results

Run the following from the directory containing this README. Python 3.10 or later is required. The calculations use the standard library.

    python Numerics/run.py

The program uses the derived hourly PV series, station metadata, 52 ALK setting summaries and their measurement windows, and five PEM segment summaries with endpoint means. It writes `Numerics/rerun/` and compares the results with the 30 supplied CSVs in `Numerics/results/`. Original weather files, instrument logs and third-party article PDFs are outside this distribution. If you have the original EnergyPlus ZIPs, the optional weather mode described in the numerical README verifies them and reconstructs PV power.

The comparison in Table S10 fixes hourly plant demand at the smaller of PV power and the sum of ratings. Both minimum-start schedules use only current PV power and the previous ALK state. They have identical switching times but different ALK power margins. The separate full-block construction uses future information. All three benchmarks assume zero PEM minimum, an ALK floor and no start delay. The stress test on rules A, B and C imposes a PEM floor of 5% or 10% and curtails rejected power.

Two additional commands check the calculations. The first uses only the standard library. The second requires NumPy and uses separate code to check the dispatch decisions in seven files.

    python Numerics/check_small.py
    python Numerics/independent_check.py --results Numerics/rerun

## Regenerate the figures

Install ReportLab, pypdfium2 and Pillow in the Python environment used to draw the figures. Use Arial for the original typography. The scripts can also use Liberation Sans. Place the regular, bold and italic TrueType files in `Figures/fonts/` if they are outside the standard font directories, or set the environment variable `FIGURE_FONTS` to their directory.

    python -m pip install reportlab pypdfium2 Pillow
    python render.py

This writes 27 PNGs under `Figures/rendered/`. Set `FIGURE_OUTPUT` to choose a different destination. By default, plotting reads the supplied numerical results. To use the newly calculated results, set `NUMERIC_RESULTS` to `Numerics/rerun` before running the rendering command. Scripts in `Figures/` are named by figure number. The shared module `plot_support.py` locates inputs and fonts.

| Figures | Inputs and scope |
| --- | --- |
| 1, 8, 18, 20 | Original explanatory diagrams and a proposed testing protocol. The controller schematic reports no measured MPC performance. |
| 2 | Historical counts and the retrospective check of the original 117 references. Values are listed in `fig2_data.csv`. This figure is restricted to the original set. |
| 3, 5, 19, 24 | Reported study values appear beside the drawing instructions in the corresponding script. The manuscript captions give the primary references. |
| 4, 9, 11–15, 22 | Constructed examples with assumptions and numerical values in the drawing scripts. |
| 6, 7 | Analytical curves from the equations in Section 3.5. The numerical package also supplies sampled values. |
| 10, 16, 17, 21, 27 | Hourly allocation examples, sensitivity and within-city contrasts from `Numerics/results/`. |
| 23, 25 | Reported values from [114] and [115] in `fig23_data.csv` and `fig25_data.csv`. Figures 24 and 25 use Table 2 of [115]. The sensitivity table in that study lists different values for a column also labeled baseline. |
| 26 | The plotting script reads the two laboratory summary files in `Numerics/inputs/`. |

## Interpreting the evidence tables

`Evidence_117.csv` assigns each report one primary role in the original review. References [1–18] supply context, [19–54] cover dynamic limits, [55–75] cover architecture, [76–100] concern control and [101–117] concern reliability and economics. These roles remain fixed when a revision moves the first mention of a reference.

The design field describes how the evidence was generated. Separate columns identify the finding used, the support or limitation of the method, and the conditions for industrial transfer. The appraisal is retrospective. It provides no formal risk-of-bias score or duplicate independent review. The locator identifies the consulted source. A PDF page refers to its position in that document. Evidence available only from abstracts or excerpts limits the assessment.

Two distinctions affect comparisons. The 40% limit in [28] is a current fraction at 1.6 MPa. The numerical study assumes a 40% power floor and tests alternatives. For [85], the table uses the raw output and switching counts in Table 3 because the relative gain reported in the abstract differs. That study counted both on and off changes. The city comparison counts entries only.

### Local checks on 18 December 2026

The last six columns of `Evidence_117.csv` record abstract availability, term matches, the intersection of the three groups and whether the first local entry followed 12 May 2026. A flag of 1 means yes. Empty term cells indicate no matching term in the available fields. A vertical bar separates multiple matched terms. The import date cannot establish a search date.

To repeat the term check on your own metadata, export a UTF-8 Zotero CSV with Title, DOI, Abstract Note and Date Added. Use a writable directory that does not already contain `local_check.csv` and run

    python known_items.py Zotero.csv

The script selects the first entry by date for a repeated DOI, breaking ties by abstract length. It normalizes the title and abstract separately, folds case and looks for whole terms. Results depend on the supplied metadata. The package includes the original term flags and excludes the private reference library.

In the separate targeted update, 20 of 175 records in the review collection and its subcollections matched all three term groups. Fourteen were already in the original set. `Update_6.csv` gives the decisions for the other six. The three additions cover hybrid sizing [118], frequency splitting [119] and converter tests [120]. Two preprints match [100] and [101] by title and first author. They were set aside as likely earlier versions. The remaining report lacked a direct ALK–PEM comparison. Neither local check recovers the historical database search flow.

### Local checks on 20 December 2026

The full local library contained 533 active bibliographic items. The publication year fell within 2000–2026 for 500 of them. A broader review of 65 candidates identified eight additional comparisons. All eight lacked a literal boundary term. This illustrates a limitation of the local term test. The original platform settings, dates of discovery for individual studies and reasons for the gap of 109 remain unavailable. The [audit notes](Search_audit/README.md) give the selection logic, evidence limits, file checks and optional verification commands.

## Reuse boundaries

The archive contains derived PV inputs and references to the source station files. It contains summarized electrical measurements, not complete time series from the instruments. Individual article files, published artwork, private bibliographic exports, personal notes and the historical planning documents are not included. The reported bibliographic facts and numerical comparisons retain their source identifiers. No permission to redistribute third-party originals is implied.

## Software and editorial assistance

OpenAI Codex (desktop versions 26.1212.5555.0 and 26.1215.5372.0) assisted with the Python code, numerical checks, figure layout and editorial review. The earlier version assisted with the figure scripts. The later version assisted with the extended evidence check, dispatch comparisons and additional verification code. The supplied code uses explicit data, equations and drawing instructions. The calculations run locally without a language model. The numerical checks used Python 3.13.4. The optional integer-threshold check used NumPy 2.2.6. Figure checks used ReportLab 4.4.4, pypdfium2 5.6.0, Pillow 11.3.0 and Arial. Different fonts or software versions can change the appearance of the plots.

The editorial checks used [K-Dense Scientific Agent Skills](https://github.com/K-Dense-AI/scientific-agent-skills/tree/157fc7be3a4b6784821be0b58fa19d69b26990e0), commit `157fc7be3a4b6784821be0b58fa19d69b26990e0`. See [Kassis et al. (2026)](https://doi.org/10.48550/arXiv.2609.00065). These checks concern presentation, interpretation and the relationship between claims and evidence. They do not supply scientific observations or independent peer review.
