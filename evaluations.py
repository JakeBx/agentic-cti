import os
import dotenv
from datetime import datetime as dt
import json
import logging

import hydra
from omegaconf import DictConfig

from agents import create_agent, create_llm_model

dotenv.load_dotenv()

def score_output(result: str) -> dict:
    """
    Scores agent output on simple quality heuristics.
    Returns a dict of signal that can be compared across model/agent runs.
    """
    if not isinstance(result, str):
        return {"word_count": 0, "has_markdown_headers": False, "has_recommendations": False, "has_threat_actors": False}

    words = result.split()
    return {
        "word_count": len(words),
        "has_markdown_headers": result.count("\n#") > 0 or result.startswith("#"),
        "has_recommendations": any(kw in result.lower() for kw in ["recommend", "mitigat", "control", "action"]),
        "has_threat_actors": any(kw in result.lower() for kw in ["apt", "threat actor", "campaign", "intrusion"]),
    }


def get_tasks(filename="task.txt"):
    """Reads tasks from a file, one task per line."""
    with open(filename, "r") as f:
        return [line.strip() for line in f if line.strip()]
    

@hydra.main(version_base=None, config_path="conf", config_name="validation")
def run_validation(cfg: DictConfig):
    """
    Main function to run the validation script.
    It sets up configurations from hydra, creates agents, and runs tasks.
    """
    try:
        api_key = cfg.api_key
        if not api_key:
            raise ValueError("OPENROUTER_API_KEY environment variable not set or passed in config.")

        tasks = get_tasks(cfg.task_file)

        # Look up the model and agent configurations from the libraries
        model_cfg = cfg.model_lib[cfg.model_name]
        
        logging.info(f"--- Starting run for Model: {model_cfg.id}, Agent: {cfg.agent_name} ---")

        model = create_llm_model(model_cfg.id, api_key)
        agent = create_agent(cfg, model)
        
        for i, task in enumerate(tasks):
            fn = f"{i}-{cfg.model_name}-{agent.name}.json"
            if fn in os.listdir("results"):
                logging.info(f"task previously complete: {fn}")
                continue
            
            logging.info(f"--- Running task {i+1}/{len(tasks)} ---")
            logging.info(f"Task: {task}")
            
            result = agent.run(task)
            output = {
                "model": cfg.model_name,
                "agent": agent.name,
                "task": task,
                "result": result,
                "scores": score_output(result),
            }
            with open(f"results/{fn}", "w") as file:
                json.dump(output, file, indent=4)

            agent.memory.reset()

        logging.info("--- Validation run finished ---")

        return "Complete"
    except Exception as e:
        logging.error(f"Validation run failed: {e}", exc_info=True)
        return "Incomplete"


if __name__ == "__main__":
    run_validation()