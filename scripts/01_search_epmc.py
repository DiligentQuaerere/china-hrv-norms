"""Step 1: Systematic search on PubMed Central (NCBI E-utilities) for Chinese short-term (5-min) HRV studies (2010-2026).

Outputs:
- data/raw/pmc_search_results.json: deduplicated candidate records with PMCID, PMID, title, journal, year, DOI, query tags.
"""

from __future__ import annotations

from datetime import date
import json
import time
from pathlib import Path
import requests

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

ESEARCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi"
ESUMMARY_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi"
NCBI_IDENT = {
    "tool": "china-hrv-norms",
    "email": "china-hrv-norms@users.noreply.github.com",
}

QUERIES = {
    "Q1_normative_chinese": (
        '("heart rate variability"[Title/Abstract] OR "HRV"[Title/Abstract]) '
        'AND ("Chinese"[Body - All Words] OR "China"[Affiliation]) '
        'AND ("normative"[Body - All Words] OR "reference values"[Body - All Words] '
        'OR "normal values"[Body - All Words] OR "healthy adults"[Body - All Words] '
        'OR "healthy Chinese"[Body - All Words]) '
        'AND ("5 min"[Body - All Words] OR "5-min"[Body - All Words] '
        'OR "5 minutes"[Body - All Words] OR "five minutes"[Body - All Words] '
        'OR "short-term"[Body - All Words]) '
        'AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] '
        'AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]'
    ),
    "Q2_healthy_controls_students": (
        '"heart rate variability"[Title/Abstract] '
        'AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] '
        'AND "LF/HF"[Body - All Words] '
        'AND ("China"[Affiliation] AND ("Chinese"[Body - All Words] OR "Beijing"[Body - All Words] '
        'OR "Shanghai"[Body - All Words] OR "Guangzhou"[Body - All Words] '
        'OR "Wuhan"[Body - All Words] OR "Chengdu"[Body - All Words] '
        'OR "Nanjing"[Body - All Words] OR "Taiwan"[Body - All Words])) '
        'AND ("healthy controls"[Body - All Words] OR "healthy volunteers"[Body - All Words] '
        'OR "college students"[Body - All Words] OR "university students"[Body - All Words] '
        'OR "healthy subjects"[Body - All Words] OR "healthy participants"[Body - All Words]) '
        'AND ("5 min"[Body - All Words] OR "5-min"[Body - All Words] '
        'OR "5 minutes"[Body - All Words] OR "five-minute"[Body - All Words]) '
        'AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]'
    ),
    "Q3_title_hrv_chinese_healthy": (
        '"heart rate variability"[Title] '
        'AND ("Chinese"[Title/Abstract] OR "China"[Affiliation]) '
        'AND ("healthy"[Title/Abstract] OR "control"[Title/Abstract] OR "students"[Title/Abstract]) '
        'AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] '
        'AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]'
    ),
    "Q4_chinese_5min_healthy_broad": (
        '"heart rate variability"[Title/Abstract] '
        'AND ("healthy controls"[Body - All Words] OR "healthy adults"[Body - All Words] '
        'OR "healthy volunteers"[Body - All Words] OR "healthy subjects"[Body - All Words]) '
        'AND ("5-min"[Body - All Words] OR "5 min"[Body - All Words] OR "five-minute"[Body - All Words]) '
        'AND ("China"[Affiliation] OR "Taiwan"[Affiliation] OR "Hong Kong"[Affiliation]) '
        'AND "SDNN"[Body - All Words] AND "RMSSD"[Body - All Words] '
        'NOT "24-hour"[Title] NOT "24-h"[Title] NOT "Holter"[Title] '
        'AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]'
    ),
    "Q5_chinese_taiwanese_normative_community": (
        '"heart rate variability"[Title/Abstract] '
        'AND ("Chinese"[Title/Abstract] OR "Taiwanese"[Title/Abstract]) '
        'AND ("healthy"[Title/Abstract] OR "normal"[Title/Abstract] OR "normative"[Title/Abstract] '
        'OR "reference"[Title/Abstract] OR "adults"[Title/Abstract] OR "students"[Title/Abstract]) '
        'AND "SDNN"[Body - All Words] '
        'AND ("5 min"[Body - All Words] OR "5-min"[Body - All Words] OR "5 minutes"[Body - All Words] '
        'OR "short-term"[Body - All Words]) '
        'NOT "24-hour"[Title] NOT "Holter"[Title] '
        'AND "2010/01/01"[PDAT] : "2026/12/31"[PDAT]'
    ),
}


def esearch_pmc(term: str, retmax: int = 250) -> tuple[int, list[str]]:
    r = requests.get(
        ESEARCH_URL,
        params={
            **NCBI_IDENT,
            "db": "pmc",
            "term": term,
            "retmode": "json",
            "retmax": retmax,
            "sort": "relevance",
        },
        timeout=30,
    )
    r.raise_for_status()
    data = r.json()["esearchresult"]
    count = int(data["count"])
    ids = list(data.get("idlist", []))
    assert count <= retmax, f"Query truncated: total hits ({count}) exceeded retmax ({retmax}); increase retmax."
    return count, ids


def esummary_pmc(ids: list[str]) -> dict[str, dict]:
    out: dict[str, dict] = {}
    batch_size = 80
    for i in range(0, len(ids), batch_size):
        batch = ids[i : i + batch_size]
        r = requests.get(
            ESUMMARY_URL,
            params={
                **NCBI_IDENT,
                "db": "pmc",
                "id": ",".join(batch),
                "retmode": "json",
            },
            timeout=30,
        )
        r.raise_for_status()
        res = r.json().get("result", {})
        for uid in batch:
            if uid in res:
                out[uid] = res[uid]
        time.sleep(0.4)
    return out


def parse_summary(uid: str, meta: dict, query_tags: list[str]) -> dict:
    articleids = {item["idtype"]: item["value"] for item in meta.get("articleids", [])}
    pmcid = articleids.get("pmcid", f"PMC{uid}")
    if not pmcid.startswith("PMC"):
        pmcid = f"PMC{pmcid}"
    pubdate = meta.get("pubdate", "")
    year = None
    for tok in pubdate.split():
        if tok.isdigit() and len(tok) == 4:
            year = int(tok)
            break
    authors = [a.get("name", "") for a in meta.get("authors", [])]
    first_author = authors[0] if authors else ""
    return {
        "uid": uid,
        "pmcid": pmcid,
        "pmid": articleids.get("pmid", ""),
        "doi": articleids.get("doi", ""),
        "title": meta.get("title", "").strip(),
        "journal": meta.get("fulljournalname", meta.get("source", "")),
        "pubdate": pubdate,
        "year": year,
        "first_author": first_author,
        "query_tags": sorted(query_tags),
    }


def main() -> None:
    query_counts: dict[str, int] = {}
    id_to_tags: dict[str, set[str]] = {}

    for tag, q in QUERIES.items():
        count, idlist = esearch_pmc(q, retmax=500)
        query_counts[tag] = count
        print(f"[{tag}] total_hits={count}, fetched_ids={len(idlist)}")
        for uid in idlist:
            id_to_tags.setdefault(uid, set()).add(tag)
        time.sleep(0.4)

    all_ids = list(id_to_tags.keys())
    print(f"Unique candidate PMCIDs: {len(all_ids)}")
    summaries = esummary_pmc(all_ids)

    records = []
    for uid in all_ids:
        if uid in summaries:
            records.append(parse_summary(uid, summaries[uid], list(id_to_tags[uid])))

    records.sort(key=lambda x: (-(len(x["query_tags"])), -(x["year"] or 0), x["pmcid"]))

    payload = {
        "search_date": date.today().isoformat(),
        "database": "PubMed Central (NCBI E-utilities)",
        "queries": QUERIES,
        "query_counts": query_counts,
        "total_unique_retrieved": len(records),
        "records": records,
    }
    out_path = RAW_DIR / "pmc_search_results.json"
    out_path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Saved {len(records)} candidate records -> {out_path}")


if __name__ == "__main__":
    main()
