
# AI Agent 1000 Swarm

A security-hardened, vendor-agnostic **1,000 AI Agent** framework built in Python (`asyncio` + `httpx` + `pydantic`). Supports **OpenAI, Anthropic, Gemini, and local Ollama** with zero hardcoded secrets, strict schema validation, tool allowlisting, and Human-in-the-Loop (HITL) approval gates for external actions like sending emails.

<img width="1344" height="756" alt="image" src="https://github.com/user-attachments/assets/aee46694-d905-4748-ae55-5f92ce95679a" />


## Features
- **1,000 Unique Agents:** `generate_1000_agents.py` creates 1,000 specialized agent profiles (`agents/agent_0001.json` to `agent_1000.json`) across 10 operational departments and 100 distinct roles/tasks each.
- **Vendor-Agnostic:** Switch between `openai`, `anthropic`, `gemini`, or `ollama` via `.env`.
- **High Security Defaults:**
  - `.env` secret isolation + `.gitignore` protection
  - Strict Pydantic JSON schema validation (mitigates prompt-injection malformed execution)
  - Least-privilege tool allowlists per agent
  - Human-in-the-Loop approval gate (`REQUIRE_HUMAN_APPROVAL=true`) before sending emails
  - `DRY_RUN=true` enabled by default
- **Real Email Integration:** Standard-library SSL IMAP (read-only inbox fetching) and SSL SMTP (sending).

## Quick Start
```bash
git clone <your-repo-url>
cd ai-agent-1000-swarm
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

cp .env.example .env
# Edit .env with your LLM vendor/model/API key

# Step 1: Generate all 1,000 agent definition files
python generate_1000_agents.py

# Step 2: Run the swarm (defaults to DRY_RUN=true)
python run_swarm.py --limit 1000
