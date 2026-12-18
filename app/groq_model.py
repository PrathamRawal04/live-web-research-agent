
from functools import lru_cache

from langchain_groq import ChatGroq

from app.config import GROQ_MODEL, required_env


@lru_cache(maxsize=1)
def get_groq_model():

    model = ChatGroq(

        model=GROQ_MODEL,

        api_key=required_env("GROQ_API_KEY"),

        temperature=0.2,

        max_retries=2,

    )

    return model
