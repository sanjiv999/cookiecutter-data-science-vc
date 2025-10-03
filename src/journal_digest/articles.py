"""Core data structures for journal article ingestion."""
from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any, Dict, Iterable, List, Optional


@dataclass(slots=True)
class Article:
    """Representation of a single scholarly article."""

    identifier: str
    title: str
    summary: str
    published: Optional[datetime]
    link: str
    source: str
    score: Optional[float] = None
    metadata: Dict[str, Any] = field(default_factory=dict)

    def to_dict(self) -> Dict[str, Any]:
        """Return a JSON-serialisable representation of the article."""
        return {
            "id": self.identifier,
            "title": self.title,
            "summary": self.summary,
            "published": self.published.isoformat() if self.published else None,
            "link": self.link,
            "source": self.source,
            "score": self.score,
            "metadata": self.metadata,
        }

    def to_prompt_block(self) -> str:
        """Render the article as a block of markdown for AI prompts."""
        published = self.published.isoformat() if self.published else "Unknown"
        header = f"### {self.title}\n"
        meta_lines = [f"- Source: {self.source}", f"- Published: {published}"]
        if self.score is not None:
            meta_lines.append(f"- Priority score: {self.score:.2f}")
        if self.link:
            meta_lines.append(f"- Link: {self.link}")
        if self.metadata:
            for key, value in self.metadata.items():
                meta_lines.append(f"- {key.title()}: {value}")
        meta = "\n".join(meta_lines)
        body = self.summary.strip() if self.summary else "No abstract available."
        return f"{header}{meta}\n\n{body}\n"


def deduplicate_articles(articles: Iterable[Article]) -> List[Article]:
    """Remove duplicates by identifier or title/link heuristics."""
    seen: Dict[str, Article] = {}
    for article in articles:
        key = article.identifier or article.link or article.title
        if key not in seen:
            seen[key] = article
    return list(seen.values())
