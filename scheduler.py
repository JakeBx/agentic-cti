"""
Scheduled threat intelligence briefing runner.

Reads schedule definitions from conf/schedules.yaml and runs each briefing
on its configured cron expression. Output is saved as markdown files to the
configured output_dir.

Usage:
    python scheduler.py

Environment variables required (same as dashboard.py):
    OPENROUTER_API_KEY, OPENCTI_URL, OPENCTI_TOKEN, ALIENVAULT_API_KEY
"""

import logging
import os
from datetime import datetime, timezone
from pathlib import Path

import hydra
from apscheduler.schedulers.blocking import BlockingScheduler
from omegaconf import DictConfig, OmegaConf

from agents import create_agent, create_llm_model

log = logging.getLogger(__name__)


def _run_briefing(cfg: DictConfig, schedule: DictConfig) -> None:
    """Executes a single scheduled briefing and writes the result to a file."""
    name = schedule.name
    log.info("Running scheduled briefing: %s", name)

    model_cfg = cfg.model_lib[schedule.model]
    model = create_llm_model(model_id=model_cfg.id, api_key=cfg.api_key)

    # Temporarily override agent_name so create_agent picks the right config
    agent_cfg = OmegaConf.merge(cfg, {"agent_name": schedule.agent})
    agent = create_agent(agent_cfg, model)

    result = agent.run(schedule.task)

    output_dir = Path(cfg.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    timestamp = datetime.now(timezone.utc).strftime("%Y%m%d-%H%M%S")
    filename = output_dir / f"{timestamp}-{name}.md"
    filename.write_text(result, encoding="utf-8")
    log.info("Briefing saved to %s", filename)


@hydra.main(version_base=None, config_path="conf", config_name="schedules")
def main(cfg: DictConfig) -> None:
    schedules = cfg.get("schedules", [])
    if not schedules:
        log.warning("No schedules defined in conf/schedules.yaml — nothing to run.")
        return

    scheduler = BlockingScheduler(timezone="UTC")

    for schedule in schedules:
        cron_parts = schedule.cron.split()
        if len(cron_parts) != 5:
            log.error("Invalid cron expression for '%s': %s", schedule.name, schedule.cron)
            continue

        minute, hour, day, month, day_of_week = cron_parts
        scheduler.add_job(
            _run_briefing,
            trigger="cron",
            kwargs={"cfg": cfg, "schedule": schedule},
            minute=minute,
            hour=hour,
            day=day,
            month=month,
            day_of_week=day_of_week,
            id=schedule.name,
            name=schedule.name,
            misfire_grace_time=300,
        )
        log.info("Scheduled '%s' with cron: %s", schedule.name, schedule.cron)

    log.info("Scheduler started. %d job(s) registered. Press Ctrl+C to stop.", len(scheduler.get_jobs()))
    try:
        scheduler.start()
    except (KeyboardInterrupt, SystemExit):
        log.info("Scheduler stopped.")


if __name__ == "__main__":
    main()
