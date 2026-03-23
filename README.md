# Refideas Analyzer

A Python tool for analyzing Wikipedia articles that use the Refideas template to understand what types of reference sources are suggested for improving articles.

## Overview

Refideas Analyzer fetches a random sample of Wikipedia talk pages that use Template:Refideas (and its 11 aliases), extracts the reference suggestions, classifies them by type (URL, archive, citation template, news, etc.), and produces detailed reports.

**Results from 380-page sample:**
- 1,395 total reference entries analyzed
- Average of 3.7 references per article
- 51.9% URLs, 25.9% Archives, 15.6% Citation Templates

## Installation

```bash
# Create virtual environment
uv venv --python 3.11
source .venv/bin/activate

# Install dependencies
uv pip install requests mwparserfromhell
```

## Usage

```bash
# Run with default sample size (100 pages)
.venv/bin/python refideas_analyzer.py
```

### Configuration

Edit `SAMPLE_SIZE` in `refideas_analyzer.py` to change sample size:

```python
SAMPLE_SIZE = 100  # Options: 10, 100, 380+ (tested)
```

## Output Files

The script generates timestamped output files (no overwrite):
- `refideas_analysis_YYYYMMDD_HHMMSS.csv` - Aggregated statistics
- `refideas_report_YYYYMMDD_HHMMSS.txt` - Detailed per-article reports
- `cache_Template_Refideas.json` - Cached page list (~28K pages)

## Features

- **Template Parsing**: Uses mwparserfromhell for reliable wikitext parsing
- **Multiple Aliases**: Handles all 11 template variants (Refideas, RI, Suggested sources, etc.)
- **Reference Classification**: 12 categories (URL, Archive, Citation Template, News, Book, Academic Journal, etc.)
- **Topic Classification**: Uses Lift Wing API for article topics
- **Error Detection**: Identifies malformed template usage (bullet list syntax)
- **Caching**: Page list cached to avoid repeated API calls

## Reference Types Detected

| Type | Detection Method |
|------|-----------------|
| URL | HTTP(S) links |
| Archive | archive.org, web.archive.org |
| Citation Template | {{cite journal}}, {{cite web}} |
| News Organization | nytimes.com, BBC, Reuters, etc. |
| Academic Journal | DOI, JSTOR, PubMed, arXiv |
| Book | ISBN, vol., pp. patterns |
| Social Media | YouTube, Twitter, Facebook |
| Wiki Article | [[Wiki link]] syntax |

## Sample Results

```
Total articles analyzed: 380
Total reference entries: 1,395
Average refs per article: 3.7
Template errors found: 54

--- Reference Type Distribution ---
  url                   :   724 ( 51.9%)
  archive               :   362 ( 25.9%)
  citation_template    :   218 ( 15.6%)
  news_organization   :    25 (  1.8%)

--- Top 5 Domains ---
  punknews.org         :    47
  allmusic.com         :    28
  thegazette.news     :    20
  articles.mcall.com  :    18
  altpress.com         :    16

--- Top 5 Topics ---
  Culture.Media.Media*        :    81
  Culture.Media.Music         :    66
  Culture.Internet_culture   :    54
  Culture.Media.Video_games  :    44
  Culture.Sports              :    19
```

## Files

- `refideas_analyzer.py` - Main analysis script
- `PRD.md` - Product Requirements Document
- `SKILLS.md` - Technical skills and lessons learned
- `README.md` - This file

## Requirements

- Python 3.11+
- requests
- mwparserfromhell

## License

MIT License

## Acknowledgments

- [mwparserfromhell](https://github.com/earwig/mwparserfromhell) - Excellent wikitext parsing
- [Wikipedia API](https://www.mediawiki.org/wiki/API:Main_page) - Access to Wikipedia data
- [Lift Wing API](https://api.wikimedia.org/) - Article topic classification