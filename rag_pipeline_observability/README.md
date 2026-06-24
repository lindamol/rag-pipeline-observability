# RAG Pipeline Observability Project

## How to Set Up and Run the Project

### 1. Open the project folder

```bash
cd rag_pipeline_observability
```

### 2. Create and activate the virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install required packages

```bash
python -m pip install anthropic python-dotenv chromadb pypdf langchain-text-splitters matplotlib pandas
```

### 4. Add the Anthropic API key

Create a `.env` file in the project folder and add:

```text
ANTHROPIC_API_KEY=your_api_key_here
```

### 5. Create the sample documents

```bash
python make_docs.py
```

### 6. Ingest the documents into Chroma

```bash
python ingest.py
```

### 7. Run the full RAG observability demo

```bash
python demo.py
```

This runs 10 test queries through the RAG pipeline and logs API usage into:

```text
observability_logs.sqlite3
```

The demo logs the following pipeline steps:

```text
query_rewrite
generation
faithfulness_eval
```

Expected output includes:

```text
Total API calls logged: 30
Total estimated cost: $0.066511
Average API latency: 2.15 seconds
Most expensive pipeline step: generation
```

### 8. Run the dashboard

```bash
python dashboard.py
```

This creates dashboard files inside:

```text
dashboard_outputs/
```

Generated files include:

```text
api_call_logs.csv
cost_latency_by_step.csv
cost_latency_by_query.csv
per_query_cost_breakdown.png
cost_by_pipeline_step.png
latency_distribution.png
```

## Screenshots Showing the Feature Working

### Demo Output

The demo output shows that 10 queries were processed and 30 API calls were logged. It also shows total estimated cost, average latency, and the most expensive pipeline step.

[View full demo output](demooutput.txt)

### Dashboard Terminal Output

The dashboard output shows the final observability summary, including total API calls, total estimated cost, average latency, cost by pipeline step, and the top 5 most expensive queries.

[View dashboard output](dashboardoutput.txt)

```text
Total API calls: 30
Total estimated cost: $0.066511
Average latency: 2.15 seconds
Most expensive pipeline step: generation

### Cost by Pipeline Step

This chart shows that the `generation` step is the most expensive step in the pipeline.


![Cost by Pipeline Step](dashboard_outputs/cost_by_pipeline_step.png)


### Per-Query Cost Breakdown

This chart shows the estimated cost for each test query.


![Per-Query Cost Breakdown](dashboard_outputs/per_query_cost_breakdown.png)


### Latency Distribution

This chart shows the distribution of API call latency across the demo run.

![Latency Distribution](dashboard_outputs/latency_distribution.png)

### Streamlit Dashboard

The project also includes an interactive Streamlit dashboard for viewing cost, latency, token usage, and raw API call logs.

To run the dashboard:

```bash
streamlit run streamlit_dashboard.py