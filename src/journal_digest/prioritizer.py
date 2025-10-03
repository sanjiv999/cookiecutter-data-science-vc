"""Heuristic prioritisation of articles."""
from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime, timezone
from math import exp, log
from typing import Iterable, List

from .articles import Article
from .config import PrioritizationConfig


@dataclass
class ArticlePrioritizer:
    """Compute a priority score for a collection of articles."""

    config: PrioritizationConfig

    def _recency_score(self, article: Article) -> float:
        if not article.published:
            return 0.0
        now = datetime.now(timezone.utc)
        delta = now - article.published.astimezone(timezone.utc)
        half_life = max(self.config.recency_half_life_days, 0.1)
        decay_constant = log(2) / (half_life * 24 * 3600)
        return exp(-decay_constant * delta.total_seconds())

    def _keyword_score(self, article: Article) -> float:
        if not self.config.keywords or not article.summary:
            return 0.0
        summary_lower = article.summary.lower()
        title_lower = article.title.lower()
        hits = sum(1 for keyword in self.config.keywords if keyword.lower() in summary_lower or keyword.lower() in title_lower)
        return float(hits)

    def _source_weight(self, article: Article) -> float:
        return self.config.source_weights.get(article.source, 1.0)

    def score(self, article: Article) -> float:
        score = 0.0
        score += self.config.recency_weight * self._recency_score(article)
        score += self.config.keyword_weight * self._keyword_score(article)
        score *= self._source_weight(article)
        return score

    def prioritise(self, articles: Iterable[Article]) -> List[Article]:
        scored: List[Article] = []
        for article in articles:
            article.score = self.score(article)
            scored.append(article)
        scored.sort(key=lambda art: art.score or 0.0, reverse=True)
        return scored
