# Agentic CTI

An agentic threat intelligence system that orchestrates specialised sub-agents to answer complex CTI queries. A managing `CodeAgent` (powered by [smolagents](https://github.com/huggingface/smolagents)) coordinates three domain agents — OpenCTI, OSINT, and Wikipedia — selecting and delegating to whichever combination is needed to answer the task.

```
Managing Agent
├── OpenCTI Agent     — structured CTI: threat actors, TTPs, malware, reports
├── OSINT Agent       — CVE/NVD, CISA KEV, AlienVault OTX
└── Wikipedia Agent   — background context on threat actors and techniques
```

Agent configurations and model selections are managed via [Hydra](https://hydra.cc), making it straightforward to sweep across models and architectures for evaluation.

## Building and Running the Project

### Prerequisites

- Docker
- Python 3.11

### Environment Variables

Before running the project, you need to set the following environment variables. You can create a `.env` file in the root of the project to store these variables.

- `OPENCTI_URL`: The URL of your OpenCTI instance.
- `OPENCTI_TOKEN`: The token for the OpenCTI API.
- `ALIENVAULT_API_KEY`: Your API key for AlienVault OTX.
- `OPENROUTER_API_KEY`: Your API key for OpenRouter (used to access LLMs).

Example `.env` file:

```
OPENCTI_URL=http://localhost:8080
OPENCTI_TOKEN=your_opencti_token
ALIENVAULT_API_KEY=your_alienvault_api_key
OPENROUTER_API_KEY=your_llm_api_key
```

### Running with Docker

The easiest way to run the project is with Docker.

1. Build the Docker image:

    ```bash
    docker build -t threat-intel-agent .
    ```

2. Run the Docker container:

    ```bash
    docker run -p 7861:7861 --env-file .env threat-intel-agent
    ```

The Gradio UI will be available at `http://localhost:7861`.

### Running Locally

1. Install the required Python packages:

    ```bash
    pip install -r requirements.txt
    ```

2. Run the dashboard:

    ```bash
    python dashboard.py
    ```

The Gradio UI will be available at `http://localhost:7861`.


## Running Evaluations

Tasks are defined in `task.txt` (one per line). Each run saves a JSON result to `results/` containing the model name, agent name, raw output, and quality scores.

Run a single configuration (defaults to `qwen_2.5_coder` + `managing_agent`):

```bash
python evaluations.py
```

Sweep all model × agent combinations in parallel:

```bash
python evaluations.py --multirun
```

The sweep covers `{qwen_235b, qwen_2.5_coder, deepseek_r1}` × `{managing_agent, all_task_agent, opencti, osint, wikipedia}`. Sweep configuration is in `conf/validation.yaml`.

Each result includes a `scores` block with heuristic quality signals (markdown structure, recommendation content, threat actor mentions) to support comparison across runs.

## Running Tests

```bash
pytest tests/
```

## Project Structure

- `agents.py`: Agent factory — creates simple, all-in-one, and managing agent configurations.
- `dashboard.py`: Gradio UI entry point.
- `evaluations.py`: Evaluation harness; runs tasks against agent/model combinations and scores outputs.
- `Dockerfile`: Container build.
- `requirements.txt`: Python dependencies.
- `conf/`: Hydra configuration files (model library, agent library, sweep parameters).
- `tools/`: OpenCTI, OSINT, and utility tools available to agents.
- `tests/`: Unit tests for tools and agent logic.
