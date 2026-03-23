# Phase 2 Briefing: Automated Reference Suggestion for Wikipedia

## Context

Phase 1 analyzed Wikipedia's Template:Refideas usage and found it on ~29,000 talk pages with 1,395 reference entries across 380 sampled pages. Key findings:

- **52% URLs, 26% Archives, 16% Citation Templates**
- Top domains: punknews.org (music), allmusic.com, gaming sites
- Top topics: Music, Internet culture, Video games, Sports

**Phase 1 Repository:** https://github.com/fuzheado/refideas-analyzer

---

## Phase 2 Goal

**Automatically suggest reference sources to add to Wikipedia articles**, particularly:

1. **For articles with no Refideas template** - Help editors find useful sources
2. **To supplement existing Refideas entries** - Find additional relevant sources

---

## Target Source: MIT OpenCourseWare

**URL:** https://ocw.mit.edu/

MIT OpenCourseWare provides free course materials from MIT courses, including:
- Lecture notes
- Videos
- Problem sets
- Exams
- Readings

### Licensing Note
MIT OCW currently uses **CC BY-NC-SA** (non-commercial, share-alike).

**Important:** MIT is exploring more permissive licensing options. This should be monitored.

### Related Resources (Potential CC Licensing)
- **HHMI BioInteractive** - Biology resources: https://www.hhmi.org/beautiful-biology/explore-collection
- **Explore Biology** - Biology education: https://explorebiology.org/bio-dictionary and https://explorebiology.org/videos

---

## Potential Approaches

### 1. Topic Matching
- Match Wikipedia article topics to MIT OCW course content
- Example: "Climate Change" article → MIT "Climate Science" course materials

### 2. Gap Analysis
- Find Wikipedia articles with few/no references
- Suggest MIT OCW materials as starting points

### 3. Reference Type Analysis
- Phase 1 found 52% URLs, 26% archives
- Could MIT OCW content fit these categories?

---

## Technical Considerations

### Challenges
- **Relevance matching** - MIT content ≠ Wikipedia article topic
- **Scale** - 29K+ pages need automation
- **Licensing** - CC BY-NC-SA has restrictions
- **Quality scoring** - How to rank suggestions?

### Tools Available
- Wikipedia API for article data
- mwparserfromhell for parsing (learned in Phase 1)
- Lift Wing API for topic classification

---

## Questions to Explore

1. How might we match Wikipedia topics to MIT OCW courses?
2. Should we target all articles or a specific subset (e.g., STEM topics)?
3. How do we handle licensing appropriately?
4. What format should suggestions take (automated Refideas entries, edit suggestions)?

---

*Briefing prepared from Phase 1 learnings*
