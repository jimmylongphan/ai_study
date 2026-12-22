from pathlib import Path

import anthropic


# Resolve the skill relative to this script, so it works from any directory.
skill_path = Path(__file__).resolve().parent / "status-report-skill" / "SKILL.md"
skill_instructions = skill_path.read_text(encoding="utf-8")

client = anthropic.Anthropic(
    base_url="http://localhost:11434",
    api_key="ollama",
)

activity_log = """09:12 Refactored the proposal sidebar
10:45 Held a kickoff meeting with Riverside Pavilion stakeholders
14:02 Added the fact-check route
15:30 MSA pending legal review"""

response = client.messages.create(
    model="qwen2.5-coder:7b",
    max_tokens=4096,
    system=skill_instructions,
    messages=[
        {
            "role": "user",
            "content": f"Generate the daily status report from this activity log:\n\n{activity_log}",
        }
    ],
)

for block in response.content:
    if block.type == "text":
        print(block.text)

print(f"\nStop reason: {response.stop_reason}")