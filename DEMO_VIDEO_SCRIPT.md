# EDXSO Assignment 4 — 5–10 Minute Demonstration Plan

**Suggested duration:** 7–8 minutes (record after opening the public app).  
**App:** https://edxso-school-discovery.streamlit.app/  
**Repository:** https://github.com/aman07052005/EDXSO-LinkedIn-School-Discovery

## Before recording

- Open the public app in an **incognito** browser tab, and ensure the default ranking has loaded.
- Have the independent synthetic JSON test file available: `EDXSO_Assignment4_Independent_Upload_Test.json`.
- Confirm you can download the CSV and JSON exports and open them locally.
- Keep browser zoom readable. Avoid showing personal accounts, notifications, keys or private information.
- Do not describe the demo examples as real LinkedIn posts or people.

## Spoken walkthrough

### 0:00–0:45 — Introduction and precise scope

“Hello, this is my EDXSO AI Engineer Intern Assignment 4, School Network Discovery. The goal is to identify and rank school-ecosystem professionals who have commented on relevant posts. This deployed MVP demonstrates the processing and AI-ranking workflow with explicitly supplied data. The built-in and test datasets are entirely synthetic. The application does not fetch LinkedIn posts or comments directly, because it does not use an authorized LinkedIn data integration.”

**Show:** Live URL, app title, yellow data-access disclosure.

### 0:45–1:45 — Search phrase and five supplied posts

“The user enters a phrase, for example K12 B2B Sales. The app filters the supplied post snippets, orders matches by their provided dates and selects up to the five most recent matches.”

**Show:** Search input, five supplied/matched posts, 21 comment rows, 10 unique commenters. Expand **Inspect all five posts and provenance** and briefly point to date, author, URL, snippet and comment count.

“Note that these links are `example.org` placeholders, not real LinkedIn post URLs.”

### 1:45–3:05 — Deduplication and evidence

“The same person may comment on several posts. We normalize supplied profile URLs to group those records while retaining links to each source post and the corresponding comment evidence. For the initial synthetic fixture, 21 comment rows reduce to 10 unique profiles.”

**Show:** Ranked table, choose the first commenter, and scroll to the **Post-to-commenter evidence** table. Point to three post URLs for the top example.

### 3:05–4:15 — Explain the AI ranking

“Each person is compared semantically to a K12 school-network target description using `BAAI/bge-small-en-v1.5` embeddings through FastEmbed. The transparent relevance score is weighted: 75% semantic similarity, 20% supplied role evidence and 5% cross-post engagement. This is a heuristic ranking, not a probability or independent verification of a person's role.”

**Show:** Relevance scores, semantic similarity, role/organization/location, individual explanation, then expand **Ranking methodology and evaluation limitations**.

### 4:15–5:30 — Independent uploaded synthetic dataset

“Next I’ll show that the processing is not hard-coded to the built-in fixture. Here is a separate, clearly labeled synthetic JSON dataset with five posts and comments.”

**Show:** Sidebar **Upload authorized dataset**; upload the independent test JSON and tick the authorization checkbox. Explicitly point to the blue banner identifying synthetic test data.

“Now the app has selected five matching supplied posts, processed 11 comments and deduplicated them to seven unique commenters. The names and ranking changed, while post-to-commenter traceability remains intact.”

**Show:** Five / 11 / seven counters, ranked list (Test Trustee Two, Test Founder Four, etc.), and linked comment evidence. Do not imply this tests collection from LinkedIn.

### 5:30–6:30 — Exports

“The system exports the ranking to CSV for tabular review, and JSON for richer evidence. JSON retains the selected posts, model label, source disclosure, ranking metrics and each person's linked comments.”

**Show:** Click **Download CSV** and **Download JSON**; open the downloads or inspect the JSON. Show the `source_mode` indicating the synthetic test.

### 6:30–7:30 — Engineering, tests and limitations

“The codebase separates Streamlit UI, validated ingestion and deduplication, and semantic scoring. The automated tests previously passed all 16 checks, including input validation and provenance consistency. Tests use a deterministic embedding stub; the browser demonstration verifies actual model inference on the hosted app.”

**Show:** GitHub repository structure: `app.py`, `src/pipeline.py`, `src/ranking.py`, `tests/test_pipeline.py`, `README.md`, `TECHNICAL_NOTE.md`.

“Limitations: I have not connected an approved live LinkedIn data source, the app cannot independently verify profiles or completeness of uploaded comments, and the ranking has not been evaluated with a human-labeled benchmark. A production version would require authorized ingestion, data provenance, privacy controls and ranking evaluation.”

### 7:30–8:00 — Closing

“The public app and GitHub repository are available for review. This submission demonstrates lawful supplied-data processing, reproducible semantic ranking, commenter deduplication and explainable evidence exports. Thank you.”

## Recording checklist

- [ ] Public URL visibly loads in incognito.
- [ ] Exactly five synthetic default posts and ranking shown.
- [ ] At least one post-to-commenter evidence table shown.
- [ ] Actual embedding model named and weighted score explained.
- [ ] Separate synthetic JSON upload successful, with 5 posts / 11 comment rows / 7 profiles.
- [ ] CSV and JSON downloads shown.
- [ ] Synthetic-data and no-live-LinkedIn-access limitations stated clearly.
- [ ] Source repository and technical note visible.
- [ ] Video accessible to evaluators through a permitted sharing method.

## Suggested video filename

`EDXSO_Assignment4_Demo.mp4`

**Do not claim this recording exists until you have recorded and verified it.**
