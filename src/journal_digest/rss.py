"""Utilities for fetching and parsing journal RSS feeds."""
from __future__ import annotations

from datetime import datetime
from typing import Iterable, List

from .articles import Article
from .config import RSSFeedConfig


def _parse_datetime(value: str | None) -> datetime | None:
    if not value:
        return None
    try:
        from dateutil import parser as date_parser  # type: ignore
    except ImportError as exc:  # pragma: no cover - handled at runtime
        raise ImportError("python-dateutil is required to parse RSS timestamps") from exc
    try:
        return date_parser.parse(value)
    except (ValueError, TypeError, OverflowError):
        return None


def fetch_feed(feed: RSSFeedConfig) -> List[Article]:
    """Fetch a single RSS feed and convert entries to :class:`Article`."""
    try:
        import feedparser
    except ImportError as exc:  # pragma: no cover - handled at runtime
        raise ImportError("feedparser is required to collect RSS feeds") from exc

    parsed = feedparser.parse(feed.url)
    articles: List[Article] = []
    entries: Iterable = parsed.entries[: feed.limit] if feed.limit else parsed.entries
    for entry in entries:
        identifier = entry.get("id") or entry.get("guid") or entry.get("link") or entry.get("title")
        summary = entry.get("summary") or entry.get("description") or ""
        published = _parse_datetime(entry.get("published") or entry.get("updated"))
        article = Article(
            identifier=identifier,
            title=entry.get("title", "Untitled"),
            summary=summary,
            published=published,
            link=entry.get("link", ""),
            source=feed.name,
            metadata={
                "tags": feed.tags,
            },
        )
        articles.append(article)
    return articles
