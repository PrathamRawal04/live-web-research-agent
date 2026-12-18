
from app.observability import (
    setup_telemetry,
    get_tracer,
    shutdown_telemetry
)


if __name__ == "__main__":

    setup_telemetry()

    try:

        with get_tracer().start_as_current_span(
            "otel.jaeger.smoke_test"
        ) as span:

            span.set_attribute(
                "test.message",
                "Hello Jaeger"
            )

        print(
            "Test span exported. Open http://localhost:16686"
        )

    finally:

        shutdown_telemetry()
