
import argparse

from app.agent import run_agent

from app.observability import (
    setup_telemetry,
    shutdown_telemetry
)


def main():

    parser = argparse.ArgumentParser(
        description="Live Web Research Agent"
    )

    parser.add_argument(
        "question",
        nargs="*"
    )

    args = parser.parse_args()

    question = " ".join(
        args.question
    ).strip()

    if not question:

        question = input(
            "Ask your research question: "
        ).strip()

    if not question:

        print("Please enter a question.")
        return

    setup_telemetry()

    try:

        print("\nResearching...\n")

        answer = run_agent(question)

        print(answer)

    finally:

        shutdown_telemetry()


if __name__ == "__main__":

    main()
