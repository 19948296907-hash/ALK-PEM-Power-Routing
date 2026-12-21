Reconstructed searches for a proposed rerun
===========================================

These queries have not been executed. They preserve the reported three term
groups. The field choices and batches are reconstructions. The original
platform histories, individual hit counts and duplicate decisions are
unavailable. A rerun can retrieve works indexed or published after the
reported update of 12 May 2026. Keep its counts separate from the review.

How to run the four files
-------------------------

Copy one complete line per search. Use the line number as the batch ID.
For every search, set publication years 2000 through 2026 inclusive in
the interface. Clear other filters. Save the displayed query and filters.

01  Web of Science Core Collection, Advanced Search, one line. The
    [Topic field](https://webofscience.zendesk.com/hc/en-us/articles/26916347018257-Web-of-Science-Core-Collection-Advanced-Search-Field-Tags)
    includes title, abstract, author keywords and Keywords Plus.

02  Scopus, Advanced document search, one line. Use the supplied
    [TITLE-ABS-KEY clauses](https://service.elsevier.com/app/answers/detail/a_id/11365/supporthub/scopus/~/how-can-i-best-use-the-advanced-search%3F/).

03  ScienceDirect, Advanced Search, 36 lines. Use only the field for title,
    abstract or author-specified keywords. Each line respects the
    [eight-operator limit](https://researcheracademy.elsevier.com/system/files/workshop/2026-05/Scopus_SD_searching.pdf#page=15).

04  IEEE Xplore, [Command Search](https://library-guides.ucl.ac.uk/IEEE-Xplore/command-search),
    36 lines. Each term uses All Metadata. Keep the field tags and quotes.

Files 03 and 04 split each group into consecutive sets of up to three terms.
Run all 4 x 3 x 3 combinations on each platform. Take the union of the
results within each platform. Records can recur across batches, so summing
hit counts would overcount. Coverage, indexed fields, phrase matching and
hyphen handling can differ across platforms.

What to retain
--------------

* Log the operator, date and time zone, database and indexes, file and
  line, filters, hit count, exported count, raw file and any errors or
  changes. Preserve every original export, including identifiers.
* For each seed, inspect its references and use Google Scholar's Cited by
  for forward links. Log seed DOI or title, direction, date, year limits,
  results checked, stopping rule, candidate IDs and screening decisions.
* Match DOIs after removing resolver prefixes and spaces at the ends and
  converting to lowercase. Manually check missing or conflicting IDs against
  title, authors, year and venue. Keep distinct reports of one study linked.
  Retain source IDs and merge reasons, then report unique totals within and
  across sources, additions from citation chasing and reasons for exclusion.
