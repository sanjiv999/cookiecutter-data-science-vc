from pathlib import Path
from typing import List

import json

from journal_digest.articles import Article
from journal_digest.config import load_config
from journal_digest.pipeline import Pipeline, PipelineResult


class StubAI:
    def __init__(self):
        self.calls: List[int] = []

    def analyze(self, articles, summary_instructions=None):
        self.calls.append(1)
        return "summary"


def test_pipeline_collects_and_prioritises(monkeypatch, tmp_path: Path):
    config_data = {
        "rss_feeds": [{"name": "Feed", "url": "https://example.com/rss"}],
        "pubmed_queries": [],
        "ai_client": None,
        "prioritization": {"keywords": ["keyword"]},
        "output_dir": str(tmp_path / "reports"),
    }
    config_path = tmp_path / "config.yml"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")
    config = load_config(config_path)

    stub_article = Article(
        identifier="1",
        title="Keyword rich article",
        summary="This abstract mentions keyword twice keyword.",
        published=None,
        link="https://example.com/article",
        source="Feed",
    )

    monkeypatch.setattr("journal_digest.pipeline.fetch_feed", lambda feed: [stub_article])
    monkeypatch.setattr("journal_digest.pipeline.fetch_pubmed_articles", lambda query: [])
    pipeline = Pipeline(config)
    result = pipeline.run()

    assert isinstance(result, PipelineResult)
    assert result.articles[0].title == "Keyword rich article"
    assert result.ai_summary is None


def test_pipeline_uses_ai_client(monkeypatch, tmp_path: Path):
    config_data = {
        "rss_feeds": [],
        "pubmed_queries": [],
        "ai_client": {"command": ["echo"], "model": "stub"},
        "output_dir": str(tmp_path / "reports"),
    }
    config_path = tmp_path / "config.yml"
    config_path.write_text(json.dumps(config_data), encoding="utf-8")
    config = load_config(config_path)

    stub_article = Article(
        identifier="1",
        title="Article",
        summary="Summary",
        published=None,
        link="https://example.com",
        source="Feed",
    )

    stub_ai = StubAI()
    monkeypatch.setattr("journal_digest.pipeline.fetch_feed", lambda feed: [stub_article])
    monkeypatch.setattr("journal_digest.pipeline.fetch_pubmed_articles", lambda query: [])
    monkeypatch.setattr("journal_digest.pipeline.AIClient", lambda *_: stub_ai)

    pipeline = Pipeline(config)
    result = pipeline.run()

    assert result.ai_summary == "summary"
    assert stub_ai.calls == [1]
