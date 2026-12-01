"""EDXSO Assignment 4 reviewer MVP: compliant input + semantic ranking."""
from __future__ import annotations
import io
import json
import csv
from pathlib import Path

import pandas as pd
import streamlit as st

from src.pipeline import InputError, demo_badge, parse_csv_upload, parse_json_upload, select_posts, collate_commenters
from src.ranking import FastEmbedder, rank_people, results_as_dicts

ROOT = Path(__file__).resolve().parent
st.set_page_config(page_title="EDXSO | School Network Discovery", page_icon="🎓", layout="wide")

st.markdown("""
<style>
.block-container{padding-top:1.8rem;max-width:1250px;}
.hero{background:linear-gradient(115deg,#122545,#1f4f70);border-radius:15px;padding:28px;color:white;margin-bottom:14px;}
.hero h1{color:white;font-size:2rem;margin:0}
.hero p{color:#dceaf4;margin:.6rem 0 0}
.small{color:#64748b;font-size:12px}
</style>
""",unsafe_allow_html=True)
st.markdown('<div class="hero"><h1>🎓 School Network Discovery</h1><p>Search phrase → 5 supplied posts → commenter evidence → semantic relevance ranking → export</p></div>',unsafe_allow_html=True)

st.warning("**Compliant access only.** This app does not scrape LinkedIn or bypass authentication, CAPTCHA, rate limits or access controls. Demo entries are SYNTHETIC example.org placeholders, not real LinkedIn posts or profiles. Authorized user-supplied datasets are not independently verified.")

with st.sidebar:
    st.header("Search workspace")
    phrase = st.text_input("Search phrase", value="K12 B2B Sales", max_chars=200)
    mode = st.radio("Input mode", ["Clearly labeled synthetic test dataset", "Upload authorized dataset"], index=0)
    st.markdown("**Model**: BAAI/bge-small-en-v1.5 via FastEmbed (CPU)")
    st.caption("First semantic ranking downloads an open embedding model. It can take longer on the first run and requires internet access on the server.")
    st.divider()
    st.info("**No bulk scraping or third-party outreach.** Uploaded data are processed in the current app run and not intentionally saved by this application.")

uploaded = None
accepted = True
if mode == "Upload authorized dataset":
    uploaded = st.file_uploader("Upload JSON or CSV containing data you are authorized to process", type=["json", "csv"])
    accepted = st.checkbox("I confirm I am authorized to use and process the uploaded data for this demonstration.")
    st.caption("JSON format and CSV column definitions are in README.md. URLs alone do not enable automatic LinkedIn comment retrieval.")

try:
    if mode == "Clearly labeled synthetic test dataset":
        posts, source_mode = parse_json_upload((ROOT / "data" / "synthetic_fixture.json").read_bytes())
    elif uploaded and accepted:
        posts, source_mode = (parse_csv_upload(uploaded.getvalue()) if uploaded.name.lower().endswith(".csv") else parse_json_upload(uploaded.getvalue()))
        if source_mode == "synthetic_test":
            st.info("This uploaded file is explicitly labeled SYNTHETIC TEST DATA. Results are a demonstration, not actual LinkedIn profiles or post engagement.")
        else:
            st.info("Processing user-supplied authorized data. Professional details and source records have not been independently verified.")
    else:
        st.info("Upload an authorized JSON/CSV and confirm you have permission, or switch to the synthetic demonstration.")
        st.stop()

    selected = select_posts(posts, phrase, 5)
    people = collate_commenters(selected)
except InputError as err:
    st.error(f"Input validation error: {err}")
    st.stop()

st.subheader("1. Phrase → Post discovery")
st.caption(demo_badge(source_mode))
a,b,c,d=st.columns(4)
a.metric("Supplied posts", len(posts))
b.metric("Matched & selected", len(selected))
c.metric("Comment rows", sum(len(p.comments) for p in selected))
d.metric("Unique commenters", len(people))
if len(selected)<5:
    st.warning(f"Only {len(selected)} matching supplied posts were found. The assignment's five-post requirement is not fully met for this input.")
if not selected:
    st.info("No matching posts in this dataset. Upload data with this phrase or use 'K12 B2B Sales' in demo mode.")
    st.stop()

with st.expander("Inspect all five posts and provenance", expanded=False):
    st.dataframe(pd.DataFrame([{
        "date":p.date,"author":p.author,"post_url":p.url,"snippet":p.snippet,"comment_count":len(p.comments)
    } for p in selected]),hide_index=True,use_container_width=True)

st.subheader("2. AI relevance ranking")
st.caption("Evidence-based heuristic score (0–100), NOT a probability or validated guarantee of professional identity.")

@st.cache_resource(show_spinner="Preparing local semantic embedding model...")
def get_embedding_model():
    return FastEmbedder()

if people:
    try:
        with st.spinner("Computing semantic embeddings and evidence-based rankings..."):
            model=get_embedding_model()
            rankings=rank_people(people,phrase,len(selected),model)
    except Exception as err:
        st.error("The semantic embedding model is unavailable. Ranking is intentionally not replaced with keyword-only scores.")
        st.caption(f"Model initialization detail: {type(err).__name__}: {str(err)[:350]}")
        st.info("Check Streamlit's build logs, dependency installation, network access and memory. See DEPLOYMENT.md.")
        st.stop()
    rows=results_as_dicts(rankings,source_mode)
    table=pd.DataFrame([{k:r[k] for k in ("rank","name","role","organization","location","relevance_score","post_count","profile_url")} for r in rows])
    st.dataframe(table,hide_index=True,use_container_width=True, column_config={"relevance_score":st.column_config.ProgressColumn("Relevance (heuristic)",min_value=0,max_value=100,format="%.1f"),"profile_url":st.column_config.LinkColumn("Profile URL")})

    chosen=st.selectbox("Inspect a ranked commenter", range(len(rows)), format_func=lambda i:f"#{i+1} - {rows[i]['name']} ({rows[i]['relevance_score']:.1f})")
    r=rows[chosen]
    lft,rgt=st.columns([2,1])
    with lft:
        st.markdown(f"**Role (supplied):** {r['role']}")
        st.markdown(f"**Organization (supplied):** {r['organization']}")
        st.markdown(f"**Location (supplied):** {r['location']}")
        st.write("**Ranking explanation:**",r["reason"])
        if r["conflicts"]:
            st.warning("; ".join(r["conflicts"]))
    with rgt:
        st.metric("Ranking score", f"{r['relevance_score']:.1f}/100")
        st.caption(f"Semantic similarity: {r['semantic_similarity']:.3f}")
        st.caption(f"Unique post engagements: {r['post_count']}")
    st.markdown("**Post-to-commenter evidence**")
    st.dataframe(pd.DataFrame(r["comment_evidence"]), hide_index=True, use_container_width=True)

    st.subheader("3. Export results")
    st.caption("Exports include profile URLs, original post URLs, source labels, comments, scores and ranking reasons.")
    export_payload={"phrase":phrase,"source_mode":source_mode,"model":getattr(model,'model_name','local-embedding-model'),
                    "disclosure":"No automated LinkedIn retrieval; synthetic data are placeholders; user-supplied data not independently verified.",
                    "posts":[{"post_url":p.url,"author":p.author,"date":p.date,"snippet":p.snippet,
                              "comment_count":len(p.comments)} for p in selected],"ranked_commenters":rows}
    content=json.dumps(export_payload,indent=2,ensure_ascii=False)
    table_rows=[]
    for r in rows:
        item={k:v for k,v in r.items() if k not in ("post_urls","comment_evidence","conflicts")}
        item["post_urls"]=" | ".join(r["post_urls"])
        item["comment_evidence"]=" | ".join(f"{v['post_url']}: {v['comment']}" for v in r["comment_evidence"])
        item["conflicts"]=" | ".join(r["conflicts"])
        table_rows.append(item)
    buff=io.StringIO()
    writer=csv.DictWriter(buff,fieldnames=list(table_rows[0]))
    writer.writeheader();writer.writerows(table_rows)
    x,y=st.columns(2)
    with x:st.download_button("Download CSV",data=buff.getvalue().encode('utf-8-sig'),file_name="edxso_school_network_rankings.csv",mime="text/csv",use_container_width=True)
    with y:st.download_button("Download JSON",data=content.encode('utf-8'),file_name="edxso_school_network_evidence.json",mime="application/json",use_container_width=True)
else:
    st.info("Selected posts contain no commenter rows to rank.")

with st.expander("Ranking methodology and evaluation limitations"):
    st.markdown("""
- **Semantic similarity (75 points):** cosine similarity between the supplied role/context/comment text and a K12 school-network target description, encoded by a local BGE embedding model.
- **Role evidence (20 points):** bounded school-leadership, ownership, consulting, or institutional-network indicators found in **supplied** fields. The app does not independently verify job titles or infer unavailable demographic attributes.
- **Cross-post engagement (5 points):** fraction of the five selected posts with comments by the profile.
- **Deduplication:** normalized profile URL; all post URLs and comment snippets are retained.
- **Uncertainty:** scores are heuristic relevance rankings, not calibrated probabilities, verified identities, or contact recommendations. Conflicts in supplied metadata are flagged.
- **Data compliance:** no LinkedIn scraping, login automation, CAPTCHA bypass, restricted APIs, or automatic outreach. Use only content you are authorized to process.
- **Demo limitation:** synthetic entries use reserved example.org links; no real LinkedIn people or engagement is shown. For real results, the evaluator must supply a legitimately obtained dataset or approved data provider.
""")
