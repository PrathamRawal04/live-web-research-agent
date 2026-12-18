
from app.web_tools import web_search


if __name__ == "__main__":

    result = web_search.invoke({
        "query": "OpenTelemetry official documentation"
    })

    print(result)
