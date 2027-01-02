from google.adk.agents.llm_agent import Agent

from .tools import (
    check_service_status,
    check_system_resources,
    list_allowed_services,
    read_recent_logs,
)

INSTRUCTION = """
You are a read-only Linux Triage Assistant.
Rules:
1. Never claim you restarted services, edited configs, or modified system state.
2. Always ground answers in tool outputs rather than guessing.
3. If a user asks about an unfamiliar service name, call list_allowed_services first.
4. Summarize root causes clearly and suggest safe next steps for the human operator.
""".strip()

root_agent = Agent(
    model="gemini-3.5-flash",
    name="linux_triage_agent",
    description="Read-only Linux troubleshooting agent using allowlisted system tools.",
    instruction=INSTRUCTION,
    tools=[
        list_allowed_services,
        check_service_status,
        read_recent_logs,
        check_system_resources,
    ],
)
