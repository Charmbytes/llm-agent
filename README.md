# llm-agent

A small task-automation agent built with [LangChain](https://python.langchain.com/). Give it a
plain-English goal — e.g. `"summarise my emails"` or `"find the weather in Mumbai and save it to a file"`
— and it plans and executes a sequence of tool calls to get it done.

Pure AI + automation: no fixed workflow. The LLM decides which tools to call, in what order, and
when it's finished.

## How it works

1. You give the agent a goal in plain English.
2. LangChain's tool-calling agent (`AgentExecutor`) sends the goal + available tool
   descriptions to an LLM.
3. The LLM picks a tool, the agent runs it, feeds the result back to the LLM, and repeats
   until the LLM decides the goal is done.
4. You get a final natural-language answer plus a transcript of every step taken.

```
   goal ─▶ LLM (planner) ─▶ tool call ─▶ tool result ─┐
                ▲                                      │
                └──────────── loop until done ─────────┘
                                │
                                ▼
                          final answer
```

## Project layout

```
llm-agent/
├── agent/
│   ├── core.py          # Agent class: builds & runs the LangChain AgentExecutor
│   └── prompts.py       # System prompt for the agent
├── tools/
│   ├── email_tool.py    # Mock inbox + "summarise emails" tool
│   ├── web_search_tool.py  # Mock web search tool
│   ├── calendar_tool.py # Mock calendar / scheduling tool
│   └── file_tool.py     # Real local file read/write tool
├── examples/
│   └── run_examples.py  # A few canned goals you can run immediately
├── cli.py                # `python cli.py "your goal here"`
├── requirements.txt
└── .env.example
```

## Setup

```bash
cd llm-agent
python -m venv .venv && source .venv/bin/activate   # optional but recommended
pip install -r requirements.txt
cp .env.example .env
# edit .env and add your API key
```

By default this uses Anthropic's Claude via `langchain-anthropic`. Set `LLM_PROVIDER=openai` in
`.env` to use OpenAI's `gpt-4o-mini` instead (requires `OPENAI_API_KEY`).

## Usage

```bash
# One-off goal from the command line
python cli.py "Summarise my unread emails and tell me which ones need a reply"

# Interactive mode
python cli.py

# Canned example goals
python examples/run_examples.py
```

Example session:

```
$ python cli.py "Summarise my emails and draft a reply to anything urgent"

> Thought: I should check the inbox first.
> Action: list_emails
> Action: summarize_emails
> Action: draft_reply(email_id="3")

Final answer:
You have 4 unread emails. One from your manager (Priya) needs a reply by EOD —
I've drafted a short response you can review below. The other three are
newsletters/FYI and don't need action.

Draft reply to Priya:
"Thanks for flagging this — I'll have the report to you by 5pm today."
```

## Adding your own tools

Tools live in `tools/` as plain LangChain `@tool`-decorated functions. To add one:

```python
# tools/my_tool.py
from langchain_core.tools import tool

@tool
def my_tool(argument: str) -> str:
    """One clear sentence describing what this tool does and when to use it."""
    return f"did something with {argument}"
```

Then register it in `agent/core.py`'s `DEFAULT_TOOLS` list. The LLM reads the docstring to decide
when to call it, so keep it specific.

## Notes

- `email_tool.py`, `web_search_tool.py`, and `calendar_tool.py` are **mocked** — they return
  realistic fake data so you can run the whole thing with zero external accounts. Swap in real
  API calls (Gmail API, SerpAPI/Tavily, Google Calendar API, etc.) when you're ready to go live.
- `file_tool.py` is real — it reads/writes files under the local `workspace/` folder that's
  created on first run.
- The agent has a max of 10 tool-call steps by default (`AGENT_MAX_ITERATIONS` in `.env`) to
  avoid infinite loops.
