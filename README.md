# multi-agent-chat

Multiple Claude agents collaborating and handing off tasks inside **one shared
conversation loop**. Each agent has a role and persona; control passes via an
explicit `HANDOFF: <Name>` protocol until an agent declares `DONE`.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env        # add ANTHROPIC_API_KEY
python multi_agent_chat.py
```

## Usage

```python
from multi_agent_chat import Agent, Conversation

researcher = Agent("Researcher", "Gather facts and constraints.")
writer     = Agent("Writer", "Draft using the Researcher's notes.")
critic     = Agent("Critic", "Critique; say DONE when solid.")

convo = Conversation([researcher, writer, critic], start="Researcher")
print(convo.run("Write a tagline for a privacy-first browser"))
```

## Design

- **Shared transcript** — every agent sees the full conversation so far.
- **Handoff protocol** — `HANDOFF: <Name>` routes control; falls back to
  round-robin if no valid handoff is given.
- **Termination** — first `DONE` or `max_turns` ends the loop.

Model: `claude-sonnet-4-20250514`.

## License

MIT
