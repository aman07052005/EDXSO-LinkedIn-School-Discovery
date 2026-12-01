"""Validated, authorized-input processing for EDXSO Assignment 4.

No network calls, browser automation, scraping, API reverse-engineering, or
fabrication of real LinkedIn members is performed by this module.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timezone
from urllib.parse import urlsplit, urlunsplit
import csv
import io
import json
from typing import Any


class InputError(ValueError):
    """The supplied dataset is incomplete or has an unsafe/invalid shape."""


def normal_url(raw: str) -> str:
    if not isinstance(raw, str):
        raise InputError("URLs must be text")
    url = raw.strip()
    parts = urlsplit(url)
    if parts.scheme not in ("https", "http") or not parts.hostname:
        raise InputError(f"Expected a valid http(s) URL: {raw!r}")
    if parts.username or parts.password:
        raise InputError("URLs containing credentials are not accepted")
    if len(url) > 2048:
        raise InputError("URLs must be shorter than 2049 characters")
    # Query strings, fragments, and slash differences should not create
    # duplicate identities. This rule is documented; users can inspect exports.
    path = parts.path.rstrip("/") or "/"
    host = parts.netloc.lower()
    return urlunsplit((parts.scheme.lower(), host, path, "", ""))


def iso_date(raw: Any) -> str:
    if not isinstance(raw, str):
        raise InputError("Post date must be an ISO date string, e.g. 2026-11-29")
    try:
        d = datetime.fromisoformat(raw.replace("Z", "+00:00"))
    except ValueError as err:
        raise InputError(f"Invalid post date: {raw}") from err
    if d.tzinfo is not None:
        d = d.astimezone(timezone.utc)
    return d.date().isoformat()


@dataclass(frozen=True)
class Commenter:
    name: str
    profile_url: str
    role: str = ""
    organization: str = ""
    location: str = ""
    profile_summary: str = ""
    comment: str = ""


@dataclass(frozen=True)
class Post:
    url: str
    author: str
    date: str
    snippet: str
    comments: tuple[Commenter, ...]


@dataclass
class Person:
    name: str
    profile_url: str
    role: str
    organization: str
    location: str
    profile_summary: str
    post_urls: list[str] = field(default_factory=list)
    comments: list[dict[str, str]] = field(default_factory=list)
    conflict_flags: list[str] = field(default_factory=list)


def _required_string(item: dict, key: str, description: str) -> str:
    value = item.get(key)
    if not isinstance(value, str) or not value.strip():
        raise InputError(f"Missing {description} ({key})")
    return value.strip()


def _optional_string(item: dict, key: str) -> str:
    value = item.get(key, "")
    if value is None:
        return ""
    if not isinstance(value, str):
        raise InputError(f"Field {key} must be text if supplied")
    return value.strip()


def parse_posts(payload: dict[str, Any]) -> tuple[list[Post], str]:
    if not isinstance(payload, dict):
        raise InputError("Dataset root must be a JSON object")
    source_mode = payload.get("source_mode", "")
    if source_mode not in ("synthetic_test", "user_supplied_authorized"):
        raise InputError("source_mode must be 'synthetic_test' or 'user_supplied_authorized'")
    items = payload.get("posts")
    if not isinstance(items, list) or not items:
        raise InputError("Dataset must contain a nonempty posts array")
    if len(items) > 500:
        raise InputError("At most 500 posts are accepted per upload")
    result: list[Post] = []
    total_comments = 0
    for pi, item in enumerate(items, 1):
        if not isinstance(item, dict):
            raise InputError(f"Post {pi} must be an object")
        url = normal_url(_required_string(item, "post_url", "post URL"))
        author = _required_string(item, "author", "post author")
        date = iso_date(_required_string(item, "date", "post date"))
        snippet = _required_string(item, "snippet", "post snippet")
        comments_raw = item.get("comments", [])
        if not isinstance(comments_raw, list):
            raise InputError(f"Post {pi} comments must be an array")
        total_comments += len(comments_raw)
        if total_comments > 10000:
            raise InputError("At most 10,000 comment rows are accepted per upload")
        comments: list[Commenter] = []
        for ci, row in enumerate(comments_raw, 1):
            if not isinstance(row, dict):
                raise InputError(f"Post {pi}, comment {ci} must be an object")
            comments.append(Commenter(
                name=_required_string(row, "name", "commenter name"),
                profile_url=normal_url(_required_string(row, "profile_url", "commenter profile URL")),
                role=_optional_string(row, "role"),
                organization=_optional_string(row, "organization"),
                location=_optional_string(row, "location"),
                profile_summary=_optional_string(row, "profile_summary"),
                comment=_optional_string(row, "comment"),
            ))
        result.append(Post(url, author, date, snippet, tuple(comments)))
    # Deduplicate the same post URL without losing comments; reject inconsistent
    # metadata so we cannot silently misattribute provenance.
    by_url: dict[str, Post] = {}
    for post in result:
        old = by_url.get(post.url)
        if old is None:
            by_url[post.url] = post
        elif (old.author, old.date, old.snippet) != (post.author, post.date, post.snippet):
            raise InputError(f"Conflicting metadata for post URL: {post.url}")
        else:
            by_url[post.url] = Post(old.url, old.author, old.date, old.snippet, old.comments + post.comments)
    return list(by_url.values()), source_mode


def parse_json_upload(raw: bytes) -> tuple[list[Post], str]:
    if len(raw) > 10_000_000:
        raise InputError("Input files must be 10 MB or smaller")
    try:
        payload = json.loads(raw.decode("utf-8-sig"))
    except (ValueError, UnicodeError) as err:
        raise InputError("Unable to read UTF-8 JSON") from err
    return parse_posts(payload)


def parse_csv_upload(raw: bytes) -> tuple[list[Post], str]:
    """One row per supplied comment; source_mode must be authorized for CSV."""
    if len(raw) > 10_000_000:
        raise InputError("Input files must be 10 MB or smaller")
    try:
        reader = csv.DictReader(io.StringIO(raw.decode("utf-8-sig")))
        rows = list(reader)
    except (ValueError, UnicodeError) as err:
        raise InputError("Unable to read UTF-8 CSV") from err
    if not rows:
        raise InputError("CSV has no rows")
    fields = {"post_url", "author", "date", "snippet", "name", "profile_url"}
    if not fields.issubset(set(reader.fieldnames or [])):
        raise InputError(f"CSV must include columns: {', '.join(sorted(fields))}")
    groups: dict[str, dict] = {}
    for row in rows:
        url = normal_url(row.get("post_url") or "")
        entry = groups.setdefault(url, {"post_url": url, "author": row["author"], "date": row["date"], "snippet": row["snippet"], "comments": []})
        if (entry["author"], entry["date"], entry["snippet"]) != (row["author"], row["date"], row["snippet"]):
            raise InputError(f"Conflicting post metadata for {url}")
        entry["comments"].append({k: row.get(k, "") for k in ("name", "profile_url", "role", "organization", "location", "profile_summary", "comment")})
    return parse_posts({"source_mode": "user_supplied_authorized", "posts": list(groups.values())})


def select_posts(posts: list[Post], phrase: str, limit: int = 5) -> list[Post]:
    phrase = " ".join(phrase.split()).casefold()
    if not phrase:
        raise InputError("Enter a search phrase")
    if len(phrase) > 200:
        raise InputError("Search phrase must be <=200 characters")
    matches = [post for post in posts if phrase in " ".join(post.snippet.split()).casefold()]
    matches.sort(key=lambda post: (post.date, post.url), reverse=True)
    return matches[:limit]


def collate_commenters(selected: list[Post]) -> list[Person]:
    people: dict[str, Person] = {}
    for post in selected:
        for c in post.comments:
            p = people.get(c.profile_url)
            if p is None:
                p = Person(c.name, c.profile_url, c.role, c.organization, c.location, c.profile_summary)
                people[c.profile_url] = p
            else:
                for key in ("name", "role", "organization", "location", "profile_summary"):
                    old, new = getattr(p, key), getattr(c, key)
                    if new and old and new.casefold() != old.casefold():
                        msg = f"Conflicting supplied {key} across post records"
                        if msg not in p.conflict_flags:
                            p.conflict_flags.append(msg)
                    elif new and not old:
                        setattr(p, key, new)
            if post.url not in p.post_urls:
                p.post_urls.append(post.url)
            event = {"post_url": post.url, "comment": c.comment}
            if event not in p.comments:
                p.comments.append(event)
    return list(people.values())


def demo_badge(mode: str) -> str:
    return "SYNTHETIC TEST DATA — NO REAL LINKEDIN PROFILES" if mode == "synthetic_test" else "USER-SUPPLIED DATA — NOT INDEPENDENTLY VERIFIED"
