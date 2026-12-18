
from opentelemetry import trace

from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider

from opentelemetry.sdk.trace.export import BatchSpanProcessor

from opentelemetry.exporter.otlp.proto.http.trace_exporter import (
    OTLPSpanExporter
)

from langchain_core.callbacks import BaseCallbackHandler

from app.config import (
    OTEL_SERVICE_NAME,
    OTEL_EXPORTER_OTLP_ENDPOINT,
    OTEL_CAPTURE_LLM_CONTENT
)


_provider = None


def setup_telemetry():

    global _provider

    if _provider is not None:
        return

    resource = Resource.create({
        "service.name": OTEL_SERVICE_NAME
    })

    provider = TracerProvider(
        resource=resource
    )

    exporter = OTLPSpanExporter(
        endpoint='http://localhost:4318/v1/traces'
    )

    processor = BatchSpanProcessor(exporter)

    provider.add_span_processor(processor)

    trace.set_tracer_provider(provider)

    _provider = provider


def get_tracer():

    setup_telemetry()

    return trace.get_tracer(
        "live-web-research-agent"
    )


class LangChainLLMTraceHandler(BaseCallbackHandler):

    def __init__(self):

        self.spans = {}

    def on_chat_model_start(
        self,
        serialized,
        messages,
        *,
        run_id,
        parent_run_id=None,
        tags=None,
        metadata=None,
        **kwargs
    ):

        span = get_tracer().start_span(
            "llm.chat"
        )

        span.set_attribute(
            "gen_ai.operation.name",
            "chat"
        )

        if metadata and metadata.get("ls_model_name"):

            span.set_attribute(
                "gen_ai.request.model",
                str(metadata["ls_model_name"])
            )

        if OTEL_CAPTURE_LLM_CONTENT:

            span.set_attribute(
                "gen_ai.prompt",
                str(messages)[:12000]
            )

        self.spans[str(run_id)] = span


    def on_llm_end(
        self,
        response,
        *,
        run_id,
        parent_run_id=None,
        **kwargs
    ):

        span = self.spans.pop(
            str(run_id),
            None
        )

        if span is None:
            return

        try:

            generations = getattr(
                response,
                "generations",
                []
            )

            if generations:

                message = getattr(
                    generations[0][0],
                    "message",
                    None
                )

                usage = (
                    getattr(message, "usage_metadata", None)
                    if message else None
                )

                if usage:

                    for key in (
                        "input_tokens",
                        "output_tokens",
                        "total_tokens"
                    ):

                        if key in usage:

                            span.set_attribute(
                                f"gen_ai.usage.{key}",
                                int(usage[key])
                            )

                if OTEL_CAPTURE_LLM_CONTENT and message:

                    span.set_attribute(
                        "gen_ai.completion",
                        str(message.content)[:12000]
                    )

        finally:

            span.end()


    def on_llm_error(
        self,
        error,
        *,
        run_id,
        parent_run_id=None,
        **kwargs
    ):

        span = self.spans.pop(
            str(run_id),
            None
        )

        if span:

            from opentelemetry.trace import Status, StatusCode

            span.record_exception(error)

            span.set_status(
                Status(
                    StatusCode.ERROR,
                    str(error)
                )
            )

            span.end()


def shutdown_telemetry():

    if _provider is not None:

        _provider.force_flush(
            timeout_millis=5000
        )

        _provider.shutdown()
