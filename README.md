# litellm-lab

A local, GPU-backed LLM stack for testing chat, embeddings, LiteLLM, and vector
search.

## Stack

| Service | Host address | Purpose |
| --- | --- | --- |
| vLLM | `http://localhost:8000/v1` | `chat-default` (`Qwen/Qwen3-8B-AWQ`) |
| Text Embeddings Inference (TEI) | `http://localhost:8081/v1` | `embedding-default` (`Qwen/Qwen3-Embedding-0.6B`) |
| LiteLLM | `http://localhost:4000/v1` | Gateway for both configured models |
| Qdrant | `http://localhost:6333` | Vector database |

Model routing is configured in [litellm/config.yaml](litellm/config.yaml), and
the services and model IDs are set in `compose.yaml`. Model files download into
`models/` on first startup. Qdrant data persists in `qdrant/`.

The target GPU is an NVIDIA GeForce RTX 3060 with 12 GB VRAM. Both inference
services request GPU access, so monitor available VRAM while they are running.

## Prerequisites

- Podman and a Compose provider (`podman-compose` works with `podman compose`)
- For GPU inference, an NVIDIA GPU and NVIDIA Container Toolkit configured in
  the Podman machine
- [uv](https://docs.astral.sh/uv/getting-started/installation/) and Python 3.12+
  to run the smoke test

## Windows Podman setup

Install Podman, Python, and a Compose provider:

```powershell
winget install -e --id RedHat.Podman
winget install -e --id Python.Python.3.12
py -3.12 -m pip install podman-compose

podman --version
podman-compose --version
```

Recent Podman versions provide `podman compose`, which delegates to an
installed Compose provider. Podman Desktop can install a provider from
**Settings > Resources**.

Configure NVIDIA GPU access inside the Podman machine. Open its VM shell:

```powershell
podman machine ssh
```

Run these commands inside the machine:

```sh
curl -fsSL https://nvidia.github.io/libnvidia-container/stable/rpm/nvidia-container-toolkit.repo |
  sudo tee /etc/yum.repos.d/nvidia-container-toolkit.repo >/dev/null
sudo dnf install -y nvidia-container-toolkit
sudo nvidia-ctk cdi generate --output=/etc/cdi/nvidia.yaml
nvidia-ctk cdi list
```

Exit the VM shell, then verify GPU access from Windows PowerShell:

```powershell
podman run --rm `
  --device nvidia.com/gpu=all `
  nvidia/cuda:12.8.0-base-ubuntu22.04 `
  nvidia-smi
```

## Start the stack

From the repository root:

```sh
podman compose up -d
podman compose ps
```

The first startup can take a while while model files download and load. Follow
model service startup with `podman compose logs -f vllm tei`.

LiteLLM is configured with the local master key `sk-master-key`.

## Run the smoke test

```sh
cd scripts/stack-smoke-test
uv sync
uv run stack-smoke-test
```

The smoke test checks chat and embedding APIs, then stores and queries an
embedding in a temporary Qdrant collection.

## Stop the stack

From the repository root:

```sh
podman compose down
```

This leaves the model cache and Qdrant data in their local directories.