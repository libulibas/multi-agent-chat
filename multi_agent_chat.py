"""multi-agent-chat — several Claude agents collaborating in one loop.

Agents share a single running transcript. A coordinator decides who speaks
next; each agent can pass control with 'HANDOFF: <Name>' or end with 'DONE'.
"""
import os
import re

from anthropic import Anthropic
from dotenv import load_dotenv

load_dotenv()
MODEL = "claude-sonnet-4-20250514"
_client = None


def client() -> Anthropic:
    global _client
    if _client is None:
        _client = Anthropic(api_key=os.environ["ANTHROPIC_API_KEY"])
    return _client


class Agent:
    def __init__(self, name: str, persona: str):
        self.name = name
        self.system = (
            f"You are '{name}', one agent in a collaborating team. {persona}\n"
            "Keep turns short. To pass control, end with a line "
            "'HANDOFF: <AgentName>'. If the goal is fully met, end with 'DONE'."
        )

    def speak(self, goal: str, transcript: str) -> str:
        msg = client().messages.create(
            model=MODEL, max_tokens=700, system=self.system,
            messages=[{"role": "user",
                       "content": f"Goal: {goal}\n\nTranscript:\n{transcript}\n\n"
                                  f"Your turn ({self.name}):"}])
        return "".join(b.text for b in msg.content if b.type == "text").strip()


class Conversation:
    def __init__(self, agents: list[Agent], start: str, max_turns: int = 10):
        self.agents = {a.name: a for a in agents}
        self.current = start
        self.max_turns = max_turns

    def run(self, goal: str) -> str:
        transcript = ""
        for turn in range(self.max_turns):
            agent = self.agents[self.current]
            said = agent.speak(goal, transcript or "(conversation start)")
            print(f"\n=== {agent.name} (turn {turn+1}) ===\n{said}")
            transcript += f"\n{agent.name}: {said}\n"
            if re.search(r"\bDONE\b", said):
                break
            m = re.search(r"HANDOFF:\s*([A-Za-z_][\w]*)", said)
            self.current = (m.group(1) if m and m.group(1) in self.agents
                            else self._next_agent())
        return transcript

    def _next_agent(self) -> str:
        names = list(self.agents)
        return names[(names.index(self.current) + 1) % len(names)]


if __name__ == "__main__":
    researcher = Agent("Researcher", "Gather key facts and constraints.")
    writer = Agent("Writer", "Draft the deliverable using Researcher's notes.")
    critic = Agent("Critic", "Critique the draft; approve with DONE if solid.")
    convo = Conversation([researcher, writer, critic], start="Researcher",
                          max_turns=8)
    print(convo.run("Produce a 3-sentence pitch for an AI note-taking app"))
