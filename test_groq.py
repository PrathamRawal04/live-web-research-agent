
from app.groq_model import get_groq_model


if __name__ == "__main__":

    model = get_groq_model()

    response = model.invoke(
        "can you tell me the news around USA."
    )

    print("\nGroq Response:\n")

    print(response.content)

    print("\nResponse Metadata:\n")

    print(response.response_metadata)
