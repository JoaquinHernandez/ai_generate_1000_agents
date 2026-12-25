import json
from pathlib import Path

DEPARTMENTS = [
    ("email_ops", "Email Operations", ["read_emails", "send_email", "summarize_text"]),
    ("inbox_triage", "Inbox Triage", ["read_emails", "summarize_text", "create_note"]),
    ("research", "Research & Intelligence", ["summarize_text", "create_note"]),
    ("calendar_tasks", "Calendar & Task Planning", ["read_emails", "create_note"]),
    ("coding_dev", "Software Engineering", ["summarize_text", "create_note"]),
    ("secops", "Cybersecurity & SecOps", ["read_emails", "summarize_text", "create_note"]),
    ("support", "Customer Support", ["read_emails", "send_email", "summarize_text"]),
    ("data_analysis", "Data Analysis", ["summarize_text", "create_note"]),
    ("finance_ops", "Finance & Billing", ["read_emails", "summarize_text", "create_note"]),
    ("general_ops", "Executive Operations", ["read_emails", "send_email", "summarize_text", "create_note"]),
]

ROLES = [
    "Lead Analyst", "Triage Specialist", "Drafting Assistant", "Reviewer", "Auditor",
    "Coordinator", "Summarizer", "Escalation Handler", "QA Verifier", "Reporter",
]

SCENARIOS = [
    "priority client follow-up", "weekly status update", "incident summary", "invoice check",
    "meeting preparation", "vendor onboarding", "security alert review", "project milestone",
    "policy question", "general inquiry",
]


def main() -> None:
    out_dir = Path("agents")
    out_dir.mkdir(parents=True, exist_ok=True)

    count = 0
    for dept_idx, (dept_slug, dept_name, tools) in enumerate(DEPARTMENTS):
        for role_idx, role in enumerate(ROLES):
            for scen_idx, scenario in enumerate(SCENARIOS):
                count += 1
                agent_id = f"agent_{count:04d}"
                spec = {
                    "agent_id": agent_id,
                    "name": f"{dept_name} {role} #{count:04d}",
                    "department": dept_slug,
                    "role": role,
                    "allowed_tools": tools,
                    "max_steps": 4,
                    "system_prompt": (
                        f"You specialize in {scenario} for {dept_name}. "
                        "Never fabricate credentials, never bypass approval gates, "
                        "and keep responses concise."
                    ),
                    "goal": (
                        f"Handle '{scenario}' (#{count:04d}): check relevant context using your "
                        "allowed tools and produce a clear summary or draft action."
                    ),
                }
                (out_dir / f"{agent_id}.json").write_text(
                    json.dumps(spec, indent=2), encoding="utf-8"
                )

    print(f"Generated {count} agent files in ./{out_dir}/")


if __name__ == "__main__":
    main()
