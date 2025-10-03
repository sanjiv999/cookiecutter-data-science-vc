from datetime import datetime, timedelta, timezone

from journal_digest.articles import Article
from journal_digest.config import PrioritizationConfig
from journal_digest.prioritizer import ArticlePrioritizer


def make_article(title: str, summary: str, days_ago: int) -> Article:
    published = datetime.now(timezone.utc) - timedelta(days=days_ago)
    return Article(
        identifier=title,
        title=title,
        summary=summary,
        published=published,
        link="https://example.com",
        source="Test Journal",
    )


def test_prioritizer_orders_by_recency_and_keywords():
    config = PrioritizationConfig(keywords=["trial"], recency_weight=1.0, keyword_weight=3.0)
    prioritizer = ArticlePrioritizer(config)
    recent = make_article("A", "Randomised trial", 1)
    old = make_article("B", "Observational study", 60)

    prioritised = prioritizer.prioritise([old, recent])

    assert prioritised[0].identifier == "A"
    assert prioritised[0].score > prioritised[1].score
