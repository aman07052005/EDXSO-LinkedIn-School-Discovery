# Deployment - EDXSO Assignment 4 MVP

## Streamlit Community Cloud

1. Push all project files to a GitHub repository, preserving `app.py`, `requirements.txt`, `src/` and `data/` at its root.
2. At https://share.streamlit.io create an app from GitHub.
3. Repository: your repo; branch `main`; entry point `app.py`.
4. Choose a compatible Python version (3.11 or 3.12 recommended if offered).
5. Deploy. The app does not require a LinkedIn API key or access to member data.
6. On the first ranking request, FastEmbed downloads an open-source BGE embedding model. Allow network access and allocate memory for its ONNX runtime; cold starts may be slower.
7. Test `K12 B2B Sales` with the clearly synthetic built-in dataset. Inspect all five posts, rank table, post traceability and exports.
8. Test a second phrase with no matches (the app must not fabricate results).
9. In a private browser, confirm it can be opened without access to your account.

## What is and is not deployed

- **Implemented:** phrase input, processing of lawfully user-supplied JSON/CSV, five most recent matching supplied posts, deduplication, BGE embedding ranking, explanations, source links, export.
- **Not implemented / not implied:** live LinkedIn search, authenticated LinkedIn APIs, commenter collection from arbitrary LinkedIn URLs, ongoing scheduled monitoring, independently verified professional profiles.
- **Demo mode:** 100% synthetic records and example.org placeholders; useful for proving pipeline behavior, **not** as evidence of real people.
- **Uploads:** processed in app memory; no application database or background collection in this MVP.

## Troubleshooting

- `No module named fastembed`: check `requirements.txt` at the repository root and Streamlit build logs.
- Model download fails: cold-start network/model endpoint issue. The app purposely refuses keyword-only fallback ranking; see Streamlit logs.
- No matching posts: use `K12 B2B Sales` for the bundled fixture or upload matching authorized data.
- Low score for a role: scoring is a heuristic and does not replace human review.
- Model memory exhaustion: consider a hosting tier with more RAM, or an approved external embedding endpoint; do not silently switch to a non-semantic ranker.
