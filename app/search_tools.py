
import os
from ddgs import DDGS
from langchain.tools import tool

from app.observability import tracer


@tool
def duckduckgo_search(query: str) -> str:
    """
    Search the internet using DuckDuckGo.

    Use this tool whenever the user asks about:
    - Latest news
    - Current events
    - Recent technology updates
    - Live information
    - Current comparisons
    """

    with tracer.start_as_current_span(
        "tool.duckduckgo_search"
    ) as span:

        span.set_attribute("search.query", query)

        max_results = int(
            os.getenv("MAX_SEARCH_RESULTS", "5")
        )

        with DDGS() as ddgs:
            results = list(
                ddgs.text(
                    query,
                    max_results=max_results
                )
            )

        output = []

        for i, result in enumerate(results, 1):
            title = result.get("title", "")
            url = result.get("href", "")
            snippet = result.get("body", "")

            output.append(
                f"Result {i}\n"
                f"Title: {title}\n"
                f"URL: {url}\n"
                f"Information: {snippet}"
            )

        span.set_attribute(
            "search.result_count",
            len(output)
        )

        return "\n\n".join(output) or "No results found."
