# Retrospective search audit

## Initial local checks on 18 December 2026

### Three different populations

* The submitted protocol reports 226 records after deduplication and thematic merging. There is no surviving item list for that stage. No calculation here reconstructs its database yields or subsequent attrition.
* The submitted bibliography contains 117 distinct DOIs. Across the local library, 122 records corresponded to these identifiers. For a repeated DOI we chose the earliest entry by date added. Of the 117 selected items, 115 had abstracts. Nine first entries postdate 12 May 2026 using UTC+08:00. Import dates do not establish discovery dates.
* The review collection and its subcollections contained 175 distinct bibliographic items, counted once per local item even when filed in several folders. They comprised 173 distinct nonempty DOIs and two items without a DOI. The collection contained 107 of the original 117 DOIs. The other ten were located in the wider library. The 175 records are a convenience sample for a targeted comparison, not the earlier pool of 226.

### What the two tables show

`Role_sensitivity.csv` reaggregates `Evidence_117.csv`. It holds the cited records fixed and varies only how many groups must match. S denotes system, O operation and B boundary. Each group requires at least one listed term or contiguous phrase in either the title or the available abstract. No phrase spans fields. We applied Unicode NFKC normalization and case folding, split on punctuation and matched whole words without stemming. The same rules apply to both tables.

Pairwise columns include records matching all three groups. The “At least two” column counts each qualifying record once. Across the 99 non-background reports, 13 matched all three groups and 56 matched at least two. The latter rule was tested after selection and was not used to add papers. These figures show the sensitivity of literal matching on known items. They cannot estimate database recall, precision or the number of eligible studies missed. In particular the check omits indexed keywords, citation links and platform-specific term expansion.

The first five rows of the role table are disjoint. The last two rows are subtotals. Roles follow the original grouping and need not describe every later citation. The design columns classify the report. The locator columns classify the material used for appraisal. A citation to one or more article PDF pages does not prove full-text screening. The other category covers abstracts and excerpts, including the manuscript or preprint extracts for [65,73] and the meeting abstract [112]. Of 99 reports with a technical role, 81 have article PDF locators and 18 have abstract or excerpt locators. Different research designs and source availability limit the comparisons. Neither attribute constitutes a quality score.

`Collection_175.csv` records the local collection check. The row number is a new index unrelated to library IDs or dates. “Original ref” links a matching DOI to the reference number in `Evidence_117.csv`. “Update row” is the one-based data row in `Update_6.csv`, excluding the header. Empty links mean no connection to the corresponding table. A flag of 1 indicates presence or a match. A flag of 0 indicates absence or no literal match in the available fields. The table excludes unpublished personal notes, source texts, library identifiers and uncited titles.

Of 175 records, 155 did not meet the three-group rule. Of 20 matches, 14 were already cited. The remaining six were assessed for comparisons of hybrid ALK–PEM sizing, control or converter testing. Two preprints matched the titles and first authors of published reports [100,101] and were set aside to avoid double counting. One provided no direct ALK–PEM comparison in its abstract. The other three became [118–120]. These are decisions for the targeted update alone. The 155 nonmatches cannot be interpreted as exclusions on scientific grounds.

### Offline checks

From the supplementary data root, run with Python 3.10 or later.

    python Search_audit/verify_search.py

This checks the two tables against the flags and decisions in the two registers. It also compares the text of the four unexecuted query reconstructions with the three term groups in `known_items.py`. Each of the two split files covers the 36 combinations of four system blocks, three operation blocks and three boundary blocks. This check tests the query text only. Platform syntax, indexing and results remain unverified.

If the original collection metadata are available locally, a UTF-8 CSV with one row per bibliographic item and columns Title, DOI and Abstract Note can be supplied. Exclude attachments and notes. A blank DOI or abstract should be an empty field. The order of the rows does not matter.

    python Search_audit/verify_search.py --collection collection.csv

The optional check recalculates collection flags from the supplied metadata and compares their distribution and table links with the recorded rows. It does not identify uncited nonmatches individually. For the separate test on all 117 cited DOIs, use `known_items.py` with a wider library export as described in the main README. Changed metadata can change the results. Private exports are not distributed. Without them the scripts check the recorded results but cannot independently recreate the underlying metadata, import dates or historical searches.

## Wider library check on 20 December 2026

This check looks for quantitative comparisons of design or operation in plants that combine ALK and PEM electrolyzers. The coverage depends on what the authors had already collected. The local library includes records unrelated to this review.

### Population, fields and identifiers

We read active bibliographic entries from the personal library in Zotero and omitted deleted items, attachments, notes and annotations. Each local item occurs once irrespective of folder membership. We extracted the first standalone four-digit year beginning with 17, 18, 19 or 20 from the date field. Of 533 records, 18 predated 2000 and 15 had no usable year. `Library_500.csv` covers the remaining 500 items dated 2000–2026. The 175-item collection is a subset. The row indices in these two tables are independent.

The table includes 386 items with abstracts and 480 with a DOI. The 420 different populated DOIs reflect repeated entries. For the library we trimmed surrounding spaces and folded case in the DOI field. We did not merge items without identifiers. Earlier references [1–120] account for 125 items, including duplicates. We evaluated the other 375 for possible additions. Counts of items must be distinguished from counts of distinct reports.

### Literal matching and broader selection

For each item we repeated the title and abstract check above. The exact term lists and the normalization function are in `../known_items.py`. Matching is case insensitive, with no stemming. A phrase must occur in a single field. The three groups may occur in different fields. Of the 500 items, 171 matched S, 84 matched O and 122 matched B. Exactly 23 matched all three, 94 matched two, 120 matched one and 263 matched none. Of the 23 three-group matches, 20 were in the earlier collection and 17 belonged to [1–120].

The `Batches` column groups consecutive terms in each list in sets of up to three. The ten S terms give four blocks and the eight terms each in O and B give three blocks apiece. A code such as 1-2-3 indicates that the first S block, second O block and third B block matched. The 36 possible combinations produced 48 item–combination pairs on 23 items, including 25 repeat occurrences. These are local calculations. They give no platform hit counts.

A separate check sought at least one term from each of these two lists in the title or available abstract.

* ALK terms were `alkaline`, `alk`, `ael`, `aels`, `awe`, `awes`, `awel`, `awels` and `awec`.
* PEM terms were any token starting with `pem`, the phrase `proton exchange membrane` or the phrase `polymer electrolyte membrane`.

This deliberately broad test also admits irrelevant co-occurrences, such as an alkaline electrolyzer and a PEM fuel cell. The two-technology flag is a reason to inspect a record. It does not establish eligibility.

### Candidate decisions

Of the 375 items outside [1–120], six matched all three groups, 43 matched exactly two and 16 more met the separate two-technology rule. All 65 had abstracts. These candidates comprised 64 distinct populated DOIs and one conference report identified by title. A blank `Screen` cell means that the item either linked to [1–120] or did not meet this candidate rule. The other 310 uncited items underwent no further screening under this rule.

`Screen_65.csv` provides the matched terms, the basis for each decision and its rationale. A candidate needed to report a quantitative comparison involving both technologies in the same design or operational study. The updated review did not require a single common outcome across studies. It retained the denominators and the conditions of each comparison.

* Three decisions carried over from `Update_6.csv`. Two preprints correspond to [100,101] and one report lacked a direct hybrid comparison.
* We set aside 54 on the available title and abstract evidence. These decisions do not establish what an unexamined full text might contain.
* We checked the primary table or figure for each of the eight additions [122–129]. Four matched two groups and four matched one. None contained a literal B term in the available fields. `../Additional_9.csv` gives each result, source location and limits on transfer. The ninth report in that file, [121], came from a separate attachment check.

A different library, export date, synonym list or review question can change these results. The broader rule was developed retrospectively. It illustrates sensitivity to the terms and does not estimate population recall or justify a formal systematic-review flow.

### Planning documents and PDF identity

`Planning_117.csv` compares the submitted DOIs with two working lists and the 175-item collection. For the lists we took text before any less-than sign, removed whitespace and DOI URL prefixes, and folded case. We used only identifiers beginning with 10. The March worksheet has 224 rows but only 52 different usable DOI values, of which 16 match the bibliography. It includes [44], one of nine first local imports after the reported cutoff. The May plan has 179 rows and 178 different usable DOI values. Of the 107 matching references, 26 were then designated for reserve or omission. The collection also contains 107, but only 98 are common to both and the bibliography. Planning records do not show screening decisions, search dates or historical eligibility.

`Identity_120.csv` checks PDFs associated with the previous 120 references in the library and project files. We compared the DOI and the first 47 characters of the normalized title (letters a–z and digits) with the first page and PDF title and subject metadata. Where multiple copies were available we prioritized the DOI and then the title. We found both markers for 101 records and a title match alone for ten. Eight had no accessible copy in the checked locations and one file matched neither marker. These checks concern document identity. They do not replace an appraisal or imply that all 120 reports underwent full-text review.

* The copy attached to [63] duplicates [62]. We retain [63] on its archived conference abstract. Reference [81], bibliography item 16, also cites that title. It supplies no substitute for the study itself.
* The title, authors and pages of [88] match. The first page shows `10.1016/j.gloei.2023.12.005`. The submitted reference, its library record and the bibliography of [106] (local PDF, p. 20) give `10.1016/j.gloei.2023.11.005`. On 20 December 2026 the [Crossref record](https://api.crossref.org/works/10.1016/j.gloei.2023.11.005) matched the title, authors, pages and article identifier S2096511723000968. The DOI resolver returned the same identifier for the submitted DOI and a 404 response for the printed alternative. We therefore use the registered DOI ending in 11.005. The study appraisal still relies on the archived publisher abstract.
* The local copy for [65] is a preprint. The [Crossref record](https://api.crossref.org/works/10.1109/TIA.2026.3676485) now lists volume 62, issue 6, pages 9396–9410. Updating the citation does not change the appraisal source.
* The file attached to the meeting abstract [112] is a separate journal publication [121]. We use its reported cycle data and count the two as related evidence. We have not inferred independent replication.

### Repeating the local checks

From the supplementary data root, run

    python Search_audit/verify_local.py

This checks the archived tables, their links and the reported counts. The optional command below also recalculates the title and abstract matches from a private export and compares the distribution of flags, batch combinations and candidate terms.

    python Search_audit/verify_local.py --library library.csv

Use a UTF-8 CSV with the 533 bibliographic items and columns Title, DOI, Abstract Note, and Publication Year or Date. Preserve blank fields. The script prefers Publication Year where supplied. Matching the original publication dates, abstracts and identifiers is necessary to reproduce this snapshot. The source spreadsheets, private metadata and article files are outside this package. The public tables do not permit independent re-reading of the private sources, recovery of missing records or automatic reproduction of judgments.

## Bibliographic metadata verification

On 20 December 2026 (UTC+08:00), we looked up each of the 129 cited DOIs individually in the public Crossref registry. This check used identifiers already selected in the review. It did not search for additional studies, change inclusion decisions or recover historical database counts. The date field in the CSV uses UTC.

Bibliography_129.csv records the identifier check and the match between the registered title and the citation after case folding, markup removal, punctuation removal and normalization of diacritics. All 129 identifiers returned title matches. We compared authors and available volume, year and page or article fields. The notes describe decisions involving early pagination, name order, document identity or date discrepancies. A metadata match does not verify the experimental result, resolve publication rights or establish that a work is free of subsequent corrections.

The first 117 report identifiers retain their original numbers. The evidence register gives the updated citation for [65] and [89]. Citation details use final volume and page metadata where available. Source locators identify the copy actually used for the appraisal. For [50], the [author's ORCID record](https://orcid.org/0009-0004-1422-1450) identifies the family name as Le. For [94], the issue header on the paper gives January 2025. We retain the journal issue year.
