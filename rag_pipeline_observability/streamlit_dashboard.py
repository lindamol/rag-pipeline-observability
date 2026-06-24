"""
Streamlit Dashboard for Enhancement 5: Cost and Latency Observability.

This dashboard reads API call logs from SQLite and displays:
- Total API calls
- Total estimated cost
- Average latency
- Cost by pipeline step
- Per-query cost breakdown
- Latency distribution
- Raw API call logs
"""

import sqlite3
from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

from instrumented_client import DB_PATH


st.set_page_config(
    page_title="RAG Observability Dashboard",
    layout="wide",
)


def load_logs() -> pd.DataFrame:
    """
    Load API call logs from SQLite.
    """

    db_file = Path(DB_PATH)

    if not db_file.exists():
        return pd.DataFrame()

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


def shorten_query(query: str, max_len: int = 60) -> str:
    """
    Shorten long query labels for dashboard charts.
    """

    if not isinstance(query, str) or not query.strip():
        return "Unknown query"

    if len(query) <= max_len:
        return query

    return query[:max_len] + "..."


def main():
    """
    Run the Streamlit dashboard.
    """

    st.title("RAG Cost and Latency Observability Dashboard")

    st.write(
        "This dashboard analyzes Anthropic API call logs from the RAG pipeline. "
        "It shows cost, latency, token usage, and pipeline step behavior."
    )

    df = load_logs()

    if df.empty:
        st.warning(
            "No observability logs found. Run `python demo.py` first, then refresh this dashboard."
        )
        return

    df["query_short"] = df["user_query"].apply(shorten_query)

    total_calls = len(df)
    total_input_tokens = int(df["input_tokens"].sum())
    total_output_tokens = int(df["output_tokens"].sum())
    total_cost = df["cost_usd"].sum()
    avg_latency = df["latency_seconds"].mean()

    cost_by_step = (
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

    cost_by_query = (
        df.groupby("query_short")
        .agg(
            api_calls=("id", "count"),
            total_cost_usd=("cost_usd", "sum"),
            avg_latency_seconds=("latency_seconds", "mean"),
        )
        .reset_index()
        .sort_values("total_cost_usd", ascending=False)
    )

    most_expensive_step = cost_by_step.iloc[0]["pipeline_step"]

    st.subheader("Overall Summary")

    col1, col2, col3, col4 = st.columns(4)

    col1.metric("Total API Calls", total_calls)
    col2.metric("Total Estimated Cost", f"${total_cost:.6f}")
    col3.metric("Average Latency", f"{avg_latency:.2f}s")
    col4.metric("Most Expensive Step", most_expensive_step)

    col5, col6 = st.columns(2)

    col5.metric("Total Input Tokens", total_input_tokens)
    col6.metric("Total Output Tokens", total_output_tokens)

    st.divider()

    tab1, tab2, tab3, tab4 = st.tabs(
        [
            "Cost by Step",
            "Per-Query Cost",
            "Latency",
            "Raw Logs",
        ]
    )

    with tab1:
        st.subheader("Cost by Pipeline Step")

        st.dataframe(
            cost_by_step,
            use_container_width=True,
        )

        chart_data = cost_by_step.set_index("pipeline_step")["total_cost_usd"]

        st.bar_chart(chart_data)

        st.write(
            "The generation step is usually the most expensive because it uses the "
            "larger model and produces the final grounded answer."
        )

    with tab2:
        st.subheader("Per-Query Cost Breakdown")

        st.dataframe(
            cost_by_query,
            use_container_width=True,
        )

        query_chart_data = cost_by_query.set_index("query_short")["total_cost_usd"]

        st.bar_chart(query_chart_data)

        st.write(
            "This chart shows which user queries consumed the most estimated API cost."
        )

    with tab3:
        st.subheader("Latency Distribution")

        fig, ax = plt.subplots(figsize=(8, 5))
        ax.hist(df["latency_seconds"], bins=10)
        ax.set_title("Latency Distribution")
        ax.set_xlabel("Latency in Seconds")
        ax.set_ylabel("Number of API Calls")

        st.pyplot(fig)

        latency_by_step = (
            df.groupby("pipeline_step")
            .agg(
                avg_latency_seconds=("latency_seconds", "mean"),
                max_latency_seconds=("latency_seconds", "max"),
                min_latency_seconds=("latency_seconds", "min"),
            )
            .reset_index()
            .sort_values("avg_latency_seconds", ascending=False)
        )

        st.subheader("Latency by Pipeline Step")

        st.dataframe(
            latency_by_step,
            use_container_width=True,
        )

    with tab4:
        st.subheader("Raw API Call Logs")

        st.dataframe(
            df,
            use_container_width=True,
        )

        csv = df.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download API Logs as CSV",
            data=csv,
            file_name="api_call_logs.csv",
            mime="text/csv",
        )

    st.divider()

    st.subheader("Optimization Finding")

    st.write(
        f"The most expensive pipeline step is **{most_expensive_step}**. "
        "To reduce cost, the pipeline could use prompt compression, caching, "
        "model routing, or better chunk filtering before generation."
    )


if __name__ == "__main__":
    main()