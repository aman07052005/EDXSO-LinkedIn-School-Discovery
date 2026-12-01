import csv
import io
import json
from pathlib import Path
import numpy as np
import pytest
from src.pipeline import (
    InputError, parse_json_upload, parse_csv_upload, parse_posts, select_posts,
    collate_commenters, normal_url, demo_badge,
)
from src.ranking import rank_people, results_as_dicts, _sim

FIXTURE=Path(__file__).resolve().parents[1]/"data"/"synthetic_fixture.json"


def test_fixture_is_explicitly_synthetic():
    posts,mode=parse_json_upload(FIXTURE.read_bytes())
    assert mode=="synthetic_test"
    assert len(posts)==5
    assert all("example.org" in p.url for p in posts)
    assert all("example.org" in c.profile_url for p in posts for c in p.comments)


def test_search_finds_five_latest_in_correct_order():
    posts,_=parse_json_upload(FIXTURE.read_bytes())
    found=select_posts(posts,"K12    B2B  Sales")
    assert len(found)==5
    assert found[0].date=="2026-11-30"
    assert found[-1].date=="2026-11-25"


def test_non_matching_phrase_returns_zero_not_fabrication():
    posts,_=parse_json_upload(FIXTURE.read_bytes())
    assert select_posts(posts,"nonexistent hypothetical robotics phrase")==[]


def test_dedup_preserves_all_post_provenance():
    posts,_=parse_json_upload(FIXTURE.read_bytes())
    people=collate_commenters(select_posts(posts,"K12 B2B Sales"))
    assert len(people)==10
    a=next(p for p in people if p.name=="Demo Person A")
    assert len(a.post_urls)==3
    assert len(a.comments)==3
    assert all(set(c)=={"post_url","comment"} for c in a.comments)


def test_query_and_fragment_do_not_create_new_identity():
    assert normal_url("https://www.linkedin.com/in/Example/?trk=abc#hi")==normal_url("https://www.linkedin.com/in/Example/")


def test_no_non_http_urls():
    for bad in ("javascript:alert(1)","file:///etc/passwd","", "https://u:p@example.org/item"):
        with pytest.raises(InputError): normal_url(bad)


def test_json_malformed_or_wrong_mode_rejected():
    with pytest.raises(InputError):parse_json_upload(b"not-json")
    with pytest.raises(InputError):parse_posts({"source_mode":"live_scraping","posts":[{}]})


def test_missing_commenter_link_rejected():
    obj=json.loads(FIXTURE.read_text())
    del obj['posts'][0]['comments'][0]['profile_url']
    with pytest.raises(InputError):parse_posts(obj)


def test_duplicate_post_metadata_conflict_rejected():
    obj=json.loads(FIXTURE.read_text())
    dupe=dict(obj["posts"][0]);dupe["author"]="Other author";obj["posts"].append(dupe)
    with pytest.raises(InputError):parse_posts(obj)


def test_profile_conflicts_flagged():
    obj=json.loads(FIXTURE.read_text())
    obj['posts'][2]['comments'][0]['role']="Different conflicting role"
    posts,_=parse_posts(obj)
    people=collate_commenters(select_posts(posts,"K12 B2B Sales"))
    a=next(p for p in people if p.name=="Demo Person A")
    assert any("Conflicting supplied role" in f for f in a.conflict_flags)


def test_csv_import_basic():
    rows=[{"post_url":"https://example.org/post","author":"Tester","date":"2026-11-30","snippet":"K12 B2B Sales","name":"Tester Person","profile_url":"https://example.org/person","role":"School Director","comment":"Hello"}]
    buffer=io.StringIO()
    w=csv.DictWriter(buffer,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
    posts,mode=parse_csv_upload(buffer.getvalue().encode())
    assert mode=="user_supplied_authorized"
    assert len(posts)==1 and len(posts[0].comments)==1


def test_csv_missing_columns_rejected():
    with pytest.raises(InputError):parse_csv_upload(b"post_url,name\nhttps://example.org,Me\n")


class FakeEmbedder:
    # Fake deterministic vectors solely for unit tests; not app's live ranking.
    def embed(self,texts):
        result=[np.asarray([1.0,0.0])]
        for text in texts[1:]:
            result.append(np.asarray([0.95,0.05]) if "Principal" in text else np.asarray([0.1,0.9]))
        return result


def test_ranking_uses_vector_similarity_and_evidence():
    posts,mode=parse_json_upload(FIXTURE.read_bytes())
    selected=select_posts(posts,"K12 B2B Sales")
    people=collate_commenters(selected)
    ranked=rank_people(people,"K12 B2B Sales",len(selected),FakeEmbedder())
    assert len(ranked)==10
    assert sorted(ranked,key=lambda r:r.score,reverse=True)==ranked
    a=next(row for row in ranked if row.person.name=="Demo Person A")
    j=next(row for row in ranked if row.person.name=="Demo Person J")
    assert a.score>j.score
    assert "Embedding similarity" in a.explanation
    payload=results_as_dicts(ranked,mode)
    assert payload[0]["post_urls"] and payload[0]["comment_evidence"]
    assert payload[0]["source_mode"]=="synthetic_test"


def test_similarity_math():
    assert _sim(np.array([1.,0.]),np.array([1.,0.]))==pytest.approx(1.)
    assert _sim(np.array([1.,0.]),np.array([0.,1.]))==pytest.approx(0.)
    assert _sim(np.array([0.,0.]),np.array([1.,0.]))==pytest.approx(0.)


def test_source_notice_is_explicit():
    assert 'SYNTHETIC' in demo_badge('synthetic_test')
    assert 'NOT INDEPENDENTLY VERIFIED' in demo_badge('user_supplied_authorized')


def test_post_can_have_zero_comments():
    obj=json.loads(FIXTURE.read_text());obj["posts"][0]["comments"]=[]
    posts,_=parse_posts(obj)
    assert posts[0].comments==()
