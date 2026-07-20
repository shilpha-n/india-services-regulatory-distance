# Cleaning log — STRI analysis
Last updated: 2026-07-07 (verification pass added)

## Independent verification pass (2026-07-07, second session)
- Raw-file integrity: SHA-256 recomputed for both raw CSVs; both match the hashes above exactly (files unchanged since original load).
- Full reproduction: Stage 1–3 logic re-executed independently from the raw CSVs (fresh DuckDB extracts, same filters as `stri_analysis.py`). Results: Stage 1 — all 8 sector×methodology rows match appendix S1 on every cell (values to 5 dp, ranks, n). Stage 2 — all 48 distance cells and n_meas match appendix S2. S2_vs_S1 — all 16 cells (published, own, diff_pp) reproduce; corr 0.940 and max divergence 5.5 pp confirmed. Stage 3 — regenerated differing-measures table identical to `stage3_differing_measures.csv` (268 rows) and to appendix S3 tab (268 data rows + 1 footnote row); policy-area counts match (38 cells).
- Ancillary counts: memo measures (J61 16, J62_63 10, K64 7, K65 8) and numeric measures (J61 7/110, J62_63 8/72, K64 8/100, K65 9/97) confirmed from raw data.
- Skeleton/charts: every figure in `blog_skeleton.md` re-checked against verified appendix values — all pass, including the five verbatim measure examples (answers confirmed against Stage 3 output) and all three sector-ordering claims (published ANS, published SCR, own matching). Chart 1 marker/tick positions and Chart 2 stack totals (19/18, 31/38, 35/39, 43/45) consistent with verified data.
- External facts previously flagged [UNVERIFIED]: web-checked 2026-07-07. AUS–IND ECTA in force 29 Dec 2022 (DFAT; PIB) — skeleton's "in force since 2022" correct. India–UK CETA: negotiations concluded 6 May 2025, signed 24 Jul 2025 (commerce.gov.in; PIB) — skeleton's "concluded 2025" correct. Note for the hook: CETA reported to enter into force 15 Jul 2026 (next week at time of writing) — consider updating Section 1.
- No errors found; no files modified other than this log entry.
- Insurance FDI check (user query, 2026-07-07): K65 measure 1_1_1 (max foreign equity %) for IND — raw-data time series 26 (2014) → 49 (2015–20) → 74 (2021–24) → 100 (2025). The 2025 vintage already reflects the 74%→100% liberalization; OECD's CMT field states coding is based on the amended Indian Insurance Companies (Foreign Investment) Rules, with the Insurance Act not yet amended as of 17 Sep 2025. External timeline (web, PIB/law-firm sources): amendment Act passed Parliament 16–17 Dec 2025, assent 20 Dec 2025, in force 5 Feb 2026. Implication for blog: do NOT claim the data predates the insurance FDI reform; K65 equity answers match all three countries in 2025. Banking (K64) cap remains 74 in data — unaffected by this reform.

## Files loaded
| # | File | Size | SHA-256 | Loaded |
|---|------|------|---------|--------|
| 1 | `OECD.TAD.TPD,DSD_STRI_POLICY@DF_STRI_POLICY_MAIN,+all.csv` (project folder) — "Services Trade Restrictiveness Index Regulatory Database", dataflow `OECD.TAD.TPD:DSD_STRI_POLICY@DF_STRI_POLICY_MAIN(1.0)` | 1,594,777,105 B | `3cc3a6bccaf77045bd54a180372e4bfeba601ed740af9fa6777d8edf36b4bacd` | 2026-07-07 |
| 2 | `OECD.TAD.TPD,DSD_STRI@DF_STRI_HETERO,+all.csv` (project folder) — "STRI Heterogeneity Indices", dataflow `OECD.TAD.TPD:DSD_STRI@DF_STRI_HETERO(1.0)` | 310 MB | `520f37cfad0f8012d68598f39a8fbc740e901c447c567abc4f7824b1bfe85b32` | 2026-07-07 |

## Transformations so far
1. Read CSV with DuckDB `read_csv_auto(all_varchar=true)` (no type coercion); converted 1:1 to `stri_policy.parquet` (scratch copy, 2,646,673 data rows — matches CSV line count minus header). No rows dropped, no columns renamed.
2. All Stage 0 queries run on the parquet copy; raw CSV untouched.

## Structure of file 1 (as found)
- One row per REF_AREA × MEASURE × ACTIVITY × STRI_REGULATORY_MEASURE × TIME_PERIOD.
- `MEASURE` types: `ANS` (answers, 1,025,510 rows), `SRC` (sources, 962,471), `CMT` (comments, 658,692). Analysis will use **ANS only** (SRC/CMT retained, unused).
- `STRI_TYPE`: only `MAIN_STRI`.
- Years: 2014–2025, plus 39,864 rows with NULL `TIME_PERIOD` — all are SRC/CMT metadata rows, not answers (verified). Will be excluded automatically by the ANS filter.
- Countries: 53 total; 51 with 2025 ANS data. HRV and HKG stop at 2023.
- IND, AUS, GBR all present with full 2025 coverage.
- 18 activities (ISIC-style codes). No duplicate ANS rows in 2025 for the four target sectors (verified).
- `OBS_VALUE` for ANS: mixed textual (`yes`/`no`) and numeric (thresholds, months, percentages). Zero NULL OBS_VALUE among ANS-2025 rows in the four target sectors, all countries.
- `OBS_STATUS` entirely NULL.

## Structure of file 2 (as found)
- 1,083,168 rows; one row per REF_AREA × COUNTERPART_AREA × ACTIVITY × METHODOLOGY × TIME_PERIOD.
- MEASURE: `STRI_H` only. STRI_TYPE: `MAIN_STRI` only. Years 2014–2025 (12), 90,264 rows per year.
- METHODOLOGY: two variants — `ANS` "Answer based" and `SCR` "Score based" (equal row counts). **Choice pending user.**
- 51 countries on both axes; **HRV and HKG absent entirely** — consistent with dropping them.
- No self-pairs; zero NULL values; matrix fully symmetric within methodology (0 asymmetric cells, 2025, tol 1e-9).
- Four target sectors complete: 51×50 = 2,550 directed pairs each, both methodologies, 2025. (Incomplete pairs exist only in H4912 and H50 — out of scope.)
- Value ranges, 4 sectors 2025: ANS [0.052, 0.703], SCR [0.024, 0.768] — all within [0,1].

## User-confirmed decisions (Stage 0 checkpoint)
- Vintage: **2025** (no mixed vintages).
- Drop HRV and HKG from all calculations, incl. Benchmark A → 51-country set (heterogeneity file already excludes them; policy DB will be filtered to match).
- Sector label: report K64 verbatim as "Financial service activities, except insurance and pension funding" (not "commercial banking").
- Sector codes: J62_63, J61, K64, K65.

## Stage 1 (2026-07-07)
- User decisions logged: ANS = headline, SCR alongside with ordering-reversal flags; discriminatory-only variant skipped (composition described in policy-area terms only); Stage 2 numeric rule = exact match headline + binary-only sensitivity + numeric-share column. Zero missing ANS values in scope (restated per user instruction).
- Stage 1 inputs: heterogeneity parquet, filters TIME_PERIOD='2025', ACTIVITY ∈ {J62_63, J61, K64, K65}, MEASURE='STRI_H', STRI_TYPE='MAIN_STRI'. OBS_VALUE cast to double. No rows dropped beyond filters.
- Benchmark A = unweighted mean of India's 50 counterpart scores per sector/methodology (n=50 verified each cell). Benchmark B = AUS–GBR cell. Symmetry of all three focal pairs re-verified per sector/methodology.
- Script: `stage1.py`; results: `stage1_results.csv` (session scratch; delivered at end).

## Stage 3 (2026-07-07)
- Memo decision (user, option c): headline includes all measures; memo-excluded reported alongside; memo items tagged in listings.
- Differing-measure identification: same normalized comparison as Stage 2 (stage2_ans2025.csv), pairs IND–AUS and IND–GBR, 2025.
- Policy-area grouping via user-verified prefix mapping (1=foreign entry, 2=movement of people, 3=other discriminatory, 4=competition, 5=transparency).
- Verification: differing counts ÷ sector measure totals reproduce Stage 2 headline distances exactly (e.g., J61 IND–AUS 31/110=0.2818; K64 IND–GBR 45/100=0.45).
- Full list (268 rows) → `stage3_differing_measures.csv` in project folder: pair, sector, policy area, code, verbatim label, memo flag, IND/AUS/GBR answers. No rows dropped.
- Script: stage3.py.

## Stage 4 (2026-07-07)
- Exhibits: chart1_heterogeneity_2025.png/.svg (published ANS values, S1 tab); chart2_policy_areas_2025.png/.svg (Stage 3 counts). Sector names shortened on charts; full verbatim ISIC labels in appendix ReadMe.
- Data appendix: data_appendix_STRI_IND_AUS_GBR_2025.xlsx (tabs: ReadMe, S1_Heterogeneity, S2_Distances, S2_vs_S1, S3_PolicyAreaCounts, S3_DifferingMeasures, Cleaning_Log). Values only, no formulas.
- Reproducibility: consolidated stri_analysis.py rerun end-to-end from the two raw CSVs; regenerated Stage 1–3 outputs verified identical to session results (only difference: session file carries extra sym_ok diagnostic column).
- Self-audit correction: skeleton initially misrounded J62_63 IND–AUS (0.260→0.259) and India's J62_63 average (0.259→0.258); corrected before delivery. All other skeleton/chart numbers verified against appendix (24/24 checks pass after fix).

## Open items
- Policy-area mapping (prefix 1=foreign entry, 2=movement of people, 3=other discriminatory measures, 4=barriers to competition, 5=regulatory transparency) — **user-verified external fact, confirmed 2026-07-07** after corroboration against verbatim labels. Discriminatory-only variant SKIPPED (no classification field); composition described in policy-area terms only.
- "Memo:"-labelled measures exist in the policy DB → quantified at Stage 2 (J61: 16, J62_63: 10, K64: 7, K65: 8); inclusion decision pending user.

## Stage 2 (2026-07-07)
- Input: policy DB parquet, MEASURE='ANS', TIME_PERIOD='2025', 4 sectors, 51 countries (HRV/HKG have no 2025 rows; none dropped explicitly). Balanced panel verified (51 countries × identical measure set per sector).
- Answer normalization: trim + lowercase; values parseable as numbers reformatted via float → '%.10g' so "100" ≡ "100.0". No other recoding.
- Distance = share of measures where normalized answers differ (unweighted). Variants: `all` (headline), `binary_only` (measures whose 51 answers are all yes/no; excludes exactly the numeric measures), `excl_memo` (drops "Memo:"-labelled measures).
- Numeric measures per sector (any country's answer numeric): J61 7/110 (6.4%), J62_63 8/72 (11.1%), K64 8/100 (8.0%), K65 9/97 (9.3%).
- Missing/non-applicable: ZERO missing ANS values in scope → no imputation, no missing-value sensitivity possible or needed.
- Benchmark A (own) = unweighted mean of India's 50 bilateral matching distances.
- Comparison vs published ANS heterogeneity: corr = 0.940 over 16 cells; divergences >2.5pp in 5 cells (see stage2_vs_stage1.csv); not reconciled by memo-exclusion or binary-only variants → cause not identifiable from loaded data (flagged unexplained; likely candidates outside data: OECD weighting/aggregation).
- Scripts: stage2.py, cmp.py; outputs: stage2_results.csv, stage2_vs_stage1.csv, stage2_ans2025.csv.
- Mixed-type answers (yes/no + numeric) → Stage 2 match rule: exact equality (after case/number normalization); sensitivity alternative to be shown. Zero NULL/`n.a.`-type answers in scope (verified).
- Heterogeneity METHODOLOGY variant (ANS vs SCR) for Stage 1: pending user choice.
