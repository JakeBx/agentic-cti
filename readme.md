# Threat Intelligence Agent

This project provides a threat intelligence agent that can be used to query various sources for information about threats, vulnerabilities, and other security-related topics. The agent is built using the `smolagents` library and can be accessed through a Gradio UI.

## Building and Running the Project

### Prerequisites

- Docker
- Python 3.11

### Environment Variables

Before running the project, you need to set the following environment variables. You can create a `.env` file in the root of the project to store these variables.

- `OPENCTI_URL`: The URL of your OpenCTI instance.
- `OPENCTI_TOKEN`: The token for the OpenCTI API.
- `ALIENVAULT_API_KEY`: Your API key for AlienVault OTX.
- `API_KEY`: Your API key for the LLM. The project defaults to using OpenRouter, but you can configure it to use other providers.

Example `.env` file:

```
OPENCTI_URL=http://localhost:8080
OPENCTI_TOKEN=your_opencti_token
ALIENVAULT_API_KEY=your_alienvault_api_key
API_KEY=your_llm_api_key
```

### Running with Docker

The easiest way to run the project is with Docker.

1.  Build the Docker image:

    ```bash
    docker build -t threat-intel-agent .
    ```

2.  Run the Docker container:

    ```bash
    docker run -p 7861:7861 --env-file .env threat-intel-agent
    ```

The Gradio UI will be available at `http://localhost:7861`.

### Running Locally

1.  Install the required Python packages:

    ```bash
    pip install -r requirements.txt
    ```

2.  Run the dashboard:

    ```bash
    python dashboard.py
    ```

The Gradio UI will be available at `http://localhost:7861`.


## Running the Evaluations

Run the LLM configurations with:

    ```bash
    python evaluations.py --multirun
    ```

This will run on all available CPUs. Should be fine.

## Project Structure

- `agents.py`: Contains the code for creating the agent and its tools.
- `dashboard.py`: The entry point for the Gradio UI.
- `Dockerfile`: The Dockerfile for building the project.
- `requirements.txt`: The Python dependencies for the project.
- `conf/`: Contains the Hydra configuration files.
- `tools/`: Contains the tools that the agent can use.
- `tests/`: Contains the tests for the project.