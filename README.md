# langgraph-to-argentic

Argentic is an engine that keeps AI agents accurate for hours and days. What they were told early stays in reach.

This repo is one small support agent written twice: as a LangChain/LangGraph loop (`before.py`) and on Argentic (`after.py`). Both use the same five tools, the same system prompt, the same task and the same model.

You keep your `@tool` functions and your system prompt. You drop the loop, checkpointer included, and Argentic runs the agent. If you like your graph, this repo is not for you. If your agent gets worse the longer it runs, read on.

## Before: a LangGraph loop

`before.py` builds the agent with LangChain's `create_agent`, which is a LangGraph graph underneath, and the transcript grows with every tool call:

```python
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI

llm = ChatOpenAI(model=os.environ["ARGENTIC_MODEL_ID"], base_url=os.environ["ARGENTIC_MODEL_BASE_URL"],
                 api_key=os.environ["MODEL_KEY"], temperature=0)
agent = create_agent(llm, make_tools(desk), system_prompt=SYSTEM)
out = agent.invoke({"messages": [("user", TASK)]}, {"recursion_limit": 500})
```

The default recursion limit is 25, which stops a long run, so the script raises it.

## After: the same tools on Argentic

`after.py` hands the same tools and the same prompt to `run()`:

```python
from argentic_ai import Argentic, model_from_env, run
from argentic_ai.langchain import from_langchain_tools

result = run(
    Argentic(),                                   # reads ARGENTIC_API_KEY and MODEL_KEY
    agent="support-agent", run_id="queue-1",
    task=TASK, system=SYSTEM,
    tools=from_langchain_tools(make_tools(desk)),  # your tools, unchanged
    model=model_from_env(),                        # the model you named in the environment
    max_steps=500,                                 # the default is 8 wakes
)
print(result.reply)
```

`from_langchain_tools` takes your LangChain tools as they are. `tools.py` is imported by both scripts and neither edits it.

## Run it

You need Python 3.10+, an Argentic key from https://getargentic.com/platform, and a model you choose yourself. That means its id, an OpenAI-compatible endpoint that serves it, and the key for that endpoint. Nothing in this repo picks a model for you. If a variable is missing, the scripts stop and list what they need.

```bash
git clone https://github.com/Argentic-AI/langgraph-to-argentic && cd langgraph-to-argentic
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
export ARGENTIC_API_KEY=aek_...
export ARGENTIC_MODEL_ID=your-model-id
export ARGENTIC_MODEL_BASE_URL=https://your-endpoint.example/v1
export MODEL_KEY=...                # the key for that endpoint
python before.py
python after.py
```

In fish:

```fish
python3 -m venv .venv; and source .venv/bin/activate.fish
pip install -r requirements.txt
set -x ARGENTIC_API_KEY aek_...
set -x ARGENTIC_MODEL_ID your-model-id
set -x ARGENTIC_MODEL_BASE_URL https://your-endpoint.example/v1
set -x MODEL_KEY ...
```

`after.py` also accepts `ARGENTIC_MODEL_PROVIDER` (a named endpoint) in place of `ARGENTIC_MODEL_BASE_URL`. Set one or the other, not both. `before.py` needs the base URL, because LangChain calls an OpenAI-compatible address directly.

`requirements.txt` installs the Argentic client straight from a pinned commit of [Argentic-AI/argentic-plugins](https://github.com/Argentic-AI/argentic-plugins). Each script takes a ticket count: `python before.py 8` works all eight tickets, and a larger number repeats the same cases under new ticket numbers. With four tickets, expect a few minutes, depending on the model and how busy its endpoint is.

Each script prints the reply and what your tools actually did (tickets closed, refunds, emails). Run `python -m unittest -v` for the offline checks, which need no keys.

## What to expect

Both scripts do the same work with the same tools, so you can compare what your tools actually did (tickets closed, refunds, emails). The demo is short on purpose and doesn't measure how an agent holds up over hours.

For that, see the research posts at https://getargentic.com/research. On OpenHaulBench, two held-out seeds scored 0.86 to 0.90, and a 14-day run scored 0.83, with the model, engine version and date next to each number. We wrote the benchmark, so the run files are public and you can check them.

## One difference to know about

With Argentic, a tool call is a request: your code runs the tool and the result goes to the model on the next wake. The system prompt says so in one sentence, and the model has to follow it. A weaker model may chain tool calls without waiting for their results, and guess the values it should have read. If yours does, use a stronger model.

## When not to switch

- Short sessions are simpler on a plain loop.
- Argentic runs the loop, so graph features such as branching nodes, a checkpointer and `interrupt()` do not carry over.
- Coding and filesystem agents are not what Argentic is for.
- Argentic is hosted only. The client libraries are MIT.

## Files

| File | What it is |
|---|---|
| `tools.py` | The five tools, the system prompt and the task. Imported by both. |
| `before.py` | The LangGraph loop. |
| `after.py` | The same agent on Argentic. |
| `test_tools.py` | Offline checks. |

MIT licensed.
