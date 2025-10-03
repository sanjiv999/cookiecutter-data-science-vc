"""Configuration loading for the journal digest pipeline."""
from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Dict, List, Optional, Sequence

import json

try:
    import yaml
except ImportError:  # pragma: no cover - optional dependency
    yaml = None


@dataclass(slots=True)
class RSSFeedConfig:
    """Configuration for a single journal RSS feed."""

    name: str
    url: str
    limit: Optional[int] = None
    tags: List[str] = field(default_factory=list)


@dataclass(slots=True)
class PubMedQueryConfig:
    """Configuration for a PubMed MeSH-based query."""

    mesh_terms: List[str]
    journal: Optional[str] = None
    additional_query: Optional[str] = None
    retmax: int = 25


@dataclass(slots=True)
class AIClientConfig:
    """Configuration for the AI command line client."""

    command: Sequence[str]
    model: Optional[str] = None
    environment: Dict[str, str] = field(default_factory=dict)
    max_tokens: int = 2000
    temperature: float = 0.2
    system_prompt: Optional[str] = None


@dataclass(slots=True)
class PrioritizationConfig:
    """Parameters controlling the heuristic prioritisation."""

    keywords: List[str] = field(default_factory=list)
    recency_half_life_days: float = 14.0
    keyword_weight: float = 2.0
    recency_weight: float = 1.0
    source_weights: Dict[str, float] = field(default_factory=dict)


@dataclass(slots=True)
class ProjectConfig:
    """Top-level configuration for the pipeline."""

    rss_feeds: List[RSSFeedConfig] = field(default_factory=list)
    pubmed_queries: List[PubMedQueryConfig] = field(default_factory=list)
    ai_client: Optional[AIClientConfig] = None
    prioritization: PrioritizationConfig = field(default_factory=PrioritizationConfig)
    output_dir: Path = Path("reports")

    @staticmethod
    def from_mapping(mapping: Dict) -> "ProjectConfig":
        rss = [RSSFeedConfig(**feed) for feed in mapping.get("rss_feeds", [])]
        queries = [PubMedQueryConfig(**query) for query in mapping.get("pubmed_queries", [])]
        ai_client = None
        if mapping.get("ai_client"):
            ai_client = AIClientConfig(**mapping["ai_client"])
        prioritization = PrioritizationConfig(**mapping.get("prioritization", {}))
        output_dir = Path(mapping.get("output_dir", "reports"))
        return ProjectConfig(
            rss_feeds=rss,
            pubmed_queries=queries,
            ai_client=ai_client,
            prioritization=prioritization,
            output_dir=output_dir,
        )


def load_config(path: Path) -> ProjectConfig:
    """Load the project configuration from a YAML or JSON file."""
    with Path(path).open("r", encoding="utf-8") as handle:
        if yaml is not None:
            data = yaml.safe_load(handle)
        else:
            try:
                data = json.load(handle)
            except json.JSONDecodeError as exc:  # pragma: no cover - handled at runtime
                raise RuntimeError(
                    "PyYAML is not installed and the configuration is not valid JSON."
                ) from exc
    if not isinstance(data, dict):
        raise ValueError("Configuration file must contain a mapping at the top level")
    return ProjectConfig.from_mapping(data)
