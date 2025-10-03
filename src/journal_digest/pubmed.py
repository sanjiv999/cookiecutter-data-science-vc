"""PubMed client for retrieving articles using MeSH terms."""
from __future__ import annotations

from datetime import datetime
from typing import Dict, Iterable, List, Optional

from .articles import Article
from .config import PubMedQueryConfig

EUTILS_BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils"


class PubMedError(RuntimeError):
    """Raised when a PubMed request fails."""


def _build_term(query: PubMedQueryConfig) -> str:
    mesh_terms = [f"{term}[MeSH Terms]" for term in query.mesh_terms]
    pieces = [" AND ".join(mesh_terms)] if mesh_terms else []
    if query.journal:
        pieces.append(f"{query.journal}[Journal]")
    if query.additional_query:
        pieces.append(f"({query.additional_query})")
    return " AND ".join(piece for piece in pieces if piece)


def _parse_pubdate(record: Dict[str, str]) -> Optional[datetime]:
    for key in ("pubdate", "sortpubdate", "epubdate"):
        value = record.get(key)
        if value:
            try:
                from dateutil import parser as date_parser  # type: ignore
            except ImportError as exc:  # pragma: no cover - handled at runtime
                raise ImportError("python-dateutil is required for PubMed date parsing") from exc
            try:
                return date_parser.parse(value)
            except (ValueError, TypeError, OverflowError):
                continue
    return None


def search(query: PubMedQueryConfig) -> List[str]:
    """Return a list of PubMed IDs that match the provided query."""
    term = _build_term(query)
    params = {
        "db": "pubmed",
        "term": term,
        "retmax": query.retmax,
        "retmode": "json",
        "sort": "pub date",
    }
    try:
        import requests
    except ImportError as exc:  # pragma: no cover - handled at runtime
        raise ImportError("requests is required to access the PubMed API") from exc

    response = requests.get(f"{EUTILS_BASE}/esearch.fcgi", params=params, timeout=30)
    if response.status_code != 200:
        raise PubMedError(f"PubMed search failed with status {response.status_code}: {response.text}")
    data = response.json()
    return data.get("esearchresult", {}).get("idlist", [])


def fetch_details(pmids: Iterable[str]) -> List[Dict[str, str]]:
    pmid_list = list(pmids)
    if not pmid_list:
        return []
    params = {
        "db": "pubmed",
        "retmode": "json",
        "id": ",".join(pmid_list),
        "version": "2.0",
    }
    try:
        import requests
    except ImportError as exc:  # pragma: no cover - handled at runtime
        raise ImportError("requests is required to access the PubMed API") from exc

    response = requests.get(f"{EUTILS_BASE}/esummary.fcgi", params=params, timeout=30)
    if response.status_code != 200:
        raise PubMedError(f"PubMed summary failed with status {response.status_code}: {response.text}")
    data = response.json()
    return list(data.get("result", {}).values())


def fetch_articles(query: PubMedQueryConfig) -> List[Article]:
    pmids = search(query)
    records = fetch_details(pmids)
    articles: List[Article] = []
    for record in records:
        if not isinstance(record, dict) or "uid" not in record:
            continue
        summary = record.get("elocationid") or record.get("sorttitle") or ""
        authors = record.get("authors")
        if isinstance(authors, list):
            names = []
            for author in authors:
                if isinstance(author, dict) and author.get("name"):
                    names.append(author["name"])
                elif isinstance(author, str):
                    names.append(author)
            authors = ", ".join(names) if names else None
        article = Article(
            identifier=str(record.get("uid")),
            title=record.get("title", "Untitled"),
            summary=record.get("summary", summary),
            published=_parse_pubdate(record),
            link=f"https://pubmed.ncbi.nlm.nih.gov/{record.get('uid')}/",
            source="PubMed",
            metadata={
                "journal": record.get("source"),
                "authors": authors,
            },
        )
        articles.append(article)
    return articles
