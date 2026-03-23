#!/usr/bin/env python3
"""
Refideas Analyzer - Prototype v3
Analyzes a random sample of Wikipedia articles using Template:Refideas
to understand what types of references are suggested.

Enhanced with detailed source type classification using mwparserfromhell.
"""

import csv
import json
import os
import random
import re
import sys
import time
import urllib.parse
from collections import Counter
from datetime import datetime

import mwparserfromhell
import requests


SAMPLE_SIZE = 380
WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
LIFT_WING_API = "https://api.wikimedia.org/service/lw/inference/v1/models/outlink-topic-model:predict"

HEADERS = {
    "User-Agent": "RefideasAnalyzer/1.0 (research project; analyzing refideas template usage)"
}

WIKILINK_PATTERN = re.compile(r"\[\[([^\]|]+)(?:\|[^\]]+)?\]\]")
URL_PATTERN = re.compile(r"https?://[^\s\]\|>]+", re.IGNORECASE)
CITE_TEMPLATE_PATTERN = re.compile(r"\{\{\s*cite[^{]*\{?", re.IGNORECASE)

BOOK_INDICATORS = [
    r"ISBN",
    r"pp?\.?\s*\d+",
    r"vol\.?\s*\d+",
    r"ed\.?\s*\d+",
    r"[A-Z][a-z]+,\s*[A-Z]\.",
    r"\d{4}\s*\(.*\)",
]

ACADEMIC_DOMAINS = {
    "jstor.org",
    "pubmed.ncbi.nlm.nih.gov",
    "arxiv.org",
    "doi.org",
    "springer.com",
    "elsevier.com",
    "wiley.com",
    "nature.com",
    "sciencedirect.com",
    "sagepub.com",
    "tandfonline.com",
    "researchgate.net",
    "academia.edu",
    "scholar.google.com",
    "ncbi.nlm.nih.gov",
    "pubmed.gov",
    "ieee.org",
    "acm.org",
    "frontiersin.org",
    "plos.org",
    "mdpi.com",
    "hindawi.com",
    "cambridge.org",
    "oxfordjournals.org",
    "emerald.com",
    "taylorfrancis.com",
    "scielo.org",
    "bmj.com",
}

NEWS_DOMAINS = {
    "nytimes.com",
    "washingtonpost.com",
    "bbc.com",
    "reuters.com",
    "apnews.com",
    "theguardian.com",
    "cnn.com",
    "foxnews.com",
    "npr.org",
    "news.google.com",
    "abcnews.go.com",
    "nbcnews.com",
    "cbsnews.com",
    "msnbc.com",
    "latimes.com",
    "chicagotribune.com",
    "independent.co.uk",
    "telegraph.co.uk",
    "usatoday.com",
    "wsj.com",
    "bloomberg.com",
    "politico.com",
    "huffpost.com",
    "newsweek.com",
    "time.com",
    "theatlantic.com",
    "voanews.com",
    "aljazeera.com",
    "dw.com",
    "france24.com",
}

ARCHIVE_DOMAINS = {
    "archive.org",
    "web.archive.org",
    "loc.gov",
    "archives.gov",
    "digital.library.upenn.edu",
    "library.of.congress.gov",
    "bl.uk",
    "gallica.bnf.fr",
    "europeana.eu",
    "digitale-sammlungen.de",
}

GOVERNMENT_DOMAINS = {
    ".gov",
    ".mil",
    "gov.uk",
    "gc.ca",
    "gov.au",
    "govt.nz",
    "parliament.uk",
    "senate.gov",
    "house.gov",
    "whitehouse.gov",
}

DATABASE_DOMAINS = {
    "imdb.com",
    "discogs.com",
    "musicbrainz.org",
    "wikidata.org",
    "project-gutenberg.org",
    "openlibrary.org",
    "goodreads.com",
    "isbnsearch.org",
    "biblegateway.com",
    "ctan.org",
    "npmjs.com",
    "pypi.org",
    "github.com",
    "sourceforge.net",
}

SOCIAL_MEDIA_DOMAINS = {
    "twitter.com",
    "x.com",
    "youtube.com",
    "facebook.com",
    "instagram.com",
    "reddit.com",
    "tiktok.com",
    "linkedin.com",
    "flickr.com",
    "vimeo.com",
    "soundcloud.com",
    "spotify.com",
}

ENCYCLOPEDIA_DOMAINS = {"britannica.com", "worldcat.org", "encyclopedia.com"}

PRIMARY_SOURCE_KEYWORDS = [
    "manuscript",
    "ms.",
    "mss.",
    "autograph",
    "original letter",
    "personal letter",
    "diaries",
    "diary",
    "journal article",
    "unpublished",
    "archival",
    "primary source",
    "original document",
    "handwritten",
    "unpublished manuscript",
    "correspondence",
]


def get_pages_using_template(template_title: str, use_cache: bool = True) -> list[str]:
    """Fetch all pages transcluding a given template using embeddedin API.

    Args:
        template_title: The template name to query
        use_cache: If True, try to load/save page list from/to cache file
    """
    cache_file = f"cache_{template_title.replace(':', '_')}.json"

    if use_cache and os.path.exists(cache_file):
        print(f"Loading cached pages from {cache_file}...")
        with open(cache_file, "r") as f:
            return json.load(f)

    print(f"Fetching all pages using {template_title}...")

    all_pages = []
    params = {
        "action": "query",
        "list": "embeddedin",
        "eititle": template_title,
        "eilimit": 500,
        "format": "json",
    }

    max_pages = 30000
    page_count = 0

    while page_count < max_pages:
        try:
            resp = requests.get(WIKIPEDIA_API, params=params, headers=HEADERS)
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", 60))
                print(f"  Rate limited, waiting {retry_after}s...")
                time.sleep(min(retry_after, 120))
                continue
            resp.raise_for_status()
            data = resp.json()
        except requests.exceptions.HTTPError as e:
            print(f"  Error: {e}, retrying in 30s...")
            time.sleep(30)
            continue

        pages = data.get("query", {}).get("embeddedin", [])
        all_pages.extend([p["title"] for p in pages])
        page_count += len(pages)
        print(f"  Fetched {len(all_pages)} pages...")

        if "continue" in data:
            params["eicontinue"] = data["continue"]["eicontinue"]
        else:
            break

        time.sleep(1)

    print(f"Found {len(all_pages)} pages using {template_title}")

    if use_cache:
        print(f"Caching to {cache_file}...")
        with open(cache_file, "w") as f:
            json.dump(all_pages, f)

    return all_pages


def parse_refideas_params(wikitext: str) -> tuple[list[str], list[str]]:
    """Extract reference parameter values from Refideas template using mwparserfromhell.

    Returns:
        Tuple of (refs, errors)
    """
    all_refs = []
    errors = []

    try:
        parsed = mwparserfromhell.parse(wikitext)
    except Exception:
        return all_refs, errors

    templates = parsed.filter_templates()

    refideas_templates = []
    for template in templates:
        template_name = template.name.strip().lower()
        if template_name in [
            "refideas",
            "refidea",
            "ri",
            "ref ideas",
            "refideas-nonotice",
            "refsuggestion",
            "suggested sources",
            "suggested refs",
            "source ideas",
            "potential sources",
            "possible sources",
            "refideas-nonotice",
        ]:
            refideas_templates.append(template)

    for template in refideas_templates:
        params = template.params

        for param in params:
            param_name = param.name.strip()
            param_value = param.value.strip()

            param_value_clean = param_value.strip()

            if param_value_clean.startswith("*") or param_value_clean.startswith("#"):
                errors.append(f"Uses bullet/list syntax: '{param_value_clean[:50]}...'")
                continue

            if param_name.isdigit() or param_name.startswith(("f", "u")):
                if param_value:
                    all_refs.append(param_value)

        if not all_refs:
            for param in params:
                param_name = param.name.strip()
                param_value = param.value.strip()

                if param_value.startswith("*") or param_value.startswith("#"):
                    errors.append(f"Uses bullet/list syntax: '{param_value[:50]}...'")
                    continue

                if param_name not in ["comment", "state", "small"]:
                    if param_value:
                        all_refs.append(param_value)

    return all_refs, errors


def extract_domains(ref_text: str) -> list[str]:
    """Extract unique domains from URLs in reference text."""
    urls = URL_PATTERN.findall(ref_text)
    domains = []
    for url in urls:
        try:
            parsed = urllib.parse.urlparse(url)
            if parsed.netloc:
                domains.append(parsed.netloc.lower())
        except Exception:
            pass
    return domains


def classify_url_type(ref_text: str) -> str | None:
    """Classify URL-based references into specific categories."""
    domains = extract_domains(ref_text)
    if not domains:
        return None

    domain_checks = [
        (ARCHIVE_DOMAINS, "archive"),
        (GOVERNMENT_DOMAINS, "government"),
        (ACADEMIC_DOMAINS, "academic_journal"),
        (NEWS_DOMAINS, "news_organization"),
        (DATABASE_DOMAINS, "database"),
        (SOCIAL_MEDIA_DOMAINS, "social_media"),
        (ENCYCLOPEDIA_DOMAINS, "encyclopedia"),
    ]

    for domain in domains:
        if "archive.org" in domain or "web.archive.org" in domain:
            return "archive"

        for domain_set, category in domain_checks:
            if any(domain.endswith(d) or d in domain for d in domain_set):
                return category

    if "doi.org" in domains:
        return "academic_journal"
    if "arxiv.org" in domains:
        return "academic_journal"
    if any("ncbi" in d for d in domains):
        return "academic_journal"

    return None


def classify_reference(ref_text: str) -> str:
    """Classify a single reference entry into a detailed type."""
    ref_clean = ref_text.strip()

    if not ref_clean:
        return "empty"

    has_url = bool(URL_PATTERN.search(ref_clean))
    has_wikilink = bool(WIKILINK_PATTERN.search(ref_clean))
    has_cite_template = bool(CITE_TEMPLATE_PATTERN.search(ref_clean))

    has_book_indicators = any(
        re.search(indicator, ref_clean, re.IGNORECASE) for indicator in BOOK_INDICATORS
    )

    has_primary_keywords = any(
        re.search(keyword, ref_clean, re.IGNORECASE)
        for keyword in PRIMARY_SOURCE_KEYWORDS
    )

    if has_cite_template:
        return "citation_template"

    if has_url:
        url_type = classify_url_type(ref_text)
        if url_type:
            return url_type

        if has_book_indicators:
            return "book"
        return "url"

    if has_wikilink and not has_url:
        return "wiki_article"

    if has_primary_keywords and not has_url:
        return "primary_source"

    if has_book_indicators:
        return "book"

    return "other"


def get_article_topic(page_title: str) -> str | None:
    """Get article topic from Lift Wing API."""
    article_name = page_title.replace("Talk:", "").strip()
    if not article_name:
        return None
    try:
        time.sleep(0.5)  # Rate limiting
        data = {"page_title": article_name.replace(" ", "_"), "lang": "en"}
        resp = requests.post(
            LIFT_WING_API,
            headers={**HEADERS, "Content-Type": "application/json"},
            data=json.dumps(data),
            timeout=10,
        )
        if resp.status_code == 200:
            result = resp.json()
            predictions = result.get("prediction", {}).get("results", [])
            if predictions:
                return predictions[0]["topic"]
    except Exception:
        pass
    return None


def fetch_page_content(page_title: str) -> str | None:
    """Fetch raw wikitext for a page."""
    params = {
        "action": "query",
        "titles": page_title,
        "prop": "revisions",
        "rvprop": "content",
        "rvslots": "*",
        "format": "json",
    }
    max_retries = 3
    for attempt in range(max_retries):
        try:
            time.sleep(0.5)  # Rate limiting between requests
            resp = requests.get(WIKIPEDIA_API, params=params, headers=HEADERS)
            if resp.status_code == 429:
                retry_after = int(resp.headers.get("Retry-After", 60))
                print(
                    f"Error fetching {page_title}: rate limited, waiting {retry_after}s..."
                )
                time.sleep(min(retry_after, 120))
                continue
            resp.raise_for_status()
            data = resp.json()
            pages = data.get("query", {}).get("pages", {})
            for page_data in pages.values():
                if "revisions" in page_data:
                    return page_data["revisions"][0]["slots"]["main"]["*"]
            return None
        except Exception as e:
            if attempt < max_retries - 1:
                print(f"Error fetching {page_title}: {e}, retrying...")
                time.sleep(5)
                continue
            print(f"Error fetching {page_title}: {e}")
            return None
    return None


def analyze_page(page_title: str) -> dict:
    """Analyze a single page's Refideas usage."""
    wikitext = fetch_page_content(page_title)
    if not wikitext:
        return None

    refs, errors = parse_refideas_params(wikitext)

    ref_details = []
    ref_types = []
    all_domains = []
    for ref in refs:
        ref_type = classify_reference(ref)
        ref_types.append(ref_type)
        ref_details.append({"text": ref[:200], "type": ref_type})
        if ref_type == "url":
            all_domains.extend(extract_domains(ref))

    topic = get_article_topic(page_title)

    counts = Counter(ref_types)

    return {
        "page_title": page_title,
        "topic": topic,
        "total_references": len(refs),
        "url_count": counts.get("url", 0),
        "news_organization_count": counts.get("news_organization", 0),
        "academic_journal_count": counts.get("academic_journal", 0),
        "archive_count": counts.get("archive", 0),
        "government_count": counts.get("government", 0),
        "database_count": counts.get("database", 0),
        "social_media_count": counts.get("social_media", 0),
        "encyclopedia_count": counts.get("encyclopedia", 0),
        "book_count": counts.get("book", 0),
        "wiki_article_count": counts.get("wiki_article", 0),
        "primary_source_count": counts.get("primary_source", 0),
        "citation_template_count": counts.get("citation_template", 0),
        "other_count": counts.get("other", 0),
        "empty_count": counts.get("empty", 0),
        "reference_types": ref_types,
        "ref_details": ref_details,
        "domains": all_domains,
        "errors": errors,
    }


def print_page_report(result: dict, file_handle=None):
    """Print detailed report for a single page."""
    output = []
    output.append("\n" + "=" * 60)
    output.append(f"Article: {result['page_title']}")
    if result.get("topic"):
        output.append(f"Topic: {result['topic']}")
    output.append(f"Total RefIdeas: {result['total_references']}")
    if result.get("errors"):
        output.append(f"ERRORS: {len(result['errors'])}")
        for err in result["errors"]:
            output.append(f"  - {err}")
    output.append("-" * 60)

    for i, ref in enumerate(result.get("ref_details", []), 1):
        ref_text = ref["text"]
        ref_type = ref["type"]
        display_text = ref_text[:100] + "..." if len(ref_text) > 100 else ref_text
        output.append(f"  {i}. [{ref_type}] {display_text}")

    output.append("=" * 60)

    output_str = "\n".join(output)
    print(output_str)
    if file_handle:
        file_handle.write(output_str + "\n")


def print_summary(results: list[dict]):
    """Print aggregate statistics."""
    total_articles = len(results)
    total_refs = sum(r["total_references"] for r in results)

    total_errors = sum(len(r.get("errors", [])) for r in results)

    type_counts = Counter()
    for r in results:
        type_counts.update(r["reference_types"])

    all_domains = []
    for r in results:
        all_domains.extend(r["domains"])
    domain_counts = Counter(all_domains)

    topics = [r["topic"] for r in results if r["topic"]]
    topic_counts = Counter(topics)

    print("\n" + "=" * 60)
    print("REFIDEAS ANALYSIS SUMMARY")
    print("=" * 60)

    print(f"\nTotal articles analyzed: {total_articles}")
    print(f"Total reference entries: {total_refs}")
    if total_articles > 0:
        print(f"Average refs per article: {total_refs / total_articles:.1f}")

    if total_errors > 0:
        print(f"\n*** Total template errors found: {total_errors} ***")

    print("\n--- Reference Type Distribution ---")
    for ref_type, count in type_counts.most_common():
        pct = count / total_refs * 100 if total_refs else 0
        print(f"  {ref_type:25s}: {count:5d} ({pct:5.1f}%)")

    print("\n--- Top 20 Domains (from URLs) ---")
    for domain, count in domain_counts.most_common(20):
        print(f"  {domain:45s}: {count}")

    print("\n--- Top 15 Article Topics ---")
    for topic, count in topic_counts.most_common(15):
        print(f"  {topic:45s}: {count}")

    print("=" * 60)


def main():
    print("Refideas Analyzer v3 - Starting...")

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    OUTPUT_CSV = f"refideas_analysis_{timestamp}.csv"
    OUTPUT_REPORT = f"refideas_report_{timestamp}.txt"
    print(f"Output files: {OUTPUT_CSV}, {OUTPUT_REPORT}")

    print("\n[1/4] Fetching all pages using Template:Refideas...")
    all_pages = get_pages_using_template("Template:Refideas")

    print(f"\n[2/4] Random sampling {SAMPLE_SIZE} pages...")
    if len(all_pages) < SAMPLE_SIZE:
        print(f"Warning: Only {len(all_pages)} pages available, using all")
        sample = all_pages
    else:
        sample = random.sample(all_pages, SAMPLE_SIZE)
    print(f"Sampled pages: {sample[:5]}... (showing first 5)")

    print(f"\n[3/4] Analyzing {len(sample)} pages...")
    results = []
    report_file = open(OUTPUT_REPORT, "w", encoding="utf-8")
    report_file.write("REFIDEAS ANALYSIS - DETAILED PAGE REPORTS\n")
    report_file.write("=" * 60 + "\n")

    for i, page in enumerate(sample):
        if (i + 1) % 10 == 0:
            print(f"  Progress: {i + 1}/{len(sample)}")

        result = analyze_page(page)
        if result:
            results.append(result)
            print_page_report(result, report_file)

        time.sleep(0.3)

    report_file.close()
    print(f"\nReport written to {OUTPUT_REPORT}")

    print(f"\n[4/4] Writing output to {OUTPUT_CSV}...")
    fieldnames = [
        "page_title",
        "topic",
        "total_references",
        "url_count",
        "news_organization_count",
        "academic_journal_count",
        "archive_count",
        "government_count",
        "database_count",
        "social_media_count",
        "encyclopedia_count",
        "book_count",
        "wiki_article_count",
        "primary_source_count",
        "citation_template_count",
        "other_count",
        "empty_count",
    ]

    with open(OUTPUT_CSV, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for r in results:
            row = {k: r.get(k, "") for k in fieldnames}
            writer.writerow(row)

    print(f"CSV written with {len(results)} rows")

    print_summary(results)

    print(f"\nDone! Results saved to {OUTPUT_CSV} and {OUTPUT_REPORT}")


if __name__ == "__main__":
    main()
