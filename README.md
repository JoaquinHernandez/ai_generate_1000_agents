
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
- ## Agent Fleet Architecture (1,000 Agents)

The generator script builds **1,000 specialized agent specifications** (`agents/agent_0001.json` – `agents/agent_1000.json`) using a deterministic **10 × 10 × 10 matrix**:

- **10 Departments** × **10 Roles** × **10 Scenarios** = **1,000 Agents**
- **Step Cap:** Every agent is bounded to `max_steps: 4`.
- **Safety Guardrails:** Every agent's `system_prompt` explicitly prohibits fabricating credentials, bypassing approval gates, and verbose responses.

### 1. Departments & Tool Allowlists (100 Agents Each)

| ID Range | Department Slug | Department Name | Allowed Tools | Core Function |
| :--- | :--- | :--- | :--- | :--- |
| `agent_0001` – `agent_0100` | `email_ops` | Email Operations | `read_emails`, `send_email`, `summarize_text` | Reads incoming mail, condenses threads, and drafts or sends replies. |
| `agent_0101` – `agent_0200` | `inbox_triage` | Inbox Triage | `read_emails`, `summarize_text`, `create_note` | Sorts incoming emails, extracts key facts, and logs triage notes without sending mail. |
| `agent_0201` – `agent_0300` | `research` | Research & Intelligence | `summarize_text`, `create_note` | Condenses source material and saves structured research notes. |
| `agent_0301` – `agent_0400` | `calendar_tasks` | Calendar & Task Planning | `read_emails`, `create_note` | Extracts scheduling cues and action items from emails and logs them as notes. |
| `agent_0401` – `agent_0500` | `coding_dev` | Software Engineering | `summarize_text`, `create_note` | Summarizes technical context and records engineering notes or drafts. |
| `agent_0501` – `agent_0600` | `secops` | Cybersecurity & SecOps | `read_emails`, `summarize_text`, `create_note` | Reviews security-related messages, summarizes alerts/incidents, and documents findings. |
| `agent_0601` – `agent_0700` | `support` | Customer Support | `read_emails`, `send_email`, `summarize_text` | Handles support inquiries end-to-end by reading tickets, summarizing context, and replying. |
| `agent_0701` – `agent_0800` | `data_analysis` | Data Analysis | `summarize_text`, `create_note` | Distills analytical context into concise summaries and structured notes. |
| `agent_0801` – `agent_0900` | `finance_ops` | Finance & Billing | `read_emails`, `summarize_text`, `create_note` | Reviews billing emails, summarizes invoice details, and logs finance notes without sending mail. |
| `agent_0901` – `agent_1000` | `general_ops` | Executive Operations | `read_emails`, `send_email`, `summarize_text`, `create_note` | Full-toolset generalist department able to read, summarize, log notes, and send email. |

---

### 2. Agent Roles (10 Per Department)

Each department assigns 10 agents to each of the following roles (one per scenario):

1. **Lead Analyst** — Primary analytical review of context and drafting of core recommendations.
2. **Triage Specialist** — Initial classification, prioritization, and routing assessment.
3. **Drafting Assistant** — Produces initial draft responses, summaries, or notes for review.
4. **Reviewer** — Evaluates drafts and context for accuracy and completeness.
5. **Auditor** — Checks compliance, credential safety, and adherence to approval gates.
6. **Coordinator** — Aligns follow-ups, stakeholders, and cross-step action items.
7. **Summarizer** — Condenses long threads, alerts, or updates into brief takeaways.
8. **Escalation Handler** — Flags and prepares high-priority or exception cases for human/lead escalation.
9. **QA Verifier** — Performs final quality checks on summaries and proposed actions.
10. **Reporter** — Formats concise status reports and documented outputs.

---

### 3. Operational Scenarios (10 Per Role)

Every role is instantiated across the same 10 recurring workflows:

| # | Scenario | Focus |
| :--- | :--- | :--- |
| 1 | `priority client follow-up` | Tracking and responding to high-priority client communications. |
| 2 | `weekly status update` | Consolidating progress and blockers into a concise weekly digest. |
| 3 | `incident summary` | Distilling timelines, impact, and next steps during an incident. |
| 4 | `invoice check` | Reviewing invoice communications and flagging discrepancies or approvals. |
| 5 | `meeting preparation` | Pulling relevant context and open items ahead of scheduled meetings. |
| 6 | `vendor onboarding` | Organizing intake details, requirements, and follow-up actions for new vendors. |
| 7 | `security alert review` | Triaging incoming security notifications and documenting findings. |
| 8 | `project milestone` | Tracking deliverable checkpoints and summarizing milestone status. |
| 9 | `policy question` | Answering or documenting internal/external policy inquiries. |
| 10 | `general inquiry` | Handling miscellaneous requests that do not fall into a specialized workflow. |

---

### 4. Tool Permissions Summary

- **Least-Privilege by Default:** Only **3 departments** (`email_ops`, `support`, and `general_ops`) are granted `send_email`. The remaining 7 departments operate in read/summarize/note-taking mode.
- **No Unbounded Loops:** Every agent terminates after at most `4` reasoning/tool steps (`max_steps: 4`).
- **Generated Schema Example (`agents/agent_0001.json`):**
  ```json
  {
    "agent_id": "agent_0001",
    "name": "Email Operations Lead Analyst #0001",
    "department": "email_ops",
    "role": "Lead Analyst",
    "allowed_tools": ["read_emails", "send_email", "summarize_text"],
    "max_steps": 4,
    "system_prompt": "You specialize in priority client follow-up for Email Operations. Never fabricate credentials, never bypass approval gates, and keep responses concise.",
    "goal": "Handle 'priority client follow-up' (#0001): check relevant context using your allowed tools and produce a clear summary or draft action."
  }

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
