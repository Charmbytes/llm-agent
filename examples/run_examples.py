#!/usr/bin/env python3
"""Run a handful of canned example goals through the agent, useful as a smoke test."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from dotenv import load_dotenv

load_dotenv()

from agent.core import TaskAgent  # noqa: E402

EXAMPLE_GOALS = [
    "Summarise my unread emails and tell me which ones need a reply",
    "Check my calendar for tomorrow and tell me if I have any conflicts",
    "Search the web for today's weather in Mumbai and save the result to weather.txt",
    "Draft a reply to Priya's email confirming I'll send the Q3 report by 5pm",
]


def main():
    agent = TaskAgent()
    for goal in EXAMPLE_GOALS:
        print("=" * 70)
        print(f"GOAL: {goal}")
        print("=" * 70)
        try:
            answer = agent.run(goal)
            print(f"\n>>> {answer}\n")
        except Exception as e:
            print(f"\n>>> Error: {e}\n")


if __name__ == "__main__":
    main()
