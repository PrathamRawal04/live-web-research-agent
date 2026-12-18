
from urllib.parse import urlparse

import requests

from bs4 import BeautifulSoup
from ddgs import DDGS

from langchain_core.tools import tool

from app.observability import get_tracer


@tool
def web_search(query: str) -> str:
    """Search the live internet using DuckDuckGo."""

    tracer = get_tracer()

    with tracer.start_as_current_span(
        "tool.duckduckgo_search"
    ) as span:

        span.set_attribute(
            "search.query",
            query[:500]
        )

        try:

            results = DDGS().text(
                query,
                max_results=5
            )

            rows = []

            for result in results or []:

                title = result.get("title", "")
                body = result.get("body", "")
                url = result.get("href", "")

                rows.append(
                    f"Title: {title}\n"
                    f"Snippet: {body}\n"
                    f"URL: {url}"
                )

            span.set_attribute(
                "search.result_count",
                len(rows)
            )

            if not rows:
                return "No search results found."

            return "\n\n".join(rows)

        except Exception as exc:

            span.record_exception(exc)

            from opentelemetry.trace import Status, StatusCode

            span.set_status(
                Status(StatusCode.ERROR, str(exc))
            )

            return f"Search failed: {exc}"


@tool
def fetch_webpage(url: str) -> str:
    """Fetch a webpage and extract its readable text."""

    tracer = get_tracer()

    with tracer.start_as_current_span(
        "tool.fetch_webpage"
    ) as span:

        parsed = urlparse(url)

        if parsed.scheme not in ("http", "https") or not parsed.netloc:

            return "Please provide a valid HTTP or HTTPS URL."

        span.set_attribute(
            "url.domain",
            parsed.netloc
        )

        try:

            response = requests.get(
                url,
                timeout=15,
                headers={
                    "User-Agent": "Mozilla/5.0"
                }
            )

            response.raise_for_status()

            soup = BeautifulSoup(
                response.text,
                "html.parser"
            )

            for tag in soup([
                "script",
                "style",
                "nav",
                "footer",
                "header",
                "noscript"
            ]):

                tag.decompose()

            page_text = " ".join(
                soup.get_text(" ").split()
            )

            span.set_attribute(
                "http.status_code",
                response.status_code
            )

            span.set_attribute(
                "webpage.extracted_chars",
                len(page_text)
            )

            return (
                page_text[:12000]
                if page_text
                else "No readable text found."
            )

        except Exception as exc:

            span.record_exception(exc)

            from opentelemetry.trace import Status, StatusCode

            span.set_status(
                Status(StatusCode.ERROR, str(exc))
            )

            return f"Page fetch failed: {exc}"
