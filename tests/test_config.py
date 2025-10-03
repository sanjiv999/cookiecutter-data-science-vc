from pathlib import Path

import json

from journal_digest.config import load_config


def test_load_config(tmp_path: Path):
    config_path = tmp_path / "config.yml"
    payload = {
        "rss_feeds": [
            {"name": "Test Journal", "url": "https://example.com/rss", "limit": 5}
        ],
        "pubmed_queries": [
            {"mesh_terms": ["Cardiology"], "journal": "Test Journal", "retmax": 5}
        ],
        "ai_client": {
            "command": ["echo", "stub"],
            "model": "stub-model",
        },
    }
    config_path.write_text(json.dumps(payload), encoding="utf-8")

    config = load_config(config_path)

    assert config.rss_feeds[0].name == "Test Journal"
    assert config.pubmed_queries[0].mesh_terms == ["Cardiology"]
    assert config.ai_client is not None
