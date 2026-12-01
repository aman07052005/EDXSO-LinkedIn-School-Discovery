# EDXSO AI Engineer Intern — Assignment 4
## Technical Note: School Network Discovery and Semantic Commenter Ranking

**Project:** LinkedIn School Influencer Discovery Tool — compliant supplied-data MVP  
**Live demonstration:** https://edxso-school-discovery.streamlit.app/  
**Source repository:** https://github.com/aman07052005/EDXSO-LinkedIn-School-Discovery  
**Date:** 1 December 2026

### 1. Purpose and implemented scope

This prototype helps a reviewer examine which commenters on school-sector posts may be professionally relevant to a phrase such as `K12 B2B Sales`. It accepts a phrase and an expressly supplied dataset, selects up to five of the most recent matching posts, consolidates commenter records across those posts, generates a relevance ranking using semantic embeddings and supplied professional context, explains the ranking, and exports source-linked results.

**Scope disclosure:** The MVP **does not search LinkedIn, fetch posts or comments from LinkedIn, verify LinkedIn profiles, or enrich profiles from the live web**. The built-in demo and independent upload-test datasets are **entirely synthetic** and use `example.org` placeholder links. They do not depict real people or real engagement. A reviewer may also upload a lawfully obtained dataset, whose authenticity and completeness the application cannot independently establish. This implementation demonstrates the processing and ranking workflow, not live collection or verified real-world discovery.

### 2. Architecture and components

| Component | Implementation | Responsibility |
|---|---|---|
| User interface | Python / Streamlit (`app.py`) | Phrase input, source selection, uploads, preview, ranking, explanation and downloads |
| Ingestion and validation | `src/pipeline.py` | JSON/CSV parsing, input validation, duplicate-post handling and source labeling |
| Post selection | `src/pipeline.py` | Case-insensitive phrase matching against *supplied post snippets*, sorted by date, limited to five |
| Commenter consolidation | `src/pipeline.py` | Normalizes profile URLs, groups commenters, retains linked post URLs and comments, flags conflicting metadata |
| AI semantics and scoring | `src/ranking.py` | BGE text embeddings, cosine similarity and bounded evidence-weighted ranking |
| Test fixture | `data/synthetic_fixture.json` | Clearly fictional default example with five posts |
| Tests | `tests/test_pipeline.py` | Validates parsing, filtering, deduplication, provenance, errors and scoring with deterministic embedding stubs |

The Streamlit application is hosted on Streamlit Community Cloud. The embedding model is loaded using FastEmbed/ONNX on CPU, and cached as a Streamlit resource during the server process. No paid AI API key is required for the synthetic demo.

### 3. Inputs and processing pipeline

**Input modes:** (a) clearly labeled bundled synthetic fixture; (b) uploaded JSON or CSV that the uploader is authorized to process, including an explicitly labeled synthetic JSON test file. An authorization confirmation checkbox is required for uploads. The app does not independently verify uploader authorization.

A JSON document contains `source_mode` (`synthetic_test` or `user_supplied_authorized`) and a `posts` array. Each post requires `post_url`, `author`, `date`, and `snippet`, and may contain a `comments` array. Each comment record requires `name` and `profile_url`, with optional `role`, `organization`, `location`, `profile_summary`, and `comment`.

CSV is supported with one comment per row; required columns are `post_url,author,date,snippet,name,profile_url`. The CSV parser labels the source as `user_supplied_authorized`; for **synthetic upload demonstrations, use an explicitly labeled JSON file** so the output retains the correct synthetic provenance. JSON also supports posts with zero commenters.

The processing steps are:

1. Validate schema and required fields, dates, and HTTP(S) URLs; reject credential-containing URLs, malformed inputs, conflicting post metadata, and oversized datasets.
2. Normalize phrase spacing and case, then match against supplied **post snippets**. Sort matched posts by supplied dates and select at most the latest five. Fewer than five matches generate a visible warning; zero matches never trigger fabricated results.
3. Consolidate commenters using normalized profile URLs, stripping query strings, fragments and trailing slash differences. Keep all selected post URLs and comment snippets for traceability. Flag conflicting supplied professional metadata rather than silently choosing a replacement value.
4. Embed the target school-ecosystem description and each person's supplied role, organization, profile summary and comments.
5. Score and rank the deduplicated commenters; display their supplied professional details, ranking reasons and post-level evidence.
6. Export the ranked list as CSV and a richer JSON payload including provenance, selected posts, evidence, model label, and explicit disclosure.

**Completeness qualification:** The application preserves the commenter records that are *supplied*. It cannot determine whether every commenter on a real LinkedIn post has been included in the uploaded data.

### 4. Semantic ranking methodology

**Model:** `BAAI/bge-small-en-v1.5`, run locally through `fastembed.TextEmbedding` and ONNX Runtime on CPU. The first app run may download model assets. If model initialization fails, the app reports an error rather than silently replacing semantic ranking with a keyword-only scorer.

For each person, the system computes cosine similarity between a target description of K-12 school leadership, ownership, consultants, founders, networks and education partnerships (augmented by the search phrase) and the person's supplied professional context. The similarity is clipped to `[0, 1]` for use in a transparent heuristic formula:

`Relevance score = 75 × semantic similarity + 20 × role indicator + 5 × cross-post engagement`

- **Semantic similarity (0–75 points):** BGE embedding cosine similarity of supplied professional and comment text to the target context.
- **Role indicator (0–20 points):** documented regex-derived school leadership, trustee/owner, consulting, school-network or broader education terms in *supplied* fields; indicator values are 0, 0.5, or 1.
- **Engagement (0–5 points):** number of distinct selected posts on which the commenter appears divided by selected post count, capped at one.

Scores are sorted descending and tied by name. Explanations describe the similarity and recognized supplied role signals and state how many selected posts contain comments from the person. **A score is neither a probability of influence nor a verified identity, professional qualification, outreach recommendation or calibrated prediction.** The supplied data may be incorrect, incomplete or out of date.

### 5. Demonstration results and verification

The following are *synthetic demonstration results*, not LinkedIn discoveries:

| Scenario | Selected posts | Supplied comment records | Unique commenter profiles | Evidence |
|---|---:|---:|---:|---|
| Built-in `K12 B2B Sales` fixture | 5 | 21 | 10 | Local and hosted ranking screenshots; hosted CSV and JSON outputs inspected |
| Independent synthetic JSON upload | 5 | 11 | 7 | Hosted upload, ranking, source-label and post-to-commenter evidence shown in screenshots |

For the built-in fixture, the top displayed role was **Education Entrepreneur** (heuristic score **80.8/100**). For the separate uploaded synthetic fixture, the top displayed role was **School Trustee** (**76.9/100**). Scores pertain only to these fabricated examples and must not be described as real persons' influence scores.

The project previously passed **16 automated tests** in the user's local environment. These include ingestion and ranking logic using a deterministic embedding stub; they **do not constitute a benchmark of embedding-model retrieval quality**, and do not verify live LinkedIn data. Hosted browser tests showed successful model-assisted ranking, public incognito access, default CSV/JSON downloads and independent synthetic JSON upload. A human-labeled relevance benchmark has **not yet been completed**.

### 6. Responsible data access, security and limitations

- No automated LinkedIn login, scraping, bypass of CAPTCHAs/rate limits, restricted API calls, or automated outreach is implemented.
- The public demo contains fictional names and reserved-example URLs. The application cannot certify the source, consent or correctness of externally uploaded records.
- Uploaded content is handled in the active Streamlit application/session and is not intentionally stored by application code; platform and session logging/privacy behavior must still be considered before handling real personal information.
- Profile URLs are normalized for deduplication. A future production implementation should review URL canonicalization carefully against the actual authorized data provider's identity scheme.
- The current implementation matches the phrase in the **supplied snippet**, not the full text or live search index of LinkedIn.
- No external ground-truth evaluation of ranking precision, recall, bias, or false positives has been performed.
- A production version processing actual personal information would need documented data provenance, access controls, retention policy, source-permission validation, and meaningful human review.

### 7. Reproduction, delivery and future extensions

**Local run:** Install `requirements.txt` in Python 3.11/3.12 or a compatible interpreter, then run `streamlit run app.py`. Use `K12 B2B Sales` in built-in synthetic mode. For tests, install `requirements-dev.txt` and run `pytest -q`. More detailed setup is in `README.md` and `DEPLOYMENT.md`.

**Delivery:** The live app and source are linked above. The accompanying 5–10-minute video walks through both synthetic input modes, source evidence, semantic explanations, CSV/JSON exports and explicit data-access limitations.

**Future work:** With formally authorized LinkedIn/platform or approved provider access, implement a permission-compliant post/comment ingestion adapter; evaluate rankings against an expert-labeled dataset (e.g. Precision@5 and manual false-positive review); add role provenance/verification, reliable metadata refresh, and secure multi-user processing as needed.

**Submission statement:** This is a working deployed MVP for *compliant supplied-data processing and AI relevance ranking*. It is **not** presented as an implementation of live LinkedIn post/comment discovery.
