"""Integration with external AI command line tools."""
from __future__ import annotations

import json
import os
import subprocess
from typing import Iterable, Optional, Sequence

from .articles import Article
from .config import AIClientConfig


class AIClient:
    """Thin wrapper around an external AI CLI such as MCP."""

    def __init__(self, config: AIClientConfig):
        if not config.command:
            raise ValueError("AIClient requires a non-empty command")
        self._command: Sequence[str] = config.command
        self._config = config

    def _build_payload(self, articles: Iterable[Article], summary_instructions: Optional[str] = None) -> str:
        article_blocks = [article.to_prompt_block() for article in articles]
        payload = {
            "model": self._config.model,
            "max_tokens": self._config.max_tokens,
            "temperature": self._config.temperature,
            "system_prompt": self._config.system_prompt,
            "summary_instructions": summary_instructions,
            "articles_markdown": "\n\n".join(article_blocks),
        }
        return json.dumps(payload)

    def analyze(self, articles: Iterable[Article], summary_instructions: Optional[str] = None) -> str:
        """Send article data to the configured AI CLI and return its response."""
        payload = self._build_payload(articles, summary_instructions)
        env = os.environ.copy()
        env.update(self._config.environment)
        process = subprocess.run(
            list(self._command),
            input=payload,
            text=True,
            capture_output=True,
            env=env,
            check=False,
        )
        if process.returncode != 0:
            raise RuntimeError(
                "AI command failed with exit code "
                f"{process.returncode}: {process.stderr.strip()}"
            )
        return process.stdout.strip()
