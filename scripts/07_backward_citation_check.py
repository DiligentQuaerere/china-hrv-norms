"""Step 7: backward citation check (reference-list screening) for the 24 included cohorts.

Purpose
-------
The main search covered PubMed Central only. This script harvests the reference
lists of the 24 included cohorts from the cached JATS XML, filters them by
HRV-related keywords, removes records that were already screened by the main
search, and writes a short list for manual title screening.

It does NOT decide eligibility. It only produces a to-check list.

Usage
-----
    python scripts/07_backward_citation_check.py
    python scripts/07_backward_citation_check.py --keywords-only   # skip keyword filter

Outputs (outputs/backward_citation_check/)
    refs_all.csv        every parsed reference
    candidates.csv      references whose title matches the HRV keyword filter
    to_check.csv        candidates that are NOT already in the main search
    summary.json        counts, for pasting into the manuscript
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDIES = ROOT / "data" / "extracted" / "china_hrv_studies.csv"
XML_CACHE = ROOT / "data" / "raw" / "xml_cache"
SEARCH_JSON = ROOT / "data" / "raw" / "pmc_search_results.json"
SCREEN_LOG = ROOT / "data" / "raw" / "screening_log_auto.csv"
OUT_DIR = ROOT / "outputs" / "backward_citation_check"

KEYWORDS = [
    r"heart rate variability",
    r"\bHRV\b",
    r"heart-rate variability",
    r"autonomic",
    r"sinus arrhythmia",
    r"vagal",
    r"cardiac autonomic",
    r"spectral analysis of (heart|cardiac)",
]

# Narrow tier: titles that name the measure itself. Screen these first.
NARROW = [
    r"heart rate variability",
    r"heart-rate variability",
    r"\bHRV\b",
]

# Titles carrying a location / population / normative hint: screen these before the rest.
PRIORITY_HINT = (
    r"chin(a|ese)|taiwan|hong\s?kong|asian|"
    r"college students?|university students?|young adults?|healthy (adults?|subjects?|volunteers?|controls?)|"
    r"normal values?|reference (values?|ranges?|data)|normative|baseline"
)


def norm_title(text: str) -> str:
    """Lowercase alphanumeric-only form used for title matching."""
    return re.sub(r"[^a-z0-9]+", "", (text or "").lower())


def local(tag: str) -> str:
    """Strip the XML namespace so JATS tags can be matched by local name."""
    return tag.rsplit("}", 1)[-1]


def text_of(node) -> str:
    if node is None:
        return ""
    return " ".join("".join(node.itertext()).split())


def first_text(parent, names: tuple[str, ...]) -> str:
    """Return the text of the first descendant whose local tag name is in `names`."""
    if parent is None:
        return ""
    for node in parent.iter():
        if local(node.tag) in names and text_of(node):
            return text_of(node)
    return ""


def first_text_direct(parent, name: str) -> str:
    """Prefer a direct child with this local tag; fall back to any descendant."""
    if parent is None:
        return ""
    for node in list(parent):
        if local(node.tag) == name and text_of(node):
            return text_of(node)
    for node in parent.iter():
        if local(node.tag) == name and text_of(node):
            return text_of(node)
    return ""


def parse_refs(xml_path: Path) -> list[dict]:
    """Return one dict per <ref> element in a JATS article (stdlib XML only)."""
    tree = ET.parse(str(xml_path))
    root = tree.getroot()
    refs: list[dict] = []

    for ref in root.iter():
        if local(ref.tag) != "ref":
            continue
        # guard against nested <ref> matches inside reference lists of sub-articles
        citation = None
        for child in ref:
            if local(child.tag) in ("element-citation", "mixed-citation"):
                citation = child
                break
        if citation is None:
            continue

        title = ""
        for name in ("article-title", "chapter-title", "source"):
            title = first_text_direct(citation, name)
            if title:
                break

        journal = first_text_direct(citation, "journal-title") or first_text_direct(citation, "source")

        year = first_text_direct(citation, "year")
        if not year:
            year = first_text_direct(citation, "date")[:4]

        authors: list[str] = []
        for node in citation.iter():
            if local(node.tag) == "name":
                surname = first_text_direct(node, "surname")
                given = first_text_direct(node, "given-names")
                if surname:
                    authors.append(f"{surname} {given}".strip())
            elif local(node.tag) == "string-name":
                value = text_of(node)
                if value:
                    authors.append(value)
            if len(authors) >= 6:
                break

        doi = pmid = ""
        for node in citation.iter():
            if local(node.tag) != "pub-id":
                continue
            kind = (node.get("pub-id-type") or "").lower()
            value = text_of(node)
            if kind == "doi":
                doi = value
            elif kind == "pmid":
                pmid = value

        refs.append(
            {
                "ref_title": title,
                "ref_journal": journal,
                "ref_year": year,
                "ref_first_authors": "; ".join(authors[:6]),
                "ref_doi": doi,
                "ref_pmid": pmid,
                "ref_title_norm": norm_title(title),
            }
        )
    return refs


def load_known() -> tuple[set[str], set[str], set[str]]:
    """Collect PMCIDs, DOIs and normalised titles already covered by the main search."""
    pmcids: set[str] = set()
    dois: set[str] = set()
    titles: set[str] = set()

    with STUDIES.open(encoding="utf-8") as fh:
        for row in csv.DictReader(fh):
            if row.get("pmcid"):
                pmcids.add(row["pmcid"].strip().upper())
            if row.get("doi"):
                dois.add(row["doi"].strip().lower())
            titles.add(norm_title(row.get("first_author", "") + " " + row.get("year", "")))

    if SCREEN_LOG.exists():
        with SCREEN_LOG.open(encoding="utf-8") as fh:
            for row in csv.DictReader(fh):
                if row.get("pmcid"):
                    pmcids.add(row["pmcid"].strip().upper())

    if SEARCH_JSON.exists():
        data = json.loads(SEARCH_JSON.read_text(encoding="utf-8"))
        for rec in data.get("records", []):
            if rec.get("pmcid"):
                pmcids.add(str(rec["pmcid"]).strip().upper())
            if rec.get("doi"):
                dois.add(str(rec["doi"]).strip().lower())
            if rec.get("title"):
                titles.add(norm_title(rec["title"]))

    return pmcids, dois, titles


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--keywords-only", action="store_true", help="skip keyword filtering")
    args = ap.parse_args()

    OUT_DIR.mkdir(parents=True, exist_ok=True)

    with STUDIES.open(encoding="utf-8") as fh:
        cohorts = list(csv.DictReader(fh))

    all_refs: list[dict] = []
    missing_xml: list[str] = []
    for row in cohorts:
        pmcid = (row.get("pmcid") or "").strip().upper()
        if not pmcid:
            continue
        xml_path = XML_CACHE / f"{pmcid}.xml"
        if not xml_path.exists():
            missing_xml.append(pmcid)
            continue
        for ref in parse_refs(xml_path):
            ref["source_pmcid"] = pmcid
            ref["source_study"] = row.get("study_id", "")
            all_refs.append(ref)

    # de-duplicate identical references across source articles
    seen: set[tuple[str, str]] = set()
    unique_refs: list[dict] = []
    for ref in all_refs:
        key = (ref["ref_title_norm"], (ref["ref_doi"] or "").lower())
        if key in seen:
            continue
        seen.add(key)
        unique_refs.append(ref)

    pattern = re.compile("|".join(KEYWORDS), re.I)
    narrow_pattern = re.compile("|".join(NARROW), re.I)
    hint_pattern = re.compile(PRIORITY_HINT, re.I)
    candidates = unique_refs if args.keywords_only else [
        r for r in unique_refs if r["ref_title"] and pattern.search(r["ref_title"])
    ]
    for ref in candidates:
        ref["tier"] = "A_narrow" if narrow_pattern.search(ref["ref_title"]) else "B_broad"
        ref["priority"] = "yes" if hint_pattern.search(ref["ref_title"]) else "no"

    known_pmcids, known_dois, known_titles = load_known()
    for ref in candidates:
        doi = (ref["ref_doi"] or "").lower()
        title = ref["ref_title_norm"]
        if doi and doi in known_dois:
            ref["already_screened"] = "by_doi"
        elif title and title in known_titles:
            ref["already_screened"] = "by_title"
        else:
            ref["already_screened"] = ""

    to_check = [r for r in candidates if not r["already_screened"]]
    to_check.sort(key=lambda r: (r["priority"] != "yes", r["tier"] != "A_narrow", r["ref_title"].lower()))

    def dump(path: Path, rows: list[dict]) -> None:
        if not rows:
            path.write_text("", encoding="utf-8")
            return
        fields = list(rows[0].keys())
        with path.open("w", encoding="utf-8", newline="") as fh:
            writer = csv.DictWriter(fh, fieldnames=fields)
            writer.writeheader()
            writer.writerows(rows)

    dump(OUT_DIR / "refs_all.csv", unique_refs)
    dump(OUT_DIR / "candidates.csv", candidates)
    dump(OUT_DIR / "to_check.csv", to_check)

    summary = {
        "cohorts_with_xml": len({r["source_pmcid"] for r in all_refs}),
        "cohorts_missing_xml": missing_xml,
        "references_parsed": len(all_refs),
        "references_unique": len(unique_refs),
        "keyword_candidates": len(candidates),
        "already_screened": len(candidates) - len(to_check),
        "to_check": len(to_check),
        "to_check_priority": sum(1 for r in to_check if r["priority"] == "yes"),
        "to_check_tier_a": sum(1 for r in to_check if r["tier"] == "A_narrow"),
        "to_check_tier_b": sum(1 for r in to_check if r["tier"] == "B_broad"),
        "with_doi": sum(1 for r in to_check if r["ref_doi"]),
    }
    (OUT_DIR / "summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2), encoding="utf-8"
    )

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"\nWrote {OUT_DIR}")
    print("Next: open to_check.csv and screen the titles by hand.")


if __name__ == "__main__":
    main()
