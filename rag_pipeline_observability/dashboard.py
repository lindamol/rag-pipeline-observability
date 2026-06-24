"""
Dashboard for Enhancement 5: Cost and Latency Observability.

This script reads API call logs from SQLite and creates:
1. Per-query cost breakdown
2. Cost by pipeline step
3. Latency distribution

It also:
- prints a dashboard summary in the terminal
- saves raw logs and summary CSV files
- saves chart images in the dashboard_outputs folder
"""

import sqlite3
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt

from instrumented_client import DB_PATH


OUTPUT_DIR = Path("dashboard_outputs")


def load_logs() -> pd.DataFrame:
    """
    Load observability logs from SQLite into a pandas DataFrame.
    """

    conn = sqlite3.connect(DB_PATH)

    df = pd.read_sql_query(
        """
        SELECT
            id,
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
        FROM api_call_logs
        ORDER BY id
        """,
        conn,
    )

    conn.close()

    return df


def shorten_query(query: str, max_len: int = 50) -> str:
    """
    Shorten long queries so chart labels are readable.
    """

    if not isinstance(query, str) or not query.strip():
        return "Unknown query"

    if len(query) <= max_len:
        return query

    return query[:max_len] + "..."


def create_step_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create cost and latency summary by pipeline step.
    """

    step_summary = (
        df.groupby("pipeline_step")
        .agg(
            api_calls=("id", "count"),
            input_tokens=("input_tokens", "sum"),
            output_tokens=("output_tokens", "sum"),
            total_tokens=("total_tokens", "sum"),
            total_cost_usd=("cost_usd", "sum"),
            avg_latency_seconds=("latency_seconds", "mean"),
        )
        .reset_index()
        .sort_values("total_cost_usd", ascending=False)
    )

    return step_summary


def create_query_summary(df: pd.DataFrame) -> pd.DataFrame:
    """
    Create cost and latency summary by user query.
    """

    query_summary = (
        df.groupby("user_query")
        .agg(
            api_calls=("id", "count"),
            input_tokens=("input_tokens", "sum"),
            output_tokens=("output_tokens", "sum"),
            total_tokens=("total_tokens", "sum"),
            total_cost_usd=("cost_usd", "sum"),
            avg_latency_seconds=("latency_seconds", "mean"),
            total_latency_seconds=("latency_seconds", "sum"),
        )
        .reset_index()
        .sort_values("total_cost_usd", ascending=False)
    )

    query_summary["query_short"] = query_summary["user_query"].apply(shorten_query)

    return query_summary


def save_csv_files(
    df: pd.DataFrame,
    step_summary: pd.DataFrame,
    query_summary: pd.DataFrame,
) -> None:
    """
    Save raw logs and summary tables as CSV files.
    """

    df.to_csv(OUTPUT_DIR / "api_call_logs.csv", index=False)
    step_summary.to_csv(OUTPUT_DIR / "cost_latency_by_step.csv", index=False)
    query_summary.to_csv(OUTPUT_DIR / "cost_latency_by_query.csv", index=False)

    print(f"Saved: {OUTPUT_DIR / 'api_call_logs.csv'}")
    print(f"Saved: {OUTPUT_DIR / 'cost_latency_by_step.csv'}")
    print(f"Saved: {OUTPUT_DIR / 'cost_latency_by_query.csv'}")


def print_summary(
    df: pd.DataFrame,
    step_summary: pd.DataFrame,
    query_summary: pd.DataFrame,
) -> None:
    """
    Print cost and latency summary to terminal.
    """

    total_calls = len(df)
    total_input_tokens = int(df["input_tokens"].sum())
    total_output_tokens = int(df["output_tokens"].sum())
    total_cost = df["cost_usd"].sum()
    avg_latency = df["latency_seconds"].mean()

    print("=" * 70)
    print("RAG OBSERVABILITY DASHBOARD SUMMARY")
    print("=" * 70)
    print(f"Total API calls: {total_calls}")
    print(f"Total input tokens: {total_input_tokens}")
    print(f"Total output tokens: {total_output_tokens}")
    print(f"Total estimated cost: ${total_cost:.6f}")
    print(f"Average latency: {avg_latency:.2f} seconds")

    print("\nCost by pipeline step:")
    print(
        step_summary[
            [
                "pipeline_step",
                "api_calls",
                "input_tokens",
                "output_tokens",
                "total_cost_usd",
                "avg_latency_seconds",
            ]
        ].to_string(index=False)
    )

    print("\nTop 5 most expensive queries:")
    print(
        query_summary[
            [
                "query_short",
                "api_calls",
                "total_cost_usd",
                "avg_latency_seconds",
            ]
        ]
        .head(5)
        .to_string(index=False)
    )

    if not step_summary.empty:
        most_expensive_step = step_summary.iloc[0]["pipeline_step"]
        print(f"\nMost expensive pipeline step: {most_expensive_step}")


def create_per_query_cost_chart(query_summary: pd.DataFrame) -> None:
    """
    Create a chart showing cost by user query.
    """

    cost_by_query = (
        query_summary.set_index("query_short")["total_cost_usd"]
        .sort_values()
    )

    plt.figure(figsize=(12, 7))
    cost_by_query.plot(kind="barh")
    plt.title("Per-Query Cost Breakdown")
    plt.xlabel("Estimated Cost (USD)")
    plt.ylabel("User Query")
    plt.tight_layout()

    output_path = OUTPUT_DIR / "per_query_cost_breakdown.png"
    plt.savefig(output_path)
    plt.close()

    print(f"Saved: {output_path}")


def create_cost_by_step_chart(step_summary: pd.DataFrame) -> None:
    """
    Create a chart showing total cost by pipeline step.
    """

    cost_by_step = (
        step_summary.set_index("pipeline_step")["total_cost_usd"]
        .sort_values(ascending=False)
    )

    plt.figure(figsize=(8, 5))
    cost_by_step.plot(kind="bar")
    plt.title("Cost by Pipeline Step")
    plt.xlabel("Pipeline Step")
    plt.ylabel("Estimated Cost (USD)")
    plt.xticks(rotation=30, ha="right")
    plt.tight_layout()

    output_path = OUTPUT_DIR / "cost_by_pipeline_step.png"
    plt.savefig(output_path)
    plt.close()

    print(f"Saved: {output_path}")


def create_latency_distribution_chart(df: pd.DataFrame) -> None:
    """
    Create a histogram showing API latency distribution.
    """

    plt.figure(figsize=(8, 5))
    df["latency_seconds"].plot(kind="hist", bins=10)
    plt.title("Latency Distribution")
    plt.xlabel("Latency in Seconds")
    plt.ylabel("Number of API Calls")
    plt.tight_layout()

    output_path = OUTPUT_DIR / "latency_distribution.png"
    plt.savefig(output_path)
    plt.close()

    print(f"Saved: {output_path}")


def main():
    """
    Run the observability dashboard.
    """

    OUTPUT_DIR.mkdir(exist_ok=True)

    df = load_logs()

    if df.empty:
        print("No observability logs found. Run python demo.py first.")
        return

    step_summary = create_step_summary(df)
    query_summary = create_query_summary(df)

    print_summary(df, step_summary, query_summary)

    print("\nSaving CSV files...")
    save_csv_files(df, step_summary, query_summary)

    print("\nCreating dashboard charts...")
    create_per_query_cost_chart(query_summary)
    create_cost_by_step_chart(step_summary)
    create_latency_distribution_chart(df)

    print("\nDashboard charts and CSV files saved in dashboard_outputs folder.")


if __name__ == "__main__":
    main()