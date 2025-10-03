# Journal Digest

Journal Digest is a command line toolkit that collects recent scholarship from
journal RSS feeds and PubMed searches that use MeSH terms. The harvested
articles are prioritised using configurable heuristics and passed to an AI
command line client (for example an [MCP](https://modelcontextprotocol.io/)
implementation) to produce a curated reading list and a synopsis of the state
of the science.

## Key features

- **Flexible configuration** – define your own set of journal RSS feeds,
  PubMed MeSH queries, and prioritisation weights in a single YAML file.
- **PubMed integration** – retrieve recent items for each query using the
  official E-Utilities API.
- **AI assisted synthesis** – forward prioritised articles to any CLI that
  accepts JSON over STDIN (such as `mcp run ...`) to produce summaries.
- **Reproducible outputs** – results are persisted as structured JSON and
  Markdown summaries inside the `reports/` directory.

## Getting started

1. Clone the repository and install the package in an isolated environment:

   ```bash
   python -m venv .venv
   source .venv/bin/activate
   pip install -r requirements-dev.txt
   pip install -e .
   ```

2. Copy the example configuration and tailor it to your needs:

   ```bash
   cp examples/config.sample.yml config.yml
   ```

   - Provide the RSS feeds you care about under `rss_feeds`.
   - Specify MeSH-driven PubMed queries under `pubmed_queries`.
   - Configure the AI CLI command under `ai_client.command`. For MCP-based
     stacks this could look like `mcp run openai gpt-4o`.

3. Run the pipeline:

   ```bash
   journal-digest --config config.yml
   ```

   The command prints a JSON payload to stdout and writes the prioritised
   articles to `reports/articles.json`. If `ai_client` is configured the
   generated summary is stored in `reports/summary.md`.

### Dry runs

Use `--dry-run` to skip the AI summarisation step while still collecting and
prioritising the latest articles:

```bash
journal-digest --config config.yml --dry-run --output-format markdown
```

### Configuration reference

See [`examples/config.sample.yml`](examples/config.sample.yml) for a complete
set of configuration options along with inline documentation.

## Development

- Install dev tooling with `pip install -r requirements-dev.txt`.
- Format the code with `ruff format src tests`.
- Run static checks with `ruff check src tests`.
- Execute the unit tests with `pytest`.
- Contributions are welcome via pull requests.

## License

This project is released under the terms of the MIT License. See
[LICENSE](LICENSE) for details.
