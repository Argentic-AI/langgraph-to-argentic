"""AFTER: the same agent on Argentic. Same tools, same prompt, same task, same model.

    python after.py             # the first 4 tickets
    python after.py 8           # all 8; more repeats the same cases

Needs ARGENTIC_API_KEY (https://getargentic.com/platform) and the model you name:
ARGENTIC_MODEL_ID, ARGENTIC_MODEL_PROVIDER or ARGENTIC_MODEL_BASE_URL and MODEL_KEY (see README.md).
"""
import sys
import time

from argentic_ai import Argentic, model_from_env, run
from argentic_ai.langchain import from_langchain_tools  # converts your tools, nothing else

from tools import SYSTEM, TASK, Desk, make_tools, require_model_env


def main(tickets: int) -> None:
    require_model_env()
    client = Argentic(log=lambda s: None)
    if not client.api_key or not client.model_key:
        sys.exit("Set ARGENTIC_API_KEY and MODEL_KEY first (see README.md).")
    desk = Desk(tickets)
    agent, run_id = f"support-{int(time.time())}", f"queue-{int(time.time())}"  # a new agent each run

    result = run(
        client, agent=agent, run_id=run_id, task=TASK, system=SYSTEM,
        tools=from_langchain_tools(make_tools(desk)),   # your tools, unchanged
        model=model_from_env(), max_steps=500, log=lambda s: None,
    )

    print("reply:", result.reply)
    print(desk.outcome())


if __name__ == "__main__":
    main(int(sys.argv[1]) if len(sys.argv) > 1 else 4)
