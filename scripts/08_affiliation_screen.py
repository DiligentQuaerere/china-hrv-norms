"""Step 8 (fast): author-affiliation screen for the backward citation check.

Title screening cannot tell whether a reference comes from a Chinese adult cohort,
because several included cohorts have titles without any place name. This script
retrieves affiliations from Europe PMC in batches of DOIs (one request per 20
references) and flags any reference with a Chinese, Taiwanese, Hong Kong or Macau
affiliation.

Usage
-----
    python scripts/08_affiliation_screen.py                 # tier A + B, batched
    python scripts/08_affiliation_screen.py --tier A
    python scripts/08_affiliation_screen.py --batch 40 --sleep 0.5

Outputs (outputs/backward_citation_check/)
    affiliation_check.csv
    affiliation_summary.json
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
from pathlib import Path

import requests

ROOT = Path(__file__).resolve().parents[1]
IN_CSV = ROOT / "outputs" / "backward_citation_check" / "to_check.csv"
OUT_DIR = ROOT / "outputs" / "backward_citation_check"
CACHE = ROOT / "data" / "raw" / "epmc_affil_cache"

EPMC = "https://www.ebi.ac.uk/europepmc/webservices/rest/search"
UA = {"User-Agent": "china-hrv-norms/1.0 (backward citation affiliation screen)"}

CHINA_HINT = re.compile(
    r"chin(a|ese)|hong\s?kong|taiwan|taipei|macao|macau|"
    r"beijing|shanghai|guangzhou|wuhan|chengdu|nanjing|hangzhou|tianjin|"
    r"xi'?an|shenyang|changsha|chongqing|jinan|harbin|kunming|suzhou|qingdao",
    re.I,
)


def collect_affiliations(hit: dict) -> str:
    parts = [hit.get("affiliation", "")]
    author_list = (hit.get("authorList") or {}).get("author", []) or []
    for author in author_list:
        details = (author.get("authorAffiliationDetailsList") or {}).get("authorAffiliation", [])
        for item in details:
            parts.append(item.get("affiliation", ""))
    seen: list[str] = []
    for part in parts:
        part = (part or "").strip()
        if part and part not in seen:
            seen.append(part)
    return " | ".join(seen)


def query_batch(dois: list[str], batch: int, sleep: float) -> dict[str, dict]:
    """Query Europe PMC for a list of DOIs, `batch` per request. Returns doi -> hit."""
    results: dict[str, dict] = {}
    for start in range(0, len(dois), batch):
        chunk = dois[start : start + batch]
        query = " OR ".join(f'DOI:"{d}"' for d in chunk)
        params = {
            "query": query,
            "format": "json",
            "resultType": "core",
            "pageSize": max(len(chunk) * 2, 25),
        }
        for attempt in range(3):
            try:
                resp = requests.get(EPMC, params=params, headers=UA, timeout=25)
                if resp.status_code == 200:
                    for hit in resp.json().get("resultList", {}).get("result", []):
                        doi = (hit.get("doi") or "").lower()
                        if doi:
                            results[doi] = hit
                    break
                time.sleep(2 * (attempt + 1))
            except requests.RequestException:
                time.sleep(2 * (attempt + 1))
        print(f"  batch {start // batch + 1}: {len(chunk)} dois -> cumulative hits {len(results)}", flush=True)
        time.sleep(sleep)
    return results


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--tier", choices=["A", "B", "all"], default="all")
    ap.add_argument("--batch", type=int, default=20)
    ap.add_argument("--sleep", type=float, default=0.4)
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    with IN_CSV.open(encoding="utf-8") as fh:
        rows = list(csv.DictReader(fh))
    if args.tier != "all":
        rows = [r for r in rows if r["tier"].startswith(args.tier)]

    dois = sorted({r["ref_doi"].strip().lower() for r in rows if r.get("ref_doi", "").strip()})
    print(f"{len(rows)} references, {len(dois)} with DOI", flush=True)
    hits_by_doi = query_batch(dois, args.batch, args.sleep)

    out_rows: list[dict] = []
    for row in rows:
        doi = row.get("ref_doi", "").strip().lower()
        hit = hits_by_doi.get(doi, {})
        affil = collect_affiliations(hit) if hit else ""
        if not doi:
            verdict = "no_doi"
        elif not hit:
            verdict = "not_found"
        elif CHINA_HINT.search(affil):
            verdict = "china_affiliation"
        else:
            verdict = "no_china_affiliation"
        out_rows.append(
            {
                "source_pmcid": row["source_pmcid"],
                "tier": row["tier"],
                "priority": row["priority"],
                "ref_year": row["ref_year"],
                "ref_title": row["ref_title"],
                "ref_journal": row["ref_journal"],
                "ref_doi": row["ref_doi"],
                "epmc_pmcid": hit.get("pmcid", ""),
                "affiliation": affil[:700],
                "verdict": verdict,
            }
        )

    out_csv = OUT_DIR / "affiliation_check.csv"
    with out_csv.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(out_rows[0].keys()))
        writer.writeheader()
        writer.writerows(out_rows)

    hits = [r for r in out_rows if r["verdict"] == "china_affiliation"]
    summary = {
        "screened": len(out_rows),
        "with_doi": len(dois),
        "china_affiliation": len(hits),
        "no_china_affiliation": sum(1 for r in out_rows if r["verdict"] == "no_china_affiliation"),
        "not_found": sum(1 for r in out_rows if r["verdict"] == "not_found"),
        "no_doi": sum(1 for r in out_rows if r["verdict"] == "no_doi"),
        "china_affiliation_titles": [r["ref_title"] for r in hits],
    }
    (OUT_DIR / "affiliation_summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in summary.items() if k != "china_affiliation_titles"}, ensure_ascii=False, indent=2))
    for title in summary["china_affiliation_titles"]:
        print("  HIT:", title)
    print(f"\nWrote {out_csv}")


if __name__ == "__main__":
    main()
