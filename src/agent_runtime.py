import asyncio
import json
import logging
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field, ValidationError

from src.llm_client import UnifiedLLMClient
from src.tools import SENSITIVE_TOOLS, TOOL_REGISTRY

logger = logging.getLogger("AgentRuntime")


class AgentDecision(BaseModel):
    thought: str = Field(..., description="Brief internal reasoning")
    status: str = Field(..., pattern="^(continue|done)$")
    action: Optional[str] = Field(default=None)
    arguments: Dict[str, Any] = Field(default_factory=dict)
    final_answer: Optional[str] = Field(default=None)


@dataclass
class AgentSpec:
    agent_id: str
    name: str
    department: str
    role: str
    system_prompt: str
    goal: str
    allowed_tools: List[str]
    max_steps: int = 4


@dataclass
class AIAgent:
    spec: AgentSpec
    llm: UnifiedLLMClient
    memory: List[Dict[str, str]] = field(default_factory=list)

    def _build_system_message(self) -> str:
        tools_str = ", ".join(self.spec.allowed_tools)
        return (
            f"You are {self.spec.name} ({self.spec.agent_id}), Department: {self.spec.department}, Role: {self.spec.role}.\n"
            f"{self.spec.system_prompt}\n"
            f"Allowed tools: [{tools_str}].\n"
            "Respond ONLY with valid JSON matching:\n"
            '{"thought": "...", "status": "continue"|"done", "action": "<tool_or_null>", '
            '"arguments": {...}, "final_answer": "<text_or_null>"}'
        )

    async def run(self) -> Dict[str, Any]:
        require_approval = os.getenv("REQUIRE_HUMAN_APPROVAL", "true").lower() == "true"
        self.memory = [
            {"role": "system", "content": self._build_system_message()},
            {"role": "user", "content": f"Goal: {self.spec.goal}"},
        ]

        for step in range(1, self.spec.max_steps + 1):
            try:
                raw = await self.llm.chat(self.memory)
                decision = AgentDecision.model_validate_json(raw)
            except (ValidationError, json.JSONDecodeError) as exc:
                logger.warning("%s step %d blocked_schema: %s", self.spec.agent_id, step, exc)
                return {"agent_id": self.spec.agent_id, "status": "blocked_schema"}
            except Exception as exc:
                logger.error("%s step %d error: %s", self.spec.agent_id, step, exc)
                return {"agent_id": self.spec.agent_id, "status": "error"}

            self.memory.append({"role": "assistant", "content": raw})

            if decision.status == "done":
                return {
                    "agent_id": self.spec.agent_id,
                    "department": self.spec.department,
                    "status": "completed",
                    "steps": step,
                    "answer": decision.final_answer,
                }

            # Strict per-agent least-privilege allowlist
            if (
                not decision.action
                or decision.action not in self.spec.allowed_tools
                or decision.action not in TOOL_REGISTRY
            ):
                return {
                    "agent_id": self.spec.agent_id,
                    "status": "blocked_tool",
                    "attempted": decision.action,
                }

            # Human-in-the-Loop gate for sensitive side-effects
            if require_approval and decision.action in SENSITIVE_TOOLS:
                return {
                    "agent_id": self.spec.agent_id,
                    "department": self.spec.department,
                    "status": "pending_approval",
                    "action": decision.action,
                    "arguments": decision.arguments,
                }

            try:
                fn = TOOL_REGISTRY[decision.action]
                observation = await asyncio.to_thread(fn, **decision.arguments)
            except Exception as exc:
                observation = f"Tool error: {exc}"

            self.memory.append(
                {"role": "user", "content": f"Tool '{decision.action}' output:\n{observation}"}
            )

        return {"agent_id": self.spec.agent_id, "status": "max_steps_reached"}
