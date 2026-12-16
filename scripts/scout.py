#!/usr/bin/env python3
"""Crow — Automated Global Tech Scouting Feed Harvester.

Zero-dependency Python 3 script that pulls new startups, hardware projects,
GitHub repos, and arXiv papers from configured worldwide feeds in parallel
and writes a clean, Obsidian- and GitHub-friendly Markdown digest into inbox/.

Usage:
    python3 scripts/scout.py --track startups
    python3 scripts/scout.py --track startups --region europe
    python3 scripts/scout.py --track all --days 14
    python3 scripts/scout.py --track startups --dry-run
    python3 scripts/scout.py --self-test
"""

from __future__ import annotations

import argparse
import concurrent.futures
import datetime as dt
import html
import json
import os
import re
import sys
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = REPO_ROOT / "config" / "sources.json"
DEFAULT_INBOX = REPO_ROOT / "inbox"
SEEN_FILENAME = ".seen.json"


@dataclass
class ScoutItem:
    title: str
    url: str
    source_id: str
    source_name: str
    track: str
    region: str = "global"
    published: str = ""
    summary: str = ""
    meta: dict[str, Any] = field(default_factory=dict)


def clean_text(raw: str | None, max_len: int = 220) -> str:
    if not raw:
        return ""
    text = html.unescape(raw)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    if len(text) > max_len:
        text = text[: max_len - 1].rstrip() + "…"
    return text


def http_get_bytes(url: str, user_agent: str, headers: dict[str, str] | None = None, timeout: int = 15) -> bytes:
    req_headers = {"User-Agent": user_agent}
    if headers:
        req_headers.update(headers)
    req = urllib.request.Request(url, headers=req_headers)
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_hn_algolia(payload: dict[str, Any], source: dict[str, Any], min_points: int = 0) -> list[ScoutItem]:
    items: list[ScoutItem] = []
    region = source.get("region", "global")
    for hit in payload.get("hits", []):
        points = hit.get("points") or 0
        if points < min_points:
            continue
        title = clean_text(hit.get("title") or hit.get("story_title") or "")
        if not title:
            continue
        object_id = hit.get("objectID", "")
        hn_url = f"https://news.ycombinator.com/item?id={object_id}" if object_id else ""
        url = hit.get("url") or hn_url
        if not url:
            continue
        created = (hit.get("created_at") or "")[:10]
        comments = hit.get("num_comments") or 0
        items.append(
            ScoutItem(
                title=title,
                url=url,
                source_id=source["id"],
                source_name=source["name"],
                track=source["track"],
                region=region,
                published=created,
                meta={"points": points, "comments": comments, "hn_url": hn_url},
            )
        )
    return items


def parse_rss_or_atom(xml_bytes: bytes, source: dict[str, Any], keywords: list[str] | None = None) -> list[ScoutItem]:
    root = ET.fromstring(xml_bytes)
    items: list[ScoutItem] = []
    region = source.get("region", "global")
    kw_patterns = [re.compile(rf"\b{re.escape(k)}\b", re.IGNORECASE) for k in (keywords or [])]

    def matches_keywords(text: str) -> bool:
        if not kw_patterns:
            return True
        return any(pat.search(text) for pat in kw_patterns)

    # RSS 2.0 <channel><item>
    channel = root.find("channel")
    if channel is not None:
        for entry in channel.findall("item"):
            title = clean_text(entry.findtext("title"))
            link = (entry.findtext("link") or "").strip()
            desc = clean_text(entry.findtext("description"))
            pub = clean_text(entry.findtext("pubDate"), max_len=32)
            if not title or not link:
                continue
            if not matches_keywords(f"{title} {desc}"):
                continue
            items.append(
                ScoutItem(
                    title=title,
                    url=link,
                    source_id=source["id"],
                    source_name=source["name"],
                    track=source["track"],
                    region=region,
                    published=pub,
                    summary=desc,
                )
            )
        return items

    # Atom <feed><entry>
    ns_match = re.match(r"\{([^}]+)\}", root.tag)
    ns = f"{{{ns_match.group(1)}}}" if ns_match else ""
    for entry in root.findall(f"{ns}entry"):
        title = clean_text(entry.findtext(f"{ns}title"))
        link = ""
        for link_el in entry.findall(f"{ns}link"):
            rel = link_el.attrib.get("rel", "alternate")
            href = link_el.attrib.get("href", "")
            if rel == "alternate" and href:
                link = href
                break
            if not link and href:
                link = href
        summary = clean_text(entry.findtext(f"{ns}summary") or entry.findtext(f"{ns}content"))
        pub = (entry.findtext(f"{ns}published") or entry.findtext(f"{ns}updated") or "")[:10]
        if not title or not link:
            continue
        if not matches_keywords(f"{title} {summary}"):
            continue
        items.append(
            ScoutItem(
                title=title,
                url=link,
                source_id=source["id"],
                source_name=source["name"],
                track=source["track"],
                region=region,
                published=pub,
                summary=summary,
            )
        )
    return items


def parse_github_search(payload: dict[str, Any], source: dict[str, Any], min_stars: int = 0) -> list[ScoutItem]:
    items: list[ScoutItem] = []
    region = source.get("region", "global")
    for repo in payload.get("items", []):
        stars = repo.get("stargazers_count") or 0
        if stars < min_stars:
            continue
        full_name = repo.get("full_name") or ""
        url = repo.get("html_url") or ""
        if not full_name or not url:
            continue
        desc = clean_text(repo.get("description") or "")
        updated = (repo.get("pushed_at") or repo.get("updated_at") or "")[:10]
        lang = repo.get("language") or "n/a"
        items.append(
            ScoutItem(
                title=full_name,
                url=url,
                source_id=source["id"],
                source_name=source["name"],
                track=source["track"],
                region=region,
                published=updated,
                summary=desc,
                meta={"stars": stars, "language": lang},
            )
        )
    return items


def parse_arxiv_atom(xml_bytes: bytes, source: dict[str, Any]) -> list[ScoutItem]:
    root = ET.fromstring(xml_bytes)
    ns = "{http://www.w3.org/2005/Atom}"
    items: list[ScoutItem] = []
    region = source.get("region", "global")
    for entry in root.findall(f"{ns}entry"):
        title = clean_text(entry.findtext(f"{ns}title"))
        url = (entry.findtext(f"{ns}id") or "").strip()
        summary = clean_text(entry.findtext(f"{ns}summary"))
        published = (entry.findtext(f"{ns}published") or "")[:10]
        authors = [clean_text(a.findtext(f"{ns}name"), 40) for a in entry.findall(f"{ns}author")[:3]]
        if not title or not url:
            continue
        items.append(
            ScoutItem(
                title=title,
                url=url,
                source_id=source["id"],
                source_name=source["name"],
                track=source["track"],
                region=region,
                published=published,
                summary=summary,
                meta={"authors": ", ".join(a for a in authors if a)},
            )
        )
    return items


def fetch_source(source: dict[str, Any], lookback_days: int, max_items: int, user_agent: str) -> list[ScoutItem]:
    stype = source["type"]
    collected: list[ScoutItem] = []
    cutoff_ts = int((dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=lookback_days)).timestamp())
    cutoff_date = (dt.datetime.now(dt.timezone.utc) - dt.timedelta(days=lookback_days)).strftime("%Y-%m-%d")

    if stype == "hn_algolia":
        min_points = int(source.get("min_points", 0))
        for query in source.get("queries", []):
            params = urllib.parse.urlencode(
                {
                    "query": query,
                    "tags": "story",
                    "numericFilters": f"created_at_i>{cutoff_ts}",
                    "hitsPerPage": max_items,
                }
            )
            url = f"https://hn.algolia.com/api/v1/search_by_date?{params}"
            data = json.loads(http_get_bytes(url, user_agent).decode("utf-8"))
            collected.extend(parse_hn_algolia(data, source, min_points=min_points))

    elif stype == "rss":
        raw = http_get_bytes(source["url"], user_agent)
        collected.extend(parse_rss_or_atom(raw, source, keywords=source.get("keywords")))

    elif stype == "github_search":
        min_stars = int(source.get("min_stars", 0))
        sort = source.get("sort", "updated")
        gh_headers = {"Accept": "application/vnd.github+json"}
        token = os.environ.get("GITHUB_TOKEN")
        if token:
            gh_headers["Authorization"] = f"Bearer {token}"
        for query in source.get("queries", []):
            full_q = f"{query} pushed:>={cutoff_date}"
            params = urllib.parse.urlencode({"q": full_q, "sort": sort, "order": "desc", "per_page": max_items})
            url = f"https://api.github.com/search/repositories?{params}"
            data = json.loads(http_get_bytes(url, user_agent, headers=gh_headers).decode("utf-8"))
            collected.extend(parse_github_search(data, source, min_stars=min_stars))

    elif stype == "arxiv":
        max_results = int(source.get("max_results", max_items))
        for query in source.get("queries", []):
            params = urllib.parse.urlencode(
                {
                    "search_query": query,
                    "sortBy": "submittedDate",
                    "sortOrder": "descending",
                    "max_results": max_results,
                }
            )
            url = f"https://export.arxiv.org/api/query?{params}"
            raw = http_get_bytes(url, user_agent)
            collected.extend(parse_arxiv_atom(raw, source))

    else:
        raise ValueError(f"Unsupported source type: {stype}")

    # Deduplicate within the same source by URL while preserving order
    unique: list[ScoutItem] = []
    seen_urls: set[str] = set()
    for item in collected:
        if item.url not in seen_urls:
            seen_urls.add(item.url)
            unique.append(item)
    return unique[:max_items]


def render_digest_markdown(
    date_str: str,
    track: str,
    region_filter: str,
    items_by_source: list[tuple[dict[str, Any], list[ScoutItem], str | None]],
) -> str:
    total_new = sum(len(items) for _, items, _ in items_by_source)
    regions_covered = sorted({src.get("region", "global") for src, _, _ in items_by_source})
    lines: list[str] = [
        "---",
        f'title: "Scouting Feed Digest — {date_str}"',
        "type: feed-digest",
        f"track: {track}",
        f"region: {region_filter}",
        f"date: {date_str}",
        f"sources_polled: {len(items_by_source)}",
        f"new_items: {total_new}",
        "tags:",
        "  - inbox",
        "  - scout-digest",
        f"  - track-{track}",
        "---",
        "",
        f"# Scouting Feed Digest ({date_str})",
        "",
        f"- **Track:** `{track}` | **Region filter:** `{region_filter}`",
        f"- **Regions polled:** {', '.join(f'`{r}`' for r in regions_covered)} ({len(items_by_source)} sources)",
        f"- **New items discovered:** {total_new}",
        "- **Next step:** Check off items reviewed; promote high-signal startups/projects into `startups/profiles/` using the Opportunity Lens.",
        "",
    ]

    for source, items, error in items_by_source:
        region = source.get("region", "global")
        lines.append(f"## {source['name']} (`{source['track']}` · `{region}`)")
        if error:
            lines.append(f"> ⚠️ Feed fetch warning: `{error}`")
            lines.append("")
            continue
        if not items:
            lines.append("_No new matching items in this window._")
            lines.append("")
            continue
        for item in items:
            meta_parts: list[str] = []
            if item.published:
                meta_parts.append(item.published)
            if "points" in item.meta:
                meta_parts.append(f"{item.meta['points']} pts / {item.meta.get('comments', 0)} comments")
            if "stars" in item.meta:
                meta_parts.append(f"★ {item.meta['stars']} ({item.meta.get('language', 'n/a')})")
            if item.meta.get("authors"):
                meta_parts.append(item.meta["authors"])
            meta_str = f" — {' · '.join(meta_parts)}" if meta_parts else ""
            lines.append(f"- [ ] [{item.title}]({item.url}){meta_str}")
            if item.meta.get("hn_url") and item.meta["hn_url"] != item.url:
                lines.append(f"  - Discussion: [HN thread]({item.meta['hn_url']})")
            if item.summary:
                lines.append(f"  - {item.summary}")
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def load_seen(seen_path: Path) -> set[str]:
    if not seen_path.exists():
        return set()
    try:
        data = json.loads(seen_path.read_text(encoding="utf-8"))
        return set(data.get("urls", []))
    except (json.JSONDecodeError, OSError):
        return set()


def save_seen(seen_path: Path, urls: set[str]) -> None:
    seen_path.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "updated_at": dt.datetime.now(dt.timezone.utc).isoformat(),
        "urls": sorted(urls),
    }
    seen_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def run_self_test() -> int:
    """Verify all parsers and Markdown rendering offline using synthetic fixtures."""
    src_hn = {"id": "test-hn", "name": "HN Test", "track": "startups", "region": "global"}
    hn_items = parse_hn_algolia(
        {
            "hits": [
                {
                    "title": "Show HN: ESP32-S3 3D-printed AI label reader",
                    "url": "https://example.com/reader",
                    "objectID": "12345",
                    "points": 42,
                    "num_comments": 11,
                    "created_at": "2026-12-15T10:00:00Z",
                },
                {
                    "title": "Low score post",
                    "url": "https://example.com/low",
                    "objectID": "99999",
                    "points": 1,
                },
            ]
        },
        src_hn,
        min_points=5,
    )
    assert len(hn_items) == 1 and hn_items[0].meta["points"] == 42

    src_rss = {"id": "test-rss", "name": "RSS Test", "track": "startups", "region": "europe"}
    rss_xml = b"""<?xml version="1.0"?>
    <rss version="2.0"><channel>
      <item>
        <title>Custom ESP32 PCB in a 3D Printed Case</title>
        <link>https://example.com/esp32-case</link>
        <description>&lt;p&gt;TinyML sensor pod for local shops.&lt;/p&gt;</description>
        <pubDate>Tue, 15 Dec 2026 12:00:00 GMT</pubDate>
      </item>
      <item>
        <title>Pull The Chain, Stop the Train</title>
        <link>https://example.com/train</link>
        <description>Military railway history.</description>
      </item>
    </channel></rss>"""
    rss_items = parse_rss_or_atom(rss_xml, src_rss, keywords=["ai", "esp32", "pcb"])
    assert len(rss_items) == 1 and "TinyML sensor pod" in rss_items[0].summary

    src_gh = {"id": "test-gh", "name": "GitHub Test", "track": "github", "region": "global"}
    gh_items = parse_github_search(
        {
            "items": [
                {
                    "full_name": "maker/esp32-ai-badge",
                    "html_url": "https://github.com/maker/esp32-ai-badge",
                    "description": "Open-source assistive badge",
                    "stargazers_count": 120,
                    "language": "C++",
                    "pushed_at": "2026-12-16T00:00:00Z",
                }
            ]
        },
        src_gh,
        min_stars=15,
    )
    assert len(gh_items) == 1 and gh_items[0].meta["stars"] == 120

    src_arxiv = {"id": "test-arxiv", "name": "arXiv Test", "track": "literature", "region": "global"}
    arxiv_xml = b"""<?xml version="1.0" encoding="UTF-8"?>
    <feed xmlns="http://www.w3.org/2005/Atom">
      <entry>
        <id>http://arxiv.org/abs/2612.00001</id>
        <published>2026-12-14T18:00:00Z</published>
        <title>LLM-Assisted PCB Synthesis for Edge Microcontrollers</title>
        <summary>Automated schematic and enclosure co-design.</summary>
        <author><name>A. Researcher</name></author>
      </entry>
    </feed>"""
    arxiv_items = parse_arxiv_atom(arxiv_xml, src_arxiv)
    assert len(arxiv_items) == 1 and arxiv_items[0].meta["authors"] == "A. Researcher"

    md = render_digest_markdown(
        "2026-12-16",
        "all",
        "all",
        [
            (src_hn, hn_items, None),
            (src_rss, rss_items, None),
            (src_gh, gh_items, None),
            (src_arxiv, arxiv_items, None),
        ],
    )
    assert "new_items: 4" in md
    assert "(`startups` · `europe`)" in md
    assert "maker/esp32-ai-badge" in md
    print("Self-test passed: HN, RSS/Atom (word-boundary), GitHub, arXiv parsers and Markdown digest rendering OK.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Crow automated global tech scouting feed harvester.")
    parser.add_argument("--track", choices=["startups", "github", "literature", "all"], default="startups")
    parser.add_argument(
        "--region",
        default="all",
        help="Filter by region tag (e.g. all, global, north-america, europe, asia-china, asia-japan-korea, india, latam, mena-africa)",
    )
    parser.add_argument("--config", type=Path, default=DEFAULT_CONFIG)
    parser.add_argument("--output", type=Path, default=DEFAULT_INBOX)
    parser.add_argument("--days", type=int, default=None, help="Lookback window in days")
    parser.add_argument("--workers", type=int, default=6, help="Parallel fetch workers")
    parser.add_argument("--dry-run", action="store_true", help="Print digest to stdout without writing files")
    parser.add_argument("--no-dedupe", action="store_true", help="Ignore inbox/.seen.json deduplication")
    parser.add_argument("--self-test", action="store_true", help="Run offline parser self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    cfg = json.loads(args.config.read_text(encoding="utf-8"))
    lookback_days = args.days if args.days is not None else int(cfg.get("default_lookback_days", 14))
    max_items = int(cfg.get("max_items_per_source", 8))
    user_agent = cfg.get("user_agent", "CrowTechScout/1.1")

    selected_sources = [
        s
        for s in cfg.get("sources", [])
        if (args.track == "all" or s.get("track") == args.track)
        and (args.region == "all" or s.get("region", "global") == args.region)
    ]
    if not selected_sources:
        print(f"No sources configured for track='{args.track}', region='{args.region}'.", file=sys.stderr)
        return 1

    seen_path = args.output / SEEN_FILENAME
    seen_urls = set() if args.no_dedupe else load_seen(seen_path)

    def _run_one(src: dict[str, Any]) -> tuple[dict[str, Any], list[ScoutItem], str | None]:
        try:
            return (src, fetch_source(src, lookback_days=lookback_days, max_items=max_items, user_agent=user_agent), None)
        except (urllib.error.URLError, TimeoutError, ET.ParseError, json.JSONDecodeError, OSError, ValueError) as exc:
            return (src, [], str(exc))

    raw_results: list[tuple[dict[str, Any], list[ScoutItem], str | None]] = []
    with concurrent.futures.ThreadPoolExecutor(max_workers=max(1, args.workers)) as pool:
        futures = [pool.submit(_run_one, src) for src in selected_sources]
        for fut in futures:
            raw_results.append(fut.result())

    newly_seen: set[str] = set()
    results: list[tuple[dict[str, Any], list[ScoutItem], str | None]] = []
    for src, items, err in raw_results:
        if err:
            results.append((src, [], err))
            continue
        fresh = [it for it in items if it.url not in seen_urls and it.url not in newly_seen]
        for it in fresh:
            newly_seen.add(it.url)
        results.append((src, fresh, None))

    today = dt.date.today().isoformat()
    digest_md = render_digest_markdown(today, args.track, args.region, results)

    if args.dry_run:
        print(digest_md)
        return 0

    args.output.mkdir(parents=True, exist_ok=True)
    parts = [today, "feed-digest"]
    if args.track != "startups":
        parts.append(args.track)
    if args.region != "all":
        parts.append(args.region)
    out_file = args.output / f"{'-'.join(parts)}.md"
    out_file.write_text(digest_md, encoding="utf-8")

    if not args.no_dedupe and newly_seen:
        save_seen(seen_path, seen_urls | newly_seen)

    print(f"Wrote {out_file} ({len(newly_seen)} new items across {len(selected_sources)} sources).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
