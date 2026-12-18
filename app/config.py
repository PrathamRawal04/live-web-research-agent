
import os
from dotenv import load_dotenv

load_dotenv()


def required_env(name: str) -> str:

    value = os.getenv(name, "").strip()

    if not value:
        raise RuntimeError(
            f"Missing {name}. Add it to your .env file."
        )

    return value


# Groq configuration

GROQ_MODEL = os.getenv(
    "GROQ_MODEL",
    "llama-3.3-70b-versatile"
)


# OpenTelemetry configuration

OTEL_SERVICE_NAME = os.getenv(
    "OTEL_SERVICE_NAME",
    "live-web-research-agent"
)

OTEL_EXPORTER_OTLP_ENDPOINT = os.getenv(
    "OTEL_EXPORTER_OTLP_ENDPOINT",
    "http://localhost:4318/v1/traces"
)

OTEL_CAPTURE_LLM_CONTENT = (
    os.getenv("OTEL_CAPTURE_LLM_CONTENT", "false").lower()
    == "true"
)
