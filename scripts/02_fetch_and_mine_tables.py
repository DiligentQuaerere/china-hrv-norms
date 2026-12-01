"""Step 2: Title screening, batch JATS XML fetch from NCBI PMC, and table/methods mining.

Strictly extracts verbatim tables and method excerpts from real PMC full-text XML
for human/agent verification. Never fabricates values.
"""

from __future__ import annotations

import csv
import json
import re
import time
from pathlib import Path
import requests
from lxml import etree

ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = ROOT / "data" / "raw"
XML_CACHE = RAW_DIR / "xml_cache"
XML_CACHE.mkdir(parents=True, exist_ok=True)

EFETCH_URL = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi"
NCBI_IDENT = {
    "tool": "china-hrv-norms",
    "email": "china-hrv-norms@users.noreply.github.com",
}
REFERENCE_PMCIDS = ["PMC5624990"]  # Shaffer & Ginsberg (2017) Table 6 for Nunan (2010) machine audit

TITLE_EXCLUDE_PATTERNS = [
    (r"\b(rat|rats|mice|mouse|murine|canine|dog|dogs|porcine|pig|rabbit|animal|zebrafish)\b", "animal_study"),
    (r"\b(fetal|fetus|neonate|neonatal|newborn|infant|infants|pediatric|paediatric|children|child|adolescent|adolescents|schoolchildren)\b", "non_adult_population"),
    (r"\b(pregnant|pregnancy|maternal|gestational|postpartum)\b", "pregnancy_study"),
    (r"\b(systematic review|meta-analysis|umbrella review|scoping review|narrative review|literature review|protocol for a)\b", "review_or_protocol"),
    (r"\b(24-hour|24-h|24 h|24h|ambulatory|holter)\b", "title_indicates_24h_or_holter"),
    (r"\b(athlete|athletes|marathon|ultramarathon|triathlon|elite)\b", "elite_athletes"),
]

HRV_HEADER_RE = re.compile(r"\b(SDNN|RMSSD|rMSSD|pNN50|LF/HF|LF\s*/\s*HF|HFnu|LFnu|LF\s*\(|HF\s*\()\b", re.I)
CHINA_AFFIL_RE = re.compile(
    r"\b(China|Chinese|Beijing|Shanghai|Guangzhou|Shenzhen|Wuhan|Chengdu|Nanjing|Hangzhou|Xi'an|Chongqing|Tianjin|Changsha|Zhengzhou|Harbin|Shenyang|Jinan|Kunming|Fuzhou|Xiamen|Suzhou|Hefei|Taiwan|Taipei|Hong Kong|Macau)\b",
    re.I,
)
FIVE_MIN_RE = re.compile(
    r"(5[\s-]?min|five[\s-]?min|300[\s-]?s\b|short-term)", re.I
)
TWENTY_FOUR_H_RE = re.compile(r"(24[\s-]?h|24[\s-]?hour|holter)", re.I)


def title_screen(title: str) -> tuple[bool, str]:
    t = title.lower()
    for pat, reason in TITLE_EXCLUDE_PATTERNS:
        if re.search(pat, t, re.I):
            return False, reason
    return True, "passed_title_screen"


def fetch_xml_batch(pmcids: list[str], max_retries: int = 3) -> tuple[dict[str, bytes], set[str]]:
    all_targets = list(dict.fromkeys(list(pmcids) + REFERENCE_PMCIDS))
    missing = [p for p in all_targets if not (XML_CACHE / f"{p}.xml").exists()]
    network_failed: set[str] = set()
    batch_size = 10
    for i in range(0, len(missing), batch_size):
        batch = missing[i : i + batch_size]
        ids_clean = [p.replace("PMC", "") for p in batch]
        succeeded = False
        for attempt in range(1, max_retries + 1):
            try:
                r = requests.get(
                    EFETCH_URL,
                    params={**NCBI_IDENT, "db": "pmc", "id": ",".join(ids_clean), "retmode": "xml"},
                    timeout=60,
                )
                r.raise_for_status()
                root = etree.fromstring(r.content)
                articles = root.xpath(".//article")
                for art in articles:
                    pmcid_nodes = art.xpath(".//article-meta/article-id[@pub-id-type='pmc']/text()")
                    if not pmcid_nodes:
                        pmcid_nodes = art.xpath(".//article-meta/article-id[@pub-id-type='pmcid']/text()")
                    if pmcid_nodes:
                        pid = pmcid_nodes[0].strip()
                        if not pid.startswith("PMC"):
                            pid = f"PMC{pid}"
                        (XML_CACHE / f"{pid}.xml").write_bytes(etree.tostring(art, encoding="utf-8"))
                print(f"Fetched batch {i//batch_size + 1}/{(len(missing)+batch_size-1)//batch_size}: {len(articles)}/{len(batch)} XMLs")
                succeeded = True
                break
            except Exception as exc:
                print(f"Batch {batch} attempt {attempt}/{max_retries} failed: {exc}")
                time.sleep(1.5 * attempt)
        if not succeeded:
            network_failed.update(batch)
        time.sleep(0.5)

    out: dict[str, bytes] = {}
    for p in pmcids:
        fp = XML_CACHE / f"{p}.xml"
        if fp.exists():
            out[p] = fp.read_bytes()
    return out, network_failed


def clean_text(node) -> str:
    return " ".join("".join(node.xpath(".//text()")).split())


def extract_article_info(pmcid: str, xml_bytes: bytes, meta: dict) -> dict:
    root = etree.fromstring(xml_bytes)

    affils = [clean_text(a) for a in root.xpath(".//front//aff")]
    affil_joined = " | ".join(affils)
    china_affil = bool(CHINA_AFFIL_RE.search(affil_joined))

    # Extract abstract & methods paragraphs
    abs_text = " ".join(clean_text(p) for p in root.xpath(".//abstract//p"))
    body_text = " ".join(clean_text(p) for p in root.xpath(".//body//p"))
    methods_secs = root.xpath(
        ".//sec[contains(translate(title, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'method') "
        "or contains(translate(title, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'participant') "
        "or contains(translate(title, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'subject') "
        "or contains(translate(title, 'ABCDEFGHIJKLMNOPQRSTUVWXYZ', 'abcdefghijklmnopqrstuvwxyz'), 'material')]"
    )
    method_paras = []
    for sec in methods_secs:
        for p in sec.xpath(".//p"):
            txt = clean_text(p)
            if txt and txt not in method_paras:
                method_paras.append(txt)
    if not method_paras:
        method_paras = [clean_text(p) for p in root.xpath(".//body//p")[:15]]

    methods_text = " ".join(method_paras)
    has_5min = bool(FIVE_MIN_RE.search(body_text + " " + abs_text))
    mentions_24h = bool(TWENTY_FOUR_H_RE.search(methods_text + " " + abs_text))

    # Extract HRV-relevant snippets from methods
    key_sents = []
    for sent in re.split(r"(?<=[.!?])\s+", methods_text):
        if re.search(r"(5[\s-]?min|five[\s-]?min|300[\s-]?s|supine|seated|sitting|resting|healthy|control|age|year|ECG|electrocardiogram|PPG|Kubios|China|Chinese|hospital|university)", sent, re.I):
            key_sents.append(sent)
    method_excerpt = " ".join(key_sents[:14])[:2400]

    # Parse all tables and keep HRV-relevant ones
    hrv_tables = []
    for tw in root.xpath(".//table-wrap"):
        label = clean_text(tw.xpath("./label")[0]) if tw.xpath("./label") else ""
        caption = clean_text(tw.xpath("./caption")[0]) if tw.xpath("./caption") else ""
        rows = []
        for tr in tw.xpath(".//tr"):
            cells = [clean_text(c) for c in tr.xpath("./th|./td")]
            if any(cells):
                rows.append(cells)
        table_blob = caption + "\n" + "\n".join(" | ".join(r) for r in rows)
        if HRV_HEADER_RE.search(table_blob) and len(rows) >= 2:
            # Also capture table footnote
            foot = " ".join(clean_text(fn) for fn in tw.xpath(".//table-wrap-foot"))
            hrv_tables.append(
                {
                    "label": label,
                    "caption": caption,
                    "rows": rows[:80],
                    "total_rows": len(rows),
                    "rows_truncated": len(rows) > 80,
                    "footnote": foot[:800],
                    "footnote_truncated": len(foot) > 800,
                }
            )

    return {
        "pmcid": pmcid,
        "pmid": meta.get("pmid", ""),
        "doi": meta.get("doi", ""),
        "year": meta.get("year"),
        "first_author": meta.get("first_author", ""),
        "journal": meta.get("journal", ""),
        "title": meta.get("title", ""),
        "china_affil": china_affil,
        "affil_sample": affil_joined[:300],
        "has_5min": has_5min,
        "mentions_24h": mentions_24h,
        "n_hrv_tables": len(hrv_tables),
        "abstract_excerpt": abs_text[:800],
        "method_excerpt": method_excerpt,
        "hrv_tables": hrv_tables,
    }


def main() -> None:
    search_data = json.loads((RAW_DIR / "pmc_search_results.json").read_text(encoding="utf-8"))
    records = search_data["records"]

    passed = []
    screening_rows = []
    for rec in records:
        ok, reason = title_screen(rec["title"])
        screening_rows.append(
            {
                "pmcid": rec["pmcid"],
                "pmid": rec["pmid"],
                "year": rec["year"],
                "title": rec["title"],
                "stage": "title_screen",
                "status": "pass" if ok else "exclude",
                "reason": reason,
            }
        )
        if ok:
            passed.append(rec)

    print(f"Title screen: {len(passed)}/{len(records)} passed.")
    xml_map, network_failed = fetch_xml_batch([r["pmcid"] for r in passed])
    print(f"XML available: {len(xml_map)}/{len(passed)} (network_failed={len(network_failed)})")

    mined = []
    for rec in passed:
        pmcid = rec["pmcid"]
        if pmcid not in xml_map:
            fail_reason = "network_fetch_failed_after_retries" if pmcid in network_failed else "xml_unavailable_oa_restricted"
            screening_rows.append(
                {
                    "pmcid": pmcid,
                    "pmid": rec["pmid"],
                    "year": rec["year"],
                    "title": rec["title"],
                    "stage": "fulltext_fetch",
                    "status": "exclude",
                    "reason": fail_reason,
                }
            )
            continue
        try:
            info = extract_article_info(pmcid, xml_map[pmcid], rec)
        except Exception as exc:
            screening_rows.append(
                {
                    "pmcid": pmcid,
                    "pmid": rec["pmid"],
                    "year": rec["year"],
                    "title": rec["title"],
                    "stage": "xml_parse",
                    "status": "exclude",
                    "reason": f"parse_error:{exc}",
                }
            )
            continue

        if not info["china_affil"]:
            reason = "non_china_affiliation"
            status = "exclude"
        elif info["n_hrv_tables"] == 0:
            reason = "no_hrv_table_in_xml"
            status = "exclude"
        elif not info["has_5min"]:
            reason = "no_5min_short_term_protocol"
            status = "exclude"
        else:
            reason = "candidate_for_manual_verification"
            status = "pass"
            mined.append(info)

        screening_rows.append(
            {
                "pmcid": pmcid,
                "pmid": rec["pmid"],
                "year": rec["year"],
                "title": rec["title"],
                "stage": "fulltext_auto_filter",
                "status": status,
                "reason": reason,
            }
        )

    with (RAW_DIR / "screening_log_auto.csv").open("w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["pmcid", "pmid", "year", "title", "stage", "status", "reason"])
        w.writeheader()
        w.writerows(screening_rows)

    (RAW_DIR / "mined_candidates.json").write_text(
        json.dumps(mined, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(f"High-value candidates with China affil + 5-min + HRV tables: {len(mined)}")


if __name__ == "__main__":
    main()
