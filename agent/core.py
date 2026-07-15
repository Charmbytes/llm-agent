"""Core Agent: builds a LangChain LangGraph tool-calling agent."""

import os
from typing import Generator

from langchain.agents import create_agent

from agent.prompts import SYSTEM_PROMPT
from tools.calculator_tool import CALCULATOR_TOOLS
from tools.calendar_tool import CALENDAR_TOOLS
from tools.email_tool import EMAIL_TOOLS
from tools.file_tool import FILE_TOOLS
from tools.weather_tool import WEATHER_TOOLS
from tools.web_search_tool import WEB_SEARCH_TOOLS

DEFAULT_TOOLS = [
    *EMAIL_TOOLS,
    *WEB_SEARCH_TOOLS,
    *WEATHER_TOOLS,
    *CALCULATOR_TOOLS,
    *CALENDAR_TOOLS,
    *FILE_TOOLS,
]


def _build_llm():
    provider = os.getenv("LLM_PROVIDER", "anthropic").lower()

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=os.getenv("OPENAI_MODEL", "gpt-4o-mini"), temperature=0)

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"), temperature=0)

    from langchain_anthropic import ChatAnthropic
    return ChatAnthropic(model=os.getenv("ANTHROPIC_MODEL", "claude-sonnet-4-6"), temperature=0)


class TaskAgent:
    def __init__(self, tools=None, verbose=None, max_iterations=None):
        self.llm = _build_llm()
        self.tools = tools if tools is not None else DEFAULT_TOOLS
        self.verbose = (
            verbose if verbose is not None
            else os.getenv("AGENT_VERBOSE", "true").lower() == "true"
        )
        max_iter = max_iterations or int(os.getenv("AGENT_MAX_ITERATIONS", "10"))
        self.recursion_limit = max_iter * 2 + 2
        self.graph = create_agent(model=self.llm, tools=self.tools, system_prompt=SYSTEM_PROMPT)

    def run(self, goal: str, history: list[dict] | None = None) -> str:
        messages = list(history or []) + [{"role": "user", "content": goal}]
        config = {"recursion_limit": self.recursion_limit}
        result = self.graph.invoke({"messages": messages}, config=config)
        msgs = result["messages"]
        if self.verbose:
            self._print_transcript(msgs)
        final = msgs[-1]
        return getattr(final, "content", str(final))

    def stream_run(
        self, goal: str, history: list[dict] | None = None
    ) -> Generator[tuple[str, str], None, None]:
        """Yield (event_type, content) tuples as the agent works.

        event_type is one of: "tool_call", "tool_result", "answer"
        """
        messages = list(history or []) + [{"role": "user", "content": goal}]
        config = {"recursion_limit": self.recursion_limit}

        for chunk in self.graph.stream(
            {"messages": messages}, config=config, stream_mode="updates"
        ):
            for node, state in chunk.items():
                for msg in state.get("messages", []):
                    msg_type = getattr(msg, "type", "")

                    if msg_type == "ai":
                        tool_calls = getattr(msg, "tool_calls", None)
                        if tool_calls:
                            for tc in tool_calls:
                                args = ", ".join(
                                    f"{k}={v!r}" for k, v in tc["args"].items()
                                )
                                yield "tool_call", f"{tc['name']}({args})"
                        elif getattr(msg, "content", None):
                            yield "answer", msg.content

                    elif msg_type == "tool":
                        yield "tool_result", f"{getattr(msg, 'name', '?')}: {msg.content}"

    @staticmethod
    def _print_transcript(messages):
        for msg in messages:
            msg_type = getattr(msg, "type", "")
            if msg_type == "ai":
                tool_calls = getattr(msg, "tool_calls", None)
                if tool_calls:
                    for call in tool_calls:
                        print(f"> Action: {call['name']}({call['args']})")
                elif getattr(msg, "content", None):
                    print(f"> {msg.content}")
            elif msg_type == "tool":
                print(f"> Result ({getattr(msg, 'name', '?')}): {msg.content}")
