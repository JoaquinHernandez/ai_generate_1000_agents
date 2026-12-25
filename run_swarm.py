import argparse
import asyncio
import json
import logging
import os
from pathlib import Path
from typing import Dict, List

from dotenv import load_dotenv

from src.agent_runtime import AIAgent, AgentSpec
from src.llm_client import LLMConfig, UnifiedLLMClient

load_dotenv()

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger("RunSwarm")


def load_agents(agents_dir: Path, limit: int, llm: UnifiedLLMClient) -> List[AIAgent]:
    files = sorted(agents_dir.glob("agent_*.json"))[:limit]
    agents: List[AIAgent] = []
    for path in files:
        data = json.loads(path.read_text(encoding="utf-8"))
        agents.append(AIAgent(spec=AgentSpec(**data), llm=llm))
    return agents


def write_audit_log(results: List[Dict], path: Path) -> None:
    with path.open("w", encoding="utf-8") as f:
        for row in results:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


async def main() -> None:
    parser = argparse.ArgumentParser(description="Run the 1,000 AI Agent Swarm")
    parser.add_argument("--limit", type=int, default=1000, help="Number of agents to run (1-1000)")
    args = parser.parse_args()

    if LLMConfig.VENDOR != "ollama" and not LLMConfig.API_KEY:
        raise RuntimeError(f"LLM_API_KEY is required when LLM_VENDOR={LLMConfig.VENDOR}")

    max_conc = int(os.getenv("MAX_CONCURRENT_REQUESTS", "25"))
    audit_path = Path(os.getenv("AUDIT_LOG_PATH", "audit_log.jsonl"))
    agents_dir = Path("agents")

    if not any(agents_dir.glob("agent_*.json")):
        raise RuntimeError("No agent files found. Run: python generate_1000_agents.py")

    llm = UnifiedLLMClient(asyncio.Semaphore(max_conc))
    agents = load_agents(agents_dir, args.limit, llm)

    logger.info(
        "Starting %d agents | vendor=%s | model=%s | concurrency=%d",
        len(agents), LLMConfig.VENDOR, LLMConfig.MODEL, max_conc,
    )
    results = await asyncio.gather(*(agent.run() for agent in agents))
    write_audit_log(list(results), audit_path)

    completed = sum(1 for r in results if r["status"] == "completed")
    pending = sum(1 for r in results if r["status"] == "pending_approval")
    blocked = sum(1 for r in results if "blocked" in r["status"])
    logger.info(
        "Done: %d completed | %d pending_approval | %d blocked | audit=%s",
        completed, pending, blocked, audit_path,
    )


if __name__ == "__main__":
    asyncio.run(main())
