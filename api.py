"""
FastAPI REST interface for agentic-cti.

Exposes the agent system over HTTP so SIEM/SOAR platforms and automation pipelines
can query threat intelligence without the Gradio UI.

Endpoints:
    POST /query           — Submit a task; returns a job ID immediately (async)
    GET  /results/{id}    — Poll for results by job ID
    GET  /health          — Liveness check

Usage:
    uvicorn api:app --host 0.0.0.0 --port 8000

Environment variables required:
    OPENROUTER_API_KEY, OPENCTI_URL, OPENCTI_TOKEN, ALIENVAULT_API_KEY
"""

import asyncio
import logging
import os
import uuid
from datetime import datetime, timezone
from typing import Any, Dict, Optional

from dotenv import load_dotenv
from fastapi import FastAPI, HTTPException
from omegaconf import OmegaConf
from pydantic import BaseModel

from agents import create_agent, create_llm_model

load_dotenv()
log = logging.getLogger(__name__)

app = FastAPI(
    title="Agentic CTI API",
    description="REST interface for the agentic threat intelligence platform.",
    version="1.0.0",
)

# In-memory job store — replace with Redis or a database for multi-process deployments
_jobs: Dict[str, Dict[str, Any]] = {}

# Load the dashboard config once at startup so agents can be created per request
_cfg = OmegaConf.load(os.path.join(os.path.dirname(__file__), "conf", "dashboard.yaml"))
# Resolve env vars embedded in the config
OmegaConf.resolve(_cfg)


# ---------------------------------------------------------------------------
# Request / Response schemas
# ---------------------------------------------------------------------------

class QueryRequest(BaseModel):
    task: str
    agent: str = "managing_agent"
    model: str = "ms_ds_r1"


class QueryResponse(BaseModel):
    id: str
    status: str
    message: str


class ResultResponse(BaseModel):
    id: str
    status: str
    task: Optional[str] = None
    agent: Optional[str] = None
    model: Optional[str] = None
    result: Optional[str] = None
    submitted_at: Optional[str] = None
    completed_at: Optional[str] = None
    error: Optional[str] = None


# ---------------------------------------------------------------------------
# Background task runner
# ---------------------------------------------------------------------------

async def _execute_job(job_id: str, request: QueryRequest) -> None:
    """Runs the agent in a thread pool so it doesn't block the event loop."""
    try:
        model_id = _cfg.model_lib[request.model].id
        api_key = _cfg.api_key

        # Merge requested agent name into config for create_agent
        job_cfg = OmegaConf.merge(_cfg, {"agent_name": request.agent})

        def _run() -> str:
            model = create_llm_model(model_id=model_id, api_key=api_key)
            agent = create_agent(job_cfg, model)
            return agent.run(request.task)

        loop = asyncio.get_event_loop()
        result = await loop.run_in_executor(None, _run)

        _jobs[job_id].update({
            "status": "completed",
            "result": result,
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
        log.info("Job %s completed.", job_id)

    except Exception as exc:
        _jobs[job_id].update({
            "status": "failed",
            "error": str(exc),
            "completed_at": datetime.now(timezone.utc).isoformat(),
        })
        log.exception("Job %s failed: %s", job_id, exc)


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------

@app.get("/health")
def health() -> Dict[str, str]:
    """Liveness check."""
    return {"status": "ok"}


@app.post("/query", response_model=QueryResponse, status_code=202)
async def submit_query(request: QueryRequest) -> QueryResponse:
    """
    Submit a threat intelligence task to the agent system.

    The task runs asynchronously. Poll GET /results/{id} to retrieve the output.

    - **task**: Natural-language question or instruction for the agent.
    - **agent**: Agent configuration name from conf/dashboard.yaml (default: managing_agent).
    - **model**: Model name from the model_lib in conf/dashboard.yaml (default: ms_ds_r1).
    """
    if request.agent not in _cfg.agent_lib:
        raise HTTPException(status_code=400, detail=f"Unknown agent '{request.agent}'. "
                            f"Valid agents: {list(_cfg.agent_lib.keys())}")
    if request.model not in _cfg.model_lib:
        raise HTTPException(status_code=400, detail=f"Unknown model '{request.model}'. "
                            f"Valid models: {list(_cfg.model_lib.keys())}")

    job_id = str(uuid.uuid4())
    _jobs[job_id] = {
        "id": job_id,
        "status": "running",
        "task": request.task,
        "agent": request.agent,
        "model": request.model,
        "result": None,
        "error": None,
        "submitted_at": datetime.now(timezone.utc).isoformat(),
        "completed_at": None,
    }

    asyncio.create_task(_execute_job(job_id, request))

    return QueryResponse(id=job_id, status="running",
                         message=f"Job submitted. Poll GET /results/{job_id} for output.")


@app.get("/results/{job_id}", response_model=ResultResponse)
def get_result(job_id: str) -> ResultResponse:
    """
    Retrieve the result of a previously submitted query.

    **status** values:
    - `running`   — agent is still executing
    - `completed` — result is available in the `result` field
    - `failed`    — execution failed; see the `error` field
    """
    job = _jobs.get(job_id)
    if job is None:
        raise HTTPException(status_code=404, detail=f"Job '{job_id}' not found.")
    return ResultResponse(**job)
