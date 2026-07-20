# India's regulatory distance to Australia and the UK in services

How far apart are the regulatory rulebooks of India from regulations of Australia (ECTA, in force since Dec 2022) and the UK (CETA, in force since 15 Jul 2025)? This project measures *regulatory difference* — not restrictiveness — between India and both partners in four services sectors, using the OECD Services Trade Restrictiveness Index (STRI) regulatory database and heterogeneity indices, 2025 vintage, 51 countries.

Thread summary: [X thread](https://x.com/Shilpha_n/status/2074559912836001942)

## Key findings

- The sector gradient holds under every methodology tried: **computer services < telecom < insurance < financial services**. India's IT rulebook is closest to both partners; its financial-services rulebook is farthest.
- **Financial services (excl. insurance):** India–Australia 0.46, India–UK 0.44 — above India's own 50-country average (0.43) and far above the Australia–UK distance (0.28). Australia and the UK are regulatory near-neighbours; India is distant from both.
- Of 100 financial-services measures, India answers **45 differently from the UK** and **43 from Australia**; restrictions on foreign entry are the largest block on both sides.
- **Computer services** is the counterpoint: India's distances (0.26, 0.28) match its 50-country average.
- **Insurance twist:** India's 100% insurance-FDI reform (enacted Dec 2025) is already reflected in the 2025 data — equity answers match both partners — yet insurance remains India's second-most distant sector (35–39 other answers differ).

Caveats: distance measures how *different* two rulebooks are, not how restrictive; "which partner is closer" in finance is not robust across methodologies; indices code de jure measures only.

![Chart 1: regulatory heterogeneity by sector](chart1_heterogeneity_2025.png)

![Chart 2: policy-area composition of differing measures](chart2_policy_areas_2025.png)

## Repository contents

| File | Description |
|---|---|
| `stri_analysis.py` | End-to-end analysis: reproduces all stages from the two raw OECD CSVs |
| `stage3_differing_measures.csv` | All 268 measures where India's answer differs from Australia or the UK (verbatim labels, answers) |
| `data_appendix_STRI_IND_AUS_GBR_2025.xlsx` | Full data appendix: heterogeneity indices, own distances, methodology comparison, policy-area counts |
| `cleaning_log.md` | Complete data-cleaning and verification log, incl. SHA-256 hashes of raw files and an independent reproduction pass |
| `chart1_*.png/svg`, `chart2_*.png/svg` | Final charts |

## Reproducing

The two raw OECD files (~1.9 GB combined) are **not** in this repo. Download them from the [OECD Data Explorer](https://data-explorer.oecd.org/):

1. **STRI Regulatory Database** — dataflow `OECD.TAD.TPD:DSD_STRI_POLICY@DF_STRI_POLICY_MAIN(1.0)`, full CSV export
2. **STRI Heterogeneity Indices** — dataflow `OECD.TAD.TPD:DSD_STRI@DF_STRI_HETERO(1.0)`, full CSV export

Expected SHA-256 hashes (2025 vintage, as downloaded Jul 2026) are in `cleaning_log.md`. Then:

```bash
pip install duckdb pandas numpy matplotlib openpyxl
python3 stri_analysis.py --datadir /path/to/raw/csvs --outdir .
```

## Source and citation

Calculations from the OECD STRI regulatory database and heterogeneity indices (2025 vintage). Source: [OECD Services Trade Restrictiveness Index](https://www.oecd.org/en/topics/services-trade.html). Analysis and any errors are my own.

## License

 Underlying data © OECD, subject to OECD terms of use.
