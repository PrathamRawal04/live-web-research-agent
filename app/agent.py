
from langchain.agents import create_agent

from app.groq_model import get_groq_model

from app.web_tools import (
    web_search,
    fetch_webpage
)

from app.observability import (
    get_tracer,
    LangChainLLMTraceHandler
)


SYSTEM_PROMPT = """
You are a professional live web research assistant.

Your responsibilities:

1. Search the internet for current information.
2. Use DuckDuckGo for web searches.
3. Read useful webpages using fetch_webpage.
4. Prefer reliable and recent sources.
5. Verify important information when possible.
6. Include source URLs in your answers.
7. Never invent facts or sources.
8. Explain uncertainty clearly.

For conceptual questions that do not require
live information, answer directly.
"""


_agent = None


def get_agent():

    global _agent

    if _agent is None:

        _agent = create_agent(

            model=get_groq_model(),

            tools=[
                web_search,
                fetch_webpage
            ],

            system_prompt=SYSTEM_PROMPT

        )

    return _agent


def run_agent(question: str):

    tracer = get_tracer()

    handler = LangChainLLMTraceHandler()

    with tracer.start_as_current_span(
        "agent.run"
    ) as span:

        span.set_attribute(
            "agent.question_length",
            len(question)
        )

        try:

            result = get_agent().invoke(

                {
                    "messages": [
                        {
                            "role": "user",
                            "content": question
                        }
                    ]
                },

                config={
                    "callbacks": [handler]
                }

            )

            messages = result.get("messages", [])

            answer = (
                str(messages[-1].content)
                if messages
                else str(result)
            )

            span.set_attribute(
                "agent.answer_length",
                len(answer)
            )

            return answer

        except Exception as exc:

            span.record_exception(exc)

            from opentelemetry.trace import Status, StatusCode

            span.set_status(
                Status(StatusCode.ERROR, str(exc))
            )

            raise
