# School Network Discovery

### EDXSO AI Engineer Internship — Assignment 4

**An AI-powered MVP for identifying and ranking school-ecosystem professionals from supplied post and commenter data.** The application combines semantic embeddings, professional-role evidence, and cross-post engagement to produce explainable, traceable rankings.

| Resource | Link |
|---|---|
| **Live application** | **[Launch School Network Discovery](https://edxso-school-discovery.streamlit.app/)** |
| **Full demonstration video** | **[Watch the captioned demo on Google Drive](https://drive.google.com/file/d/1UMjDVc3NT0cSbWGlaFxJJmY94tlhPyny/view?usp=sharing)** |
| **Source code** | [GitHub repository](https://github.com/aman07052005/EDXSO-LinkedIn-School-Discovery) |
| **Technical details** | [Technical note](TECHNICAL_NOTE.md) |
| **Deployment instructions** | [Deployment guide](DEPLOYMENT.md) |

> **Demonstration scope:** The built-in examples and independent upload-test dataset are **synthetic**, with fictional profiles and `example.org` links. The deployed MVP processes **supplied datasets**; it does **not** search LinkedIn or retrieve live posts, comments, or profiles. This distinction is maintained throughout the interface, exported data, and demonstration video.

---

## 1. Project overview

The project explores how an AI system can identify professionals relevant to K–12 school partnerships from discussion and commenter data. Given a phrase such as **`K12 B2B Sales`**, it:

1. Validates a supplied JSON/CSV dataset and selects up to **five most recent phrase-matching posts**.
2. Displays each selected post's supplied **URL, author, date, snippet, and comment count**.
3. Consolidates commenters appearing on different posts into unique profiles.
4. Preserves original post URLs and comment snippets for **post-to-commenter traceability**.
5. Ranks the unique profiles using **BGE semantic embeddings**, supplied professional-role context, and cross-post engagement.
6. Shows a relevance score and an explanation for each ranked profile.
7. Exports results as **CSV** or evidence-rich **JSON**.

The MVP is designed to demonstrate the analysis workflow without bypassing LinkedIn access controls or representing fictional records as real people.

## 2. Implemented requirements and evidence

| Functional area | Implementation in the deployed MVP | Demonstration evidence |
|---|---|---|
| Phrase-based input | User enters a phrase in the Streamlit sidebar; the pipeline matches it against **supplied post snippets**. | Default phrase: `K12 B2B Sales`. |
| Recent post selection | Selects up to the **five newest matching supplied posts**, ordered by provided dates. | Five matching posts in both test scenarios. |
| Post information | Shows supplied author, date, URL, snippet, and comment count. | **Inspect all five posts and provenance** panel. |
| Commenter processing | Reads commenter names, profile URLs, and optional professional details from the selected supplied records. | Built-in example includes 21 comment records. |
| Profile deduplication | Groups repeat commenters by normalized profile URL while retaining their separate post interactions. | 21 comment records → 10 unique profiles in the built-in fixture. |
| Professional context | Displays supplied role, organization, location, and profile summary where available; flags conflicting data. | Individual ranked-profile detail panel. |
| AI-assisted relevance ranking | Uses `BAAI/bge-small-en-v1.5` semantic embeddings through FastEmbed, combined with role and engagement indicators. | Ranked table, semantic-similarity values, and methodology panel. |
| Explainable evidence | Provides a ranking reason plus each person's associated post URLs and supplied comments. | **Post-to-commenter evidence** table. |
| Independent data input | Supports JSON/CSV uploads with an authorization confirmation; an explicitly labeled synthetic JSON was tested independently. | Separate test: 5 posts, 11 comments, 7 unique profiles. |
| Exportable output | Downloads tabular ranked results as CSV and source-linked records as JSON. | Both export formats verified on the hosted application. |
| Deployment and documentation | Public Streamlit application, source repository, technical note, deployment instructions, and captioned demonstration video. | Links at the top of this README. |

**Interpretation:** These are capabilities of the **supplied-data MVP**. They are not claims of automatic LinkedIn discovery or independently verified real-world identities. See [Data access and limitations](#9-data-access-privacy-and-limitations).

## 3. Application workflow

```mermaid
flowchart TD
    A[Search phrase + dataset] --> B[Input validation and source labeling]
    B --> C[Phrase matching and five-post selection]
    C --> D[Commenter records and profile URL normalization]
    D --> E[Deduplication with preserved comment evidence]
    E --> F[BGE semantic embeddings]
    F --> G[Role and cross-post engagement signals]
    G --> H[Explainable ranked profiles]
    H --> I[Streamlit review interface]
    H --> J[CSV and JSON exports]
```

### Technology stack

| Layer | Technology | Purpose |
|---|---|---|
| Interface | Python, Streamlit | Search input, dataset upload, rankings, evidence review, exports |
| Dataset processing | Python, pandas | Parsing, validation, tabular display and exports |
| Semantic AI | FastEmbed, `BAAI/bge-small-en-v1.5` | Text embeddings for semantic relevance |
| Inference runtime | ONNX Runtime, NumPy | CPU inference and similarity computation |
| Testing | pytest | Validation, deduplication, evidence and scoring tests |
| Hosting | Streamlit Community Cloud | Public demonstration |

The application does not require a paid AI API key or a LinkedIn API key for its built-in demonstration.

## 4. AI ranking methodology

Each distinct supplied commenter is evaluated against a target description of K–12 school leadership, school ownership, educational consulting, school networks, and institutional partnerships, informed by the input phrase.

The **heuristic relevance score** is calculated as:

```text
Score = 75 × semantic_similarity + 20 × role_signal + 5 × engagement_signal
```

| Signal | Maximum contribution | How it is obtained |
|---|---:|---|
| **Semantic similarity** | 75 points | Cosine similarity from BGE embeddings of supplied professional context and comments against the search target; clipped to the scoring range |
| **Professional-role evidence** | 20 points | School leadership, governance, consulting, and education indicators in supplied role/context fields |
| **Cross-post engagement** | 5 points | Proportion of selected posts on which the commenter appears |

Results are ranked by descending score. The interface also shows similarity, engagement count, supporting comments, and a human-readable reason.

**Scores are not probabilities or verified measures of influence.** The weights are transparent design choices, not parameters calibrated against real LinkedIn ground-truth data.

## 5. Demonstration and verified scenarios

### Scenario A — Built-in synthetic dataset

**Input phrase:** `K12 B2B Sales`

| Metric | Result |
|---|---:|
| Matching selected posts | **5** |
| Supplied comment records | **21** |
| Deduplicated commenter profiles | **10** |
| Top displayed profile category | **Education Entrepreneur** |
| Top heuristic score | **80.8 / 100** |

The demo shows the selected post records, deduplicated rankings, semantic similarity, individual explanations, source-post evidence, and CSV/JSON downloads. All people and URLs in this fixture are fictional.

### Scenario B — Independent synthetic JSON upload

| Metric | Result |
|---|---:|
| Matching selected posts | **5** |
| Supplied comment records | **11** |
| Deduplicated commenter profiles | **7** |
| Top displayed profile category | **School Trustee** |
| Top heuristic score | **76.9 / 100** |

The independently prepared dataset was uploaded through the hosted application's upload mode. This verified that the demonstration is not limited to a single hardcoded ranking table. The second fixture is also synthetic, not independently collected LinkedIn information.

### Full video walkthrough

**[Watch the complete Assignment 4 demonstration](https://drive.google.com/file/d/1UMjDVc3NT0cSbWGlaFxJJmY94tlhPyny/view?usp=sharing)**

The **silent, captioned** recording demonstrates:

- The search workspace and selection of five supplied matching posts.
- Post metadata, commenter consolidation, and preserved evidence.
- BGE-based semantic ranking and the scoring explanation.
- Upload and processing of a separate synthetic JSON dataset.
- CSV and JSON exports, including relevance scores and post-to-commenter references.

The video intentionally focuses on the **deployed application**, not a source-code walkthrough. The GitHub repository and [technical note](TECHNICAL_NOTE.md) provide the implementation details separately.

## 6. Run locally

**Prerequisites:** Python 3.11 or 3.12 recommended, internet access for the first embedding-model download, and sufficient memory for ONNX model inference.

```bash
git clone https://github.com/aman07052005/EDXSO-LinkedIn-School-Discovery.git
cd EDXSO-LinkedIn-School-Discovery
python -m venv .venv
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**Linux / macOS:**

```bash
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open the local URL shown by Streamlit (usually `http://localhost:8501`). In the sidebar, select **Clearly labeled synthetic test dataset** and use `K12 B2B Sales`.

On the first ranking request, FastEmbed may download the BGE model. Model-load errors are shown in the interface rather than silently replaced with a keyword-only ranker.

## 7. Input and output formats

### JSON input

Supply a `posts` array and an explicit provenance label. Each post contains its metadata and an optional `comments` array.

```json
{
  "source_mode": "synthetic_test",
  "posts": [
    {
      "post_url": "https://example.org/edxso/illustrative-post",
      "author": "Example Post Author",
      "date": "2026-11-30",
      "snippet": "K12 B2B Sales discussion with school leaders",
      "comments": [
        {
          "name": "Example Commenter",
          "profile_url": "https://example.org/edxso/example-profile",
          "role": "Education Consultant",
          "organization": "Example School Advisory",
          "location": "Example City",
          "profile_summary": "Advises schools on institutional partnerships",
          "comment": "Sample comment for demonstration."
        }
      ]
    }
  ]
}
```

This is a **schema illustration**, not a dataset that by itself meets the five-post demonstration target. For lawfully obtained non-synthetic data, use the supported `user_supplied_authorized` source label. Uploaded records are not independently authenticated by the application.

### CSV input

One row represents a commenter associated with a post. Required columns:

```text
post_url,author,date,snippet,name,profile_url
```

Optional columns:

```text
role,organization,location,profile_summary,comment
```

CSV uploads are identified as **user-supplied authorized data**. For a synthetic upload test, use JSON with `source_mode: synthetic_test` to preserve the synthetic provenance. JSON is also preferable when a post has zero comments.

### Exports

| Format | Contents |
|---|---|
| **CSV** | Ranked profiles, supplied professional attributes, scores, reasoning, post URLs, serialized comment evidence, source label |
| **JSON** | Search phrase, model identifier, provenance/disclosure, selected posts, ranked profiles, score components, and nested comment evidence |

## 8. Automated testing

Install development dependencies and run:

**Windows PowerShell:**

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest -q
```

**Linux / macOS:**

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

**Last confirmed local result: 16 tests passed.** These tests exercise parsing and pipeline behavior using deterministic embedding stubs. Separate manual checks demonstrated the real model on the hosted app, public incognito access, CSV/JSON exports, and the second synthetic upload. The unit tests are **not** a measure of real-world ranking accuracy.

## 9. Data access, privacy, and limitations

This section documents the precise boundary between the demonstrated MVP and a production LinkedIn integration.

**LinkedIn data access:** The application does **not** automatically search live LinkedIn posts, retrieve commenter lists from LinkedIn URLs, enrich live profiles, or verify professional identities against LinkedIn. A permitted source dataset must be supplied to the application. No login bypass, CAPTCHA solving, rate-limit evasion, restricted API use, or automated outreach is implemented.

**Completeness of real-world data:** The pipeline retains **all records provided to it** for the selected posts. It cannot determine whether an uploaded dataset contains *every* commenter on an actual LinkedIn post, whether post snippets reflect full post content, or whether user-supplied dates and role metadata are accurate. Phrase matching is performed on supplied snippets, not LinkedIn's full-text search index.

**Evaluation limitations:** Demonstration scores come from fictional profiles. No independent benchmark against real labeled LinkedIn data has been completed; ranking quality, bias, precision, recall, and false positives would require further evaluation before real-world use.

**Privacy:** The sample fixture contains no genuine personal profiles. Uploaded datasets are processed in the active Streamlit application without an intentional application-side database or persistent upload store. Platform-level logging/session behavior and lawful processing obligations must still be considered before using real personal data.

**Production extension:** With a properly authorized and use-permitted data source, a future adapter could add source ingestion, provenance checks, controlled access, retention policies, independent relevance evaluation, and human review.

## 10. Repository structure

```text
.
├── app.py                       # Streamlit interface and exports
├── src/
│   ├── pipeline.py              # Parsing, validation, post selection, deduplication
│   └── ranking.py               # BGE embeddings, scores, and explanations
├── data/
│   └── synthetic_fixture.json   # Fictional built-in demonstration dataset
├── scripts/
│   └── make_fixture.py          # Synthetic test-data generator
├── tests/
│   └── test_pipeline.py         # Automated pipeline tests
├── requirements.txt             # Application dependencies
├── requirements-dev.txt         # Test dependencies
├── DEPLOYMENT.md                # Deployment steps
├── TECHNICAL_NOTE.md            # Technical design and limitations
└── README.md                    # Project overview and reproduction guide
```

---

**Submission resources:** [Live application](https://edxso-school-discovery.streamlit.app/) · [Full captioned demonstration](https://drive.google.com/file/d/1UMjDVc3NT0cSbWGlaFxJJmY94tlhPyny/view?usp=sharing) · [Technical note](TECHNICAL_NOTE.md)
