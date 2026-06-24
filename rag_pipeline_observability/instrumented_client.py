"""
Instrumented Anthropic client for Enhancement 5: Cost and Latency Observability.

This wrapper records every Anthropic API call into SQLite:
- timestamp
- pipeline step
- user query
- model
- input tokens
- output tokens
- total tokens
- estimated cost in USD
- latency
- success/failure status
- error message if the API call fails

Database created:
observability_logs.sqlite3
"""

import os
import time
import sqlite3
from datetime import datetime, timezone
from typing import Optional

from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()

DB_PATH = "observability_logs.sqlite3"

# Estimated pricing per 1 million tokens.
# Used only for project cost estimation/reporting.
MODEL_PRICES_USD_PER_MILLION = {
    "claude-sonnet-4-5": {
        "input": 3.00,
        "output": 15.00,
    },
    "claude-haiku-4-5-20251001": {
        "input": 1.00,
        "output": 5.00,
    },
}

_current_query: Optional[str] = None


def set_current_query(query: str) -> None:
    """
    Store the current user query so all API calls during that query
    can be grouped together in the dashboard.
    """
    global _current_query
    _current_query = query


def get_current_query() -> Optional[str]:
    """
    Return the current query being processed.
    """
    return _current_query


def init_db() -> None:
    """
    Create the SQLite table if it does not already exist.
    """
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS api_call_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            timestamp TEXT NOT NULL,
            pipeline_step TEXT NOT NULL,
            user_query TEXT,
            model TEXT NOT NULL,
            input_tokens INTEGER DEFAULT 0,
            output_tokens INTEGER DEFAULT 0,
            total_tokens INTEGER DEFAULT 0,
            cost_usd REAL DEFAULT 0.0,
            latency_seconds REAL DEFAULT 0.0,
            success INTEGER DEFAULT 1,
            error_message TEXT
        )
        """
    )

    conn.commit()
    conn.close()


def reset_logs() -> None:
    """
    Clear old logs before running a fresh demo.
    This helps keep the dashboard clean for screenshots and reporting.
    """
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    cur.execute("DELETE FROM api_call_logs")

    conn.commit()
    conn.close()


def estimate_cost_usd(model: str, input_tokens: int, output_tokens: int) -> float:
    """
    Estimate cost using token usage and model pricing.

    Cost = input token cost + output token cost
    """
    prices = MODEL_PRICES_USD_PER_MILLION.get(
        model,
        {
            "input": 0.0,
            "output": 0.0,
        },
    )

    input_cost = (input_tokens / 1_000_000) * prices["input"]
    output_cost = (output_tokens / 1_000_000) * prices["output"]

    return round(input_cost + output_cost, 8)


def log_api_call(
    pipeline_step: str,
    user_query: Optional[str],
    model: str,
    input_tokens: int,
    output_tokens: int,
    cost_usd: float,
    latency_seconds: float,
    success: int = 1,
    error_message: Optional[str] = None,
) -> None:
    """
    Insert one API call log into SQLite.
    """
    init_db()

    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    total_tokens = input_tokens + output_tokens

    cur.execute(
        """
        INSERT INTO api_call_logs (
            timestamp,
            pipeline_step,
            user_query,
            model,
            input_tokens,
            output_tokens,
            total_tokens,
            cost_usd,
            latency_seconds,
            success,
            error_message
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            datetime.now(timezone.utc).isoformat(),
            pipeline_step,
            user_query,
            model,
            input_tokens,
            output_tokens,
            total_tokens,
            cost_usd,
            latency_seconds,
            success,
            error_message,
        ),
    )

    conn.commit()
    conn.close()


class InstrumentedMessages:
    """
    Wraps client.messages.create().

    The rest of the Lab 5 code can still call:
        client.messages.create(...)
    """

    def __init__(self, real_messages, pipeline_step: str):
        self.real_messages = real_messages
        self.pipeline_step = pipeline_step

    def create(self, *args, **kwargs):
        """
        Call Claude, measure latency, collect token usage,
        estimate cost, and log everything into SQLite.
        """
        model = kwargs.get("model", "unknown")
        user_query = get_current_query()

        start_time = time.perf_counter()

        try:
            response = self.real_messages.create(*args, **kwargs)
            latency = time.perf_counter() - start_time

            usage = getattr(response, "usage", None)

            input_tokens = getattr(usage, "input_tokens", 0) if usage else 0
            output_tokens = getattr(usage, "output_tokens", 0) if usage else 0

            cost = estimate_cost_usd(
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
            )

            log_api_call(
                pipeline_step=self.pipeline_step,
                user_query=user_query,
                model=model,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost,
                latency_seconds=round(latency, 4),
                success=1,
                error_message=None,
            )

            print(
                f"[OBS LOG] step={self.pipeline_step} "
                f"model={model} "
                f"input={input_tokens} "
                f"output={output_tokens} "
                f"cost=${cost:.6f} "
                f"latency={latency:.2f}s"
            )

            return response

        except Exception as e:
            latency = time.perf_counter() - start_time

            log_api_call(
                pipeline_step=self.pipeline_step,
                user_query=user_query,
                model=model,
                input_tokens=0,
                output_tokens=0,
                cost_usd=0.0,
                latency_seconds=round(latency, 4),
                success=0,
                error_message=str(e),
            )

            print(
                f"[OBS LOG ERROR] step={self.pipeline_step} "
                f"model={model} "
                f"latency={latency:.2f}s "
                f"error={str(e)}"
            )

            raise


class InstrumentedAnthropic:
    """
    Replacement for Anthropic().

    Each module can create a client with a pipeline step name.

    Example:
        client = InstrumentedAnthropic(pipeline_step="generation")
        response = client.messages.create(...)
    """

    def __init__(self, pipeline_step: str):
        self.real_client = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))
        self.messages = InstrumentedMessages(
            self.real_client.messages,
            pipeline_step=pipeline_step,
        )


def get_instrumented_client(pipeline_step: str) -> InstrumentedAnthropic:
    """
    Create an instrumented Anthropic client for a specific pipeline step.

    Example pipeline steps:
    - query_rewrite
    - generation
    - faithfulness_eval
    - agent
    """
    init_db()
    return InstrumentedAnthropic(pipeline_step=pipeline_step)


if __name__ == "__main__":
    init_db()
    print(f"Observability database initialized: {DB_PATH}")