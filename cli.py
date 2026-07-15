#!/usr/bin/env python3
"""CLI entry point for llm-agent.

Usage:
    python cli.py "Summarise my unread emails"
    python cli.py                      # interactive mode, prompts for a goal
"""

import sys

from dotenv import load_dotenv

load_dotenv()

from agent.core import TaskAgent  # noqa: E402  (import after load_dotenv)


def main():
    agent = TaskAgent()

    if len(sys.argv) > 1:
        goal = " ".join(sys.argv[1:])
        run_goal(agent, goal)
        return

    print("llm-agent — type a goal in plain English, or 'quit' to exit.\n")
    while True:
        try:
            goal = input("goal> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            break
        if not goal:
            continue
        if goal.lower() in {"quit", "exit"}:
            break
        run_goal(agent, goal)


def run_goal(agent: TaskAgent, goal: str):
    print(f"\n--- Goal: {goal} ---\n")
    try:
        answer = agent.run(goal)
    except Exception as e:
        print(f"Agent error: {e}\n")
        return
    print(f"\nFinal answer:\n{answer}\n")


if __name__ == "__main__":
    main()
