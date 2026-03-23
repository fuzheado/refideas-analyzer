# Phase 1 Summary: Refideas Analyzer

**Date:** March 23, 2026  
**Status:** Complete  
**Repository:** https://github.com/fuzheado/refideas-analyzer

---

## What is Template:Refideas?

**[Template:Refideas](https://en.wikipedia.org/wiki/Template:Refideas)** is a Wikipedia template placed on article **talk pages** (discussion pages associated with articles) to suggest reference sources that editors could use to improve the article.

When an editor adds `{{Refideas}}` to a talk page, they list:
- URLs to useful articles or websites
- Links to archived copies of lost content
- Book references
- Academic papers
- Citation templates
- And more

The template renders these suggestions in a formatted box to help coordinate research efforts. It is used on approximately **29,000 Wikipedia talk pages** across all topics—from music and video games to sports, biography, and science.

### Example Usage

```wiki
{{Refideas
|1=https://www.example.com/article News article
|2=https://archive.org/details/public-domain-book Public domain book
}}
```

---

## Executive Summary

Built a Python tool to analyze Wikipedia's Template:Refideas usage (~29K pages) through random sampling. Analyzed 380 pages, finding 1,395 reference entries with 52% URLs, 26% archives, and 16% citation templates.

## What We Built

### Core Tool: refideas_analyzer.py
- Fetches random sample of talk pages using Refideas template
- Parses template content using mwparserfromhell
- Classifies references into 12 categories
- Uses Lift Wing API for article topic classification
- Generates CSV and text reports

### Key Features
- **Caching:** Page list cached to JSON (~5 min fetch, instant reload)
- **Error Detection:** Identifies malformed template usage (bullet syntax)
- **Rate Limiting:** Handles Wikipedia API throttling with retry logic
- **Timestamped Output:** No overwrite of previous results

## Key Findings

### Reference Type Distribution (380 pages)
| Type | % |
|------|---|
| URL | 52% |
| Archive | 26% |
| Citation Template | 16% |
| News Organization | 2% |
| Other | 4% |

### Top 20 Domains
| Domain | Count | Description |
|--------|-------|-------------|
| punknews.org | 47 | Music/punk rock news |
| allmusic.com | 28 | Music reviews |
| thegazette.news | 20 | Newspaper |
| articles.mcall.com | 18 | Allentown Morning Call |
| altpress.com | 16 | Alternative press |
| mmegi.bw | 14 | Botswana newspaper |
| mtv.com | 11 | Music/entertainment |
| books.google.co.uk | 10 | Google Books UK |
| polygon.com | 9 | Gaming news |
| sundaystandard.info | 9 | Botswana newspaper |
| ign.com | 8 | Gaming |
| sportskeeda.com | 8 | Sports |
| exclaim.ca | 7 | Canadian music |
| timeextension.com | 7 | Retro gaming |
| laut.de | 7 | German music |
| ftbl.com.au | 7 | Australian football |
| snl24.com | 7 | News |
| newspapers.com | 6 | Newspaper archives |
| gamespot.com | 6 | Gaming |
| kotaku.com | 6 | Gaming |

### Top 20 Article Topics
| Topic | Count |
|-------|-------|
| Culture.Media.Media* | 81 |
| Culture.Media.Music | 66 |
| Culture.Internet_culture | 54 |
| Culture.Media.Video_Games | 44 |
| Culture.Sports | 19 |
| Culture.Biography.Biography* | 18 |
| Culture.Literature | 13 |
| STEM.STEM* | 9 |
| Geography.Regions.Americas.North_America | 8 |
| Culture.Visual_arts.Comics_and_Anime | 7 |
| Culture.Visual_arts.Visual_arts* | 5 |
| Geography.Regions.Europe.Europe* | 5 |
| Geography.Regions.Asia.East_Asia | 5 |
| Geography.Regions.Asia.Southeast_Asia | 4 |
| Geography.Regions.Oceania | 4 |
| History_and_Society.Politics_and_government | 3 |
| Culture.Media.Television | 3 |
| STEM.Biology | 3 |
| Geography.Regions.Asia.West_Asia | 2 |
| Culture.Philosophy_and_religion | 2 |

### Template Errors Found
54 instances of bullet list syntax (`*`) instead of proper parameters

## Technical Decisions

### Why mwparserfromhell?
- Regex parsing failed on nested templates
- User recommended mwparserfromhell - essential for reliable parsing

### Template Aliases
Found 11 aliases via Special:WhatLinksHere:
- Refideas, Refidea, RI, Ref ideas, Suggested sources, Suggested refs, Source ideas, Potential sources, Possible sources, Refideas-nonotice, Refsuggestion

### Parameter Formats
Users enter references in many ways:
- Numbered: `|1=`, `|2=`
- URLs directly
- Citation templates: `{{cite journal}}`
- Bullet syntax: `|* https://...` (incorrect)

### API Rate Limiting
- Sample size 100-380 works reliably
- 400+ may timeout
- Added 0.5s delays and retry logic

## Files Delivered
- `refideas_analyzer.py` - Main script
- `README.md` - Documentation
- `PRD.md` - Product Requirements
- `SKILLS.md` - Technical learnings
- `requirements.txt` - Dependencies

## Known Limitations
- Some edge-case template formats not parsed
- Lift Wing topics not available for all articles
- 400+ sample sizes hit rate limits

## Phase 2 Ideas

### Automated Reference Suggestion
**Goal:** Automatically suggest Refideas entries for pages that don't have them, or supplement existing entries

**Potential Sources to Explore:**
- [MIT OpenCourseWare](https://ocw.mit.edu/) - Free course materials
- [HHMI BioInteractive](https://www.hhmi.org/beautiful-biology/explore-collection) - Biology resources
- [Explore Biology](https://explorebiology.org/) - Biology education materials
- Internet Archive collections
- Academic databases

**Note on Licensing:**
While MIT OCW currently uses CC BY-NC-SA, MIT is exploring more permissive licensing options. Similarly, HHMI BioInteractive and Explore Biology resources may be coming under MIT OCW's umbrella with potentially loosened licenses. This is worth monitoring for future reference suggestions.

**Approach Ideas:**
1. Match article topics to MIT OCW course materials
2. Find gaps: articles with few references → suggest sources
3. Quality scoring: how well does MIT content cover the topic?

**Challenges:**
- Relevance matching required (MIT content ≠ Wikipedia article topic)
- Scale: 29K pages need automation
- Licensing considerations for different source types

## Lessons Learned

1. **mwparserfromhell** - Essential for wikitext parsing
2. **Special:WhatLinksHere** - Find all template aliases
3. **API Caching** - Saves significant time
4. **Rate Limiting** - Always add delays and retries
5. **Sampling First** - Validate methodology before full scale

## How to Run

```bash
# Setup
uv venv --python 3.11
source .venv/bin/activate
pip install -r requirements.txt

# Run
python refideas_analyzer.py  # Edit SAMPLE_SIZE as needed
```

---

*Generated from Phase 1 collaboration using OpenCode + MiniMax M2.5 Free*
