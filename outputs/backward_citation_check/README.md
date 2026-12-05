# Backward citation check — outputs

Evidence for the reference-list screening reported in Methods 2.1 and in the OSF registration.

Reproduce with:

```bash
python scripts/07_backward_citation_check.py     # harvest and filter reference lists
python scripts/08_affiliation_screen.py          # retrieve affiliations from Europe PMC
```

Requires the cached JATS full texts of the 24 included cohorts (`data/raw/xml_cache/`, re-fetchable with `scripts/02_fetch_and_mine_tables.py`) and network access to Europe PMC for the second step.

## Files

| File | Rows | Contents |
|---|---|---|
| `refs_all.csv` | 941 | every unique reference harvested from the 24 included cohorts, with title, journal, year, first authors, DOI, PMID and normalised title |
| `candidates.csv` | 318 | references whose title matched the HRV keyword filter, with `tier` (A_narrow / B_broad) and `priority` flags |
| `to_check.csv` | 304 | references remaining after removing 14 that the primary search had already screened; sorted with priority rows first |
| `affiliation_check.csv` | 304 | one row per reference with the author affiliation retrieved from Europe PMC and a `verdict` (china_affiliation / no_china_affiliation / not_found / no_doi) |
| `summary.json` | - | counts from step 07 (1,008 parsed, 941 unique, 318 keyword-matched, 14 already screened, 304 to check) |
| `affiliation_summary.json` | - | counts from step 08 (275 affiliations retrieved, 15 not found, 14 without DOI, 20 with a Chinese / Taiwanese / Hong Kong affiliation) |

## Result

Twenty references carried a mainland China, Taiwan, Hong Kong or Macau affiliation. All were ineligible on inspection: patient samples, intervention or device studies, environmental exposure panels, and non-resting protocols. The remaining 284 references were not drawn from a Chinese adult cohort. **No additional eligible cohort was identified.**

Two references assessed individually are worth recording because they are easy to mistake for eligible work:

- Choi et al. 2020, *Frontiers in Aging Neuroscience* (DOI 10.3389/fnagi.2020.610626) — title says "healthy Asian adults" but the cohort was recruited in South Korea; outside the pre-specified geographic scope.
- Yang et al. 2020, *Psychophysiology* (DOI 10.1111/psyp.13535) — authors affiliated with the University of Pittsburgh; the sample is a US cohort of offspring of mothers with depression, therefore neither geographically eligible nor a healthy adult sample.

## Note on coverage

Of the 304 references screened, 288 carried a DOI and 275 of those (90.5%) returned an affiliation record from Europe PMC; 15 DOIs returned no record and 14 references had no DOI. Those 29 references were screened on title and journal only. This is stated in the registration and in Methods 2.1.
