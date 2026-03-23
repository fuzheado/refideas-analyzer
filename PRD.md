# Refideas Analyzer - Product Requirements Document

## 1. Overview

**Project Name:** Refideas Analyzer  
**Project Type:** Research Tool / Data Analysis  
**Core Functionality:** Analyzes Wikipedia articles that use Template:Refideas to understand what types of reference sources are suggested for improving articles.  
**Target Users:** Wikipedia editors, researchers, and anyone interested in understanding reference patterns on Wikipedia.

---

## 2. Problem Statement

Template:Refideas is used on approximately 29,000 Wikipedia talk pages to suggest reference sources that could improve articles. However, there is no visibility into:
- What types of articles use this template
- What kinds of references are commonly suggested (URLs, books, academic journals, etc.)
- Which domains/sources are most frequently referenced

This tool provides quantitative insights through random sampling and analysis.

---

## 3. Goals

### Primary Goals
1. **Identify reference types** - Categorize Refideas entries into types (URL, book, academic journal, news organization, archive, etc.)
2. **Extract domain statistics** - Determine which domains/sources are most commonly referenced
3. **Topic classification** - Categorize articles by topic using Wikipedia's Lift Wing API
4. **Error detection** - Identify malformed template usage (e.g., bullet list syntax)

### Secondary Goals
5. **Produce actionable reports** - Generate per-article and aggregate reports
6. **Validate parsing methodology** - Use mwparserfromhell for reliable template parsing
7. **Caching** - Cache page list to avoid repeated API calls
8. **Scalable approach** - Support sampling vs full analysis modes

---

## 4. Functional Requirements

### 4.1 Data Collection
- Fetch list of all pages using Template:Refideas via Wikipedia API (`embeddedin` query)
- Cache page list to JSON file for subsequent runs
- Random sampling from the full list (tested up to 380 pages)
- Fetch page wikitext for each sampled talk page

### 4.2 Template Parsing
- Parse Refideas template content using mwparserfromhell library
- Extract reference parameters (numbered: 1, 2, f1, u1, etc.)
- Handle all 11 template variants/aliases: Refideas, Refidea, RI, Ref ideas, Suggested sources, Suggested refs, Source ideas, Potential sources, Possible sources, Refideas-nonotice, Refsuggestion

### 4.3 Reference Classification
Classify each reference into one of these categories:

| Category | Detection Method |
|----------|-----------------|
| URL | HTTP(S) links |
| Academic Journal | DOI, JSTOR, PubMed, arXiv, Springer, Elsevier, etc. |
| News Organization | nytimes.com, BBC, Reuters, Guardian, etc. |
| Archive | archive.org, web.archive.org, loc.gov |
| Government | .gov, .mil domains |
| Database | IMDb, Discogs, MusicBrainz, Wikidata |
| Social Media | Twitter/X, YouTube, Facebook, Reddit |
| Citation Template | {{cite journal}}, {{cite web}}, etc. |
| Book | ISBN, vol., pp., edition patterns |
| Wiki Article | [[Wiki link]] syntax |
| Primary Source | manuscript, letters, diaries |
| Other | Fallback for unclassified |

### 4.4 Error Detection
Detect template usage errors:
- Bullet/list syntax (`*` or `#` prefixes) instead of proper parameter format

### 4.5 Topic Classification
- Use Wikimedia Lift Wing API (`outlink-topic-model`) to classify article topics
- Remove "Talk:" prefix from page titles before querying API
- Extract primary topic prediction

### 4.6 Output
- **CSV file** - Aggregated statistics per article with timestamp filename
- **Text report** - Detailed per-article reports showing each reference

---

## 5. Technical Architecture

### 5.1 Technology Stack
- **Language:** Python 3.11+
- **Libraries:**
  - `requests` - HTTP API calls
  - `mwparserfromhell` - Wikitext parsing
  - Standard library: `csv`, `json`, `os`, `random`, `re`, `time`, `urllib.parse`, `collections.Counter`, `datetime`

### 5.2 Key API Endpoints
- **Wikipedia API:** `https://en.wikipedia.org/w/api.php`
  - `action=query&list=embeddedin` - Get pages using a template
  - `action=query&prop=revisions` - Get page wikitext
- **Lift Wing API:** `https://api.wikimedia.org/service/lw/inference/v1/models/outlink-topic-model:predict`
  - Topic classification

### 5.3 Configuration
```python
SAMPLE_SIZE = 100          # Number of pages to sample
WIKIPEDIA_API = "https://en.wikipedia.org/w/api.php"
LIFT_WING_API = "https://api.wikimedia.org/service/lw/inference/v1/models/outlink-topic-model:predict"
```

---

## 6. Current Status

### 6.1 Completed Features
- [x] Basic script structure
- [x] API integration for fetching page lists
- [x] Page list caching to JSON file
- [x] mwparserfromhell integration for template parsing
- [x] All 11 template aliases handling
- [x] Reference classification logic (12 categories)
- [x] Domain extraction from URLs
- [x] Topic classification via Lift Wing API
- [x] Error detection for malformed templates
- [x] Rate limiting with retry logic
- [x] Timestamp-based output files (no overwrite)
- [x] CSV and text report output

### 6.2 Tested Sample Sizes
- 10 pages: ✓
- 100 pages: ✓
- 380 pages: ✓

### 6.3 Known Limitations
- Large batches (400+) may hit rate limits and timeout
- Lift Wing API topics not available for all articles
- Some very edge case template formats may not be parsed

---

## 7. Usage Instructions

### 7.1 Setup
```bash
# Create virtual environment
uv venv --python 3.11
source .venv/bin/activate

# Install dependencies
uv pip install requests mwparserfromhell
```

### 7.2 Running
```bash
.venv/bin/python refideas_analyzer.py
```

### 7.3 Configuration
Edit SAMPLE_SIZE at top of script (default: 100)

### 7.4 Output Files
- `refideas_analysis_YYYYMMDD_HHMMSS.csv` - Aggregated statistics
- `refideas_report_YYYYMMDD_HHMMSS.txt` - Detailed per-article reports
- `cache_Template_Refideas.json` - Cached page list (reused on subsequent runs)

---

## 8. Sample Results (380 Pages)

```
Total articles analyzed: 380
Total reference entries: 1395
Average refs per article: 3.7
Template errors found: 54

--- Reference Type Distribution ---
  url                      :   724 ( 51.9%)
  archive                  :   362 ( 25.9%)
  citation_template        :   218 ( 15.6%)
  news_organization        :    25 (  1.8%)
  other                    :    20 (  1.4%)
  book                     :    14 (  1.0%)
  social_media             :    13 (  0.9%)
  wiki_article             :    13 (  0.9%)
  academic_journal         :     5 (  0.4%)

--- Top 10 Domains ---
  www.punknews.org         :    47
  www.allmusic.com         :    28
  thegazette.news          :    20
  articles.mcall.com       :    18
  altpress.com             :    16

--- Top 5 Article Topics ---
  Culture.Media.Media*     :    81
  Culture.Media.Music     :    66
  Culture.Internet_culture :    54
  Culture.Media.Video_games:    44
  Culture.Sports           :    19
```

---

## 9. Future Enhancements

1. **Full dataset processing** - Scale to analyze all 29K pages with proper batching
2. **Historical analysis** - Track how reference patterns change over time
3. **Source quality assessment** - Evaluate reliability of referenced sources
4. **Visualization** - Add charts/graphs for better data presentation
5. **Web interface** - Create a simple web UI for the tool
6. **More error detection** - Find other common template mistakes
7. **Duplicate detection** - Flag repeated URLs across pages

---

## 10. Appendix: Reference Classification Domains

### Academic Journals
jstor.org, pubmed.ncbi.nlm.nih.gov, arxiv.org, doi.org, springer.com, elsevier.com, wiley.com, nature.com, sciencedirect.com, sagepub.com, tandfonline.com, researchgate.net, academia.edu, scholar.google.com, ncbi.nlm.nih.gov, pubmed.gov, ieee.org, acm.org, frontiersin.org, plos.org, mdpi.com, hindawi.com, cambridge.org, oxfordjournals.org, emerald.com, taylorfrancis.com, scielo.org, bmj.com

### News Organizations
nytimes.com, washingtonpost.com, bbc.com, reuters.com, apnews.com, theguardian.com, cnn.com, foxynews.com, npr.org, news.google.com, abcnews.go.com, nbcnews.com, cbsnews.com, msnbc.com, latimes.com, chicagotribune.com, independent.co.uk, telegraph.co.uk, usatoday.com, wsj.com, bloomberg.com, politico.com, huffpost.com, newsweek.com, time.com, theatlantic.com, voanews.com, aljazeera.com, dw.com, france24.com

### Archives
archive.org, web.archive.org, loc.gov, archives.gov, digital.library.upenn.edu, library.of.congress.gov, bl.uk, gallica.bnf.fr, europeana.eu, digitale-sammlungen.de

### Government
.gov, .mil, gov.uk, gc.ca, gov.au, govt.nz, parliament.uk, senate.gov, house.gov, whitehouse.gov

### Databases
imdb.com, discogs.com, musicbrainz.org, wikidata.org, project-gutenberg.org, openlibrary.org, goodreads.com, isbnsearch.org, biblegateway.com, ctan.org, npmjs.com, pypi.org, github.com, sourceforge.net

### Social Media
twitter.com, x.com, youtube.com, facebook.com, instagram.com, reddit.com, tiktok.com, linkedin.com, flickr.com, vimeo.com, soundcloud.com, spotify.com