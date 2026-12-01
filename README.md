# EDXSO — LinkedIn School Influencer Discovery (Assignment 4)

**A deployable, compliant AI-ranking MVP.** This prototype accepts a phrase such as `K12 B2B Sales`, processes five recent posts from an **explicitly supplied** dataset, deduplicates all commenter profiles across those posts, classifies their school-ecosystem relevance using **real semantic embeddings**, provides human-readable ranking reasons, and exports traceable results.

> **Critical scope / honesty:** This does **not** fetch LinkedIn posts or commenters from LinkedIn, automatically or otherwise. The demo data are entirely synthetic placeholders (`example.org`) and do not correspond to real people, profiles or posts. Uploaded authorized records are *supplied by the reviewer*; the app never claims independent source verification. These limitations are intentional and must be disclosed to EDXSO.

## Why supplied data?

The assignment explicitly permits a clearly identified test dataset when legally authorized LinkedIn search/comment access is unavailable. LinkedIn access is subject to approval and permissions. We neither evade login/CAPTCHA/rate limits nor simulate real LinkedIn discovery as live collection.

## Technology stack

- Python 3.11+ / Streamlit / pandas / NumPy
- [FastEmbed](https://github.com/qdrant/fastembed), using `BAAI/bge-small-en-v1.5` CPU ONNX semantic embeddings
- No API key or paid model required for the built-in demo
- JSON/CSV authorized data import and export; no database in this MVP

## Quick start

```bash
python -m venv .venv
# Windows PowerShell:
.\.venv\Scripts\Activate.ps1
# Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the generated local URL. The first ranking call downloads the BGE model. Input `K12 B2B Sales`, leave mode on **Clearly labeled synthetic test dataset**, then inspect:

1. Five recent matching synthetic posts (URLs, dates, authors, snippets)
2. Each post's supplied commenter links
3. Deduplicated ranking of unique commenter entries
4. Supplied role, organization, location and school-context evidence
5. Ranking explanations and per-post comment traceability
6. CSV/JSON evidence exports

### Test without model download

```bash
pip install -r requirements-dev.txt
pytest -q
```

The unit tests inject a deterministic test embedding stub. They check the ingestion and ranking mathematics. **This is not the same as a live test of the FastEmbed model or Streamlit deployment.**

## Input datasets

### JSON

```json
{
  "source_mode": "user_supplied_authorized",
  "posts": [{
    "post_url": "https://www.linkedin.com/posts/authorized-example",
    "author": "Name supplied by authorized source",
    "date": "2026-11-30",
    "snippet": "K12 B2B Sales discussion",
    "comments": [{
      "name": "Name supplied by authorized source",
      "profile_url": "https://www.linkedin.com/in/authorized-example/",
      "role": "School consultant",
      "organization": "Organization supplied by source",
      "location": "Location supplied by source",
      "profile_summary": "Text supplied lawfully by the evaluator",
      "comment": "Comment supplied lawfully by the evaluator"
    }]
  }]
}
```

**Important:** The JSON above only explains a schema; the URLs and people are illustrative, not claims that those posts exist. Do not submit an example as real source evidence. A real evaluation requires the full five posts and their complete commenter sets obtained lawfully.

### CSV

One row per commenter per post, including these required columns:

`post_url,author,date,snippet,name,profile_url`

Optional columns:

`role,organization,location,profile_summary,comment`

The CSV importer always labels these records `user_supplied_authorized`. The UI asks the uploader to confirm that the data is lawfully obtained and authorized for processing. CSV may repeat post metadata on each commenter row. For posts with **zero comments**, prefer JSON; a CSV row always represents a commenter.

### Processing rules

- Search phrase is matched in the *supplied post snippet* (case-insensitive, normalized spaces).
- Select up to five latest matching posts by supplied `date`. The app warns if there are fewer than five.
- Preserve every submitted comment under a selected post. Deduplicate profiles by normalized URL (tracking parameters and fragments removed).
- Do not invent missing professional details. Where supplied metadata conflicts, show a conflict flag rather than silently changing the person's role.
- Keep all post URLs and supplied comment snippets for evidence traceability.
- Only safe HTTP(S) URLs are accepted as profile/post links. LinkedIn scraping is not implemented.

## AI relevance model

All ranking weights are **design decisions**, not probabilities or formal employment qualifications.

| Feature | Points | Evidence source |
|---|---:|---|
| Semantic embedding cosine similarity (clipped to 0–1) | 75 | Model applied to provided role/org/summary/comments compared with school-network target text and search phrase |
| Explicit school-role/education indicator | 20 | Rule-derived from **supplied** role/org/summary, no inferred identity |
| Cross-post engagement coverage | 5 | Number of selected posts with comments by that profile |

Scoring is deterministic given the model version and supplied input; ranks are sorted highest first. Similarities are not calibrated probabilities. Descriptions show source-evidence only and disclose possible conflicts. Before business use, the rubric should be evaluated using a human-labeled validation set and revised based on precision/recall and false positives.

## Evaluation acceptance matrix

| Assignment requirement | This MVP |
|---|---|
| Search phrase through UI | ✅ Implemented |
| Five recent relevant **LinkedIn** posts fetched automatically | ❌ No authorized LinkedIn search provider; uses supplied/test posts |
| Five matching supplied posts and all supplied commenter links | ✅ Implemented for complete input |
| Deduplication and post provenance | ✅ Implemented |
| Name, profile URL, role, organization, location where available | ✅ Supplied fields; no guessing |
| School-ecosystem signals | ✅ Supplied-field indicators + embedding similarity |
| AI-based relevance and explanations | ✅ BGE semantic embeddings; explicit heuristic |
| Results CSV/JSON with post traceability | ✅ Implemented |
| No fabricated real people | ✅ Synthetic examples clearly labeled; no live profile claims |
| Running public app | ⏳ Requires deployment by the user |
| 5–10 minute recorded demo | ⏳ Record after deployment |
| Verified real LinkedIn data accuracy | ❌ Not possible from this package without authorized access |

## Privacy and security

The app performs no HTTP fetches for LinkedIn, no LinkedIn login and no outreach. User uploads are processed in Streamlit memory without intentional application-side persistence; hosting provider platform logs and session behavior may still apply. Supply only data you have a right to handle; minimize storage and remove unnecessary personal data. The test fixture contains no genuine identifiable profiles.

## Project layout

```text
app.py                      Streamlit web UI
src/pipeline.py             Input validation, five-post selection, deduplication, traceability
src/ranking.py              FastEmbed and evidence-based semantic ranking
scripts/make_fixture.py     Generates synthetic demo data
 data/synthetic_fixture.json (output of script)
 tests/test_pipeline.py     Automated unit/integration-style pipeline tests
DEPLOYMENT.md               Streamlit deployment guide
requirements.txt            Runtime dependencies
```

## Next recommended work

1. Deploy to Streamlit Cloud and verify model loading, not just page startup.
2. Record a 5–10 minute honest demonstration including limitations.
3. Obtain a lawful source of five real posts and their complete commenter data, if EDXSO can provide it; otherwise show the synthetic test dataset and the upload workflow as permitted by the assignment.
4. Validate ranking quality against expert judgments (e.g., precision@5 and false positive analysis).
5. Add controlled authentication and audit retention if actual personal data is processed in production.
