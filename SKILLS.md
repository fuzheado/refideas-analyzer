# Skills & Lessons Learned

## Technical Skills Discovered/Gained

### 1. mwparserfromhell
**What:** A Python library for parsing MediaWiki wikitext  
**URL:** https://github.com/earwig/mwparserfromhell  
**Why it's valuable:** 
- Wikitext has complex nested structure (templates, links, formatting)
- Regex parsing is error-prone and brittle
- mwparserfromhell handles nested templates, template parameters, and preserves structure
- Future Wikipedia scripting projects should use this as the default approach

**Install:** `pip install mwparserfromhell`

### 2. Wikipedia API Rate Limiting
**Key learnings:**
- Wikipedia enforces strict rate limits (429 errors)
- `embeddedin` query gets ALL pages using a template (very useful)
- Always implement retry logic with exponential backoff
- Add delays between API calls (0.5-1 second minimum)
- Monitor `Retry-After` header for wait times
- Batch size matters: ~100 pages works reliably, 400+ may timeout

### 3. Template Variants Handling
Refideas template has multiple names/aliases:
- `{{Refideas}}`
- `{{Refidea}}`  
- `{{RI}}`
- `{{Ref ideas}}`
- `{{Suggested sources}}`
- `{{Suggested refs}}`
- `{{Source ideas}}`
- `{{Potential sources}}`
- `{{Possible sources}}`
- `{{Refideas-nonotice}}`
- `{{Refsuggestion}}`

**Best practice:** Always use Special:WhatLinksHere to find ALL template aliases

### 4. Lift Wing API for Topic Classification
**What:** Wikimedia's machine learning API for article classification  
**Endpoint:** `https://api.wikimedia.org/service/lw/inference/v1/models/outlink-topic-model:predict`  
**Use case:** Classify articles by topic (Culture, Geography, STEM, etc.)  
**Note:** Works on article titles, not talk pages - strip "Talk:" prefix

### 5. Template Parameter Numbering
The Refideas template uses:
- Numbered parameters: `|1=`, `|2=`, etc.
- Free content: `|f1=`, `|f2=` (freely licensed content)
- Used free content: `|u1=`, `|u2=` (already in article)

Always check for all parameter types when parsing.

### 6. Caching API Results
**What:** Cache expensive API calls to avoid repeated fetches  
**Why valuable:**
- Fetching 28K+ page list takes ~5 minutes
- Caching saves time on subsequent runs
- JSON file storage is simple and effective

**Implementation:**
```python
cache_file = "cache_Template_Refideas.json"
if os.path.exists(cache_file):
    with open(cache_file, 'r') as f:
        return json.load(f)
# ... fetch from API ...
with open(cache_file, 'w') as f:
    json.dump(all_pages, f)
```

### 7. Error Detection/Linting
**What:** Detect malformed template usage automatically  
**Examples found:**
- Bullet list syntax (`*` or `#` prefixes) instead of proper parameters
- This indicates user error in template usage

**Why valuable:** Helps identify pages that need manual cleanup

### 8. Timestamped Output Files
**What:** Generate unique filenames with timestamps  
**Why valuable:**
- Prevents overwriting previous results
- Makes it easy to compare runs
- Format: `refideas_analysis_20260323_022530.csv`

---

## Common Wikipedia Template Patterns

```python
# Always look for these when parsing templates:
templates = parsed.filter_templates()

for template in templates:
    name = template.name.strip().lower()  # Normalize
    for param in template.params:
        param_name = param.name.strip()
        param_value = param.value.strip()
```

---

## Useful Wikipedia API Queries

| Goal | API Call |
|------|----------|
| Get pages using template | `action=query&list=embeddedin&eititle=Template:Name` |
| Get page wikitext | `action=query&prop=revisions&rvprop=content` |
| Search pages | `action=query&list=search&srsearch=query` |
| Get page categories | `action=query&prop=categories` |

---

## Finding All Template Aliases/Redirects

**What:** Use `Special:WhatLinksHere` to find all templates that redirect to a given template  
**URL:** `https://en.wikipedia.org/wiki/Special:WhatLinksHere?target=Template%3ARefideas&namespace=&hidetrans=1&hidelinks=1&limit=500`

**Why it's valuable:**
- Templates often have multiple names/aliases (e.g., "Refideas", "RI", "Suggested sources")
- Missing these means you'll miss pages that use those variants
- Always check this page first when analyzing template usage

**Common Refideas aliases found:**
```
refideas, refidea, ri, ref ideas, refideas-nonotice, refsuggestion,
suggested sources, suggested refs, source ideas, potential sources, possible sources
```

---

## Debugging Tips

1. **Fetch raw wikitext first** - Use API to see actual structure
2. **Print template contents** - See exactly what mwparserfromhell returns
3. **Check parameter names** - They may be numbered or named
4. **Handle edge cases** - Templates can have nested templates inside
5. **Test with curl first** - Verify API responses before writing Python code
6. **Check for template aliases** - Use Special:WhatLinksHere

---

## Tested Sample Sizes

| Size | Status | Notes |
|------|--------|-------|
| 10 pages | ✓ | Works reliably |
| 100 pages | ✓ | Works reliably |
| 380 pages | ✓ | Completed successfully |
| 400+ pages | ⚠️ | May hit rate limits |

---

## Future Project Ideas Using These Skills

1. **Citation audit tool** - Analyze what citations are missing in articles
2. **Template usage analyzer** - See how any Wikipedia template is used
3. **Article quality predictor** - Combine Lift Wing with other signals
4. **Reference validator** - Check if referenced URLs still work
5. **Template error reporter** - Automatically find and report malformed template usage