# AI Quality Monitor

Monitors AI application quality (relevance, correctness, faithfulness,
hallucination), latency and cost, with alerts and a Streamlit dashboard.

## Features
- FastAPI backend with request, metrics, evaluation and RAG endpoints
- Rule-based evaluator (relevance, correctness, faithfulness, hallucination)
- TF-IDF RAG retrieval over policy documents
- Quality, hallucination and latency alerts
- Streamlit dashboard with KPIs, charts and model comparison
- SQLite storage and pytest tests

## Setup
pip install -r requirements.txt
python data/generate_data.py
python -m database.load_data
python -m evaluator.service

## Run
uvicorn backend.main:app --reload
python -m streamlit run dashboard/app.py
## Screenshots

![Overview](screenshots/image.png)
