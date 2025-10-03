"""End-to-end workflow for collecting and summarising journal content."""
from __future__ import annotations

from dataclasses import dataclass
import json
from pathlib import Path
from typing import Iterable, List, Optional

from .ai_cli import AIClient
from .articles import Article, deduplicate_articles
from .config import ProjectConfig
from .prioritizer import ArticlePrioritizer
from .pubmed import fetch_articles as fetch_pubmed_articles
from .rss import fetch_feed


@dataclass
class PipelineResult:
    articles: List[Article]
    ai_summary: Optional[str]


class Pipeline:
    """Coordinates the pipeline operations."""

    def __init__(self, config: ProjectConfig):
        self.config = config
        self.prioritizer = ArticlePrioritizer(config.prioritization)
        self.ai_client = AIClient(config.ai_client) if config.ai_client else None

    def collect_articles(self) -> List[Article]:
        collected: List[Article] = []
        for feed in self.config.rss_feeds:
            collected.extend(fetch_feed(feed))
        for query in self.config.pubmed_queries:
            collected.extend(fetch_pubmed_articles(query))
        return deduplicate_articles(collected)

    def prioritise(self, articles: Iterable[Article]) -> List[Article]:
        return self.prioritizer.prioritise(articles)

    def summarise(self, articles: Iterable[Article]) -> Optional[str]:
        if not self.ai_client:
            return None
        instructions = (
            "Produce a prioritised reading list with reasoning and a high-level overview "
            "of the state of the science highlighted by these articles."
        )
        return self.ai_client.analyze(articles, summary_instructions=instructions)

    def run(self) -> PipelineResult:
        articles = self.collect_articles()
        prioritised = self.prioritise(articles)
        summary = self.summarise(prioritised)
        return PipelineResult(articles=prioritised, ai_summary=summary)

    def write_outputs(self, result: PipelineResult) -> Path:
        output_dir = self.config.output_dir
        output_dir.mkdir(parents=True, exist_ok=True)
        articles_path = output_dir / "articles.json"
        articles_path.write_text(
            json.dumps([article.to_dict() for article in result.articles], indent=2, ensure_ascii=False),
            encoding="utf-8",
        )
        if result.ai_summary:
            summary_path = output_dir / "summary.md"
            summary_path.write_text(result.ai_summary, encoding="utf-8")
        return output_dir
