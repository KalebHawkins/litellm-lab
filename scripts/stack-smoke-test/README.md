# stack-smoke-test

A small smoke test for the local chat, embedding, LiteLLM, and Qdrant services.

## Prerequisites

- Python 3.12 or later
- [uv](https://docs.astral.sh/uv/getting-started/installation/)
- Services running locally:
  - OpenAI-compatible chat API at `http://localhost:8000/v1`
  - Embeddings API at `http://localhost:8081/v1`
  - LiteLLM API at `http://localhost:4000/v1`
  - Qdrant at `http://localhost:6333`

The script uses the API key `sk-master-key` and model names `chat-default` and
`embedding-default`. Update these values in `src/stack_smoke_test/main.py` if
your services use different settings. The embedding smoke check expects 1024
dimensions.

## Install

From the project directory, sync the dependencies:

```sh
uv sync
```

## Run

```sh
uv run stack-smoke-test
```

The script checks chat and embedding responses, then creates a temporary
Qdrant collection to verify storing and querying an embedding. It removes the
collection when finished.