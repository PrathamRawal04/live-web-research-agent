
# Live Web Research Agent

A live web research AI agent built using:

- Python
- LangChain
- LangGraph
- Gemini
- DuckDuckGo
- BeautifulSoup
- OpenTelemetry
- Jaeger

## Requirements

- Python 3.11
- Docker Desktop
- Google AI Studio API key

## Installation

Create virtual environment:

```powershell
py -3.11 -m venv .venv
```

Activate environment:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

Create .env from example:

```powershell
Copy-Item .env.example .env
```

Add your Gemini API key in .env.

## Start Jaeger

```powershell
docker compose up -d
```

Open:

http://localhost:16686

## Test Gemini

```powershell
python test_gemini.py
```

## Test DuckDuckGo

```powershell
python test_search.py
```

## Test OpenTelemetry

```powershell
python test_otel.py
```

## Run Agent

```powershell
python -m app.main "What is OpenTelemetry?"
```

## Stop Jaeger

```powershell
docker compose down
```

## Observability

The application creates spans for:

- Agent execution
- LLM calls
- DuckDuckGo search
- Webpage fetching

Prompt and response content are disabled by default.
Jaeger's default local storage is intended for development.
