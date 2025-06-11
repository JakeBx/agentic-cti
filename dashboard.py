import hydra
from omegaconf import DictConfig
from smolagents import GradioUI
from agents import create_agent, create_llm_model

@hydra.main(version_base=None, config_path="conf", config_name="dashboard")
def main(cfg: DictConfig):
    model_cfg = cfg.model_lib[cfg.model_name]
    model = create_llm_model(model_cfg.id, cfg.api_key)
    agent = create_agent(cfg=cfg, model=model)
    GradioUI(agent=agent, reset_agent_memory=True).launch(server_name="0.0.0.0", share=cfg.share, server_port=7861)


if __name__=="__main__":
    main()