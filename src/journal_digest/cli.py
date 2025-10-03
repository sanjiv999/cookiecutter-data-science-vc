"""Command line interface for the journal digest pipeline."""
from __future__ import annotations

import argparse
import json
from pathlib import Path
from typing import Any, Dict

from .config import ProjectConfig, load_config
from .pipeline import Pipeline


def _build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Summarise journal content with AI support")
    parser.add_argument(
        "--config",
        type=Path,
        required=True,
        help="Path to the YAML configuration file",
    )
    parser.add_argument(
        "--dry-run",
        action="store_true",
        help="Collect and score articles without running the AI summariser",
    )
    parser.add_argument(
        "--output-format",
        choices=["json", "markdown"],
        default="json",
        help="Print results to stdout in the requested format",
    )
    return parser


def _render_markdown(pipeline_result) -> str:
    sections = ["# Prioritised Articles\n"]
    for article in pipeline_result.articles:
        sections.append(article.to_prompt_block())
    if pipeline_result.ai_summary:
        sections.append("# AI Summary\n" + pipeline_result.ai_summary)
    return "\n".join(sections)


def _render_json(pipeline_result) -> str:
    payload: Dict[str, Any] = {
        "articles": [article.to_dict() for article in pipeline_result.articles],
        "summary": pipeline_result.ai_summary,
    }
    return json.dumps(payload, indent=2, ensure_ascii=False)


def main(argv: list[str] | None = None) -> int:
    parser = _build_parser()
    args = parser.parse_args(argv)
    config: ProjectConfig = load_config(args.config)
    if args.dry_run and config.ai_client:
        config = ProjectConfig(
            rss_feeds=config.rss_feeds,
            pubmed_queries=config.pubmed_queries,
            ai_client=None,
            prioritization=config.prioritization,
            output_dir=config.output_dir,
        )
    pipeline = Pipeline(config)
    result = pipeline.run()
    if not args.dry_run:
        pipeline.write_outputs(result)
    if args.output_format == "json":
        print(_render_json(result))
    else:
        print(_render_markdown(result))
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
