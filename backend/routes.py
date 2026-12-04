from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from database.database import AIRequest, SessionLocal
from evaluator.service import evaluate_all_requests, evaluate_request

router = APIRouter()

_rag = None


def get_rag():
    global _rag
    if _rag is None:
        from rag.rag_pipeline import RAGPipeline
        _rag = RAGPipeline()
    return _rag


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def request_to_dict(r: AIRequest) -> dict:
    return {
        "request_id": r.request_id,
        "timestamp": r.timestamp,
        "model": r.model,
        "user_prompt": r.user_prompt,
        "response": r.response,
        "latency_ms": r.latency_ms or 0,
        "input_tokens": r.input_tokens or 0,
        "output_tokens": r.output_tokens or 0,
        "total_tokens": r.total_tokens or 0,
        "cost": r.cost or 0.0,
        "quality_score": r.quality_score or 0.0,
        "relevance": r.relevance or 0.0,
        "correctness": r.correctness or 0.0,
        "faithfulness": r.faithfulness or 0.0,
        "hallucination": r.hallucination or 0.0,
        "success": bool(r.success),
        "status": r.status,
    }


@router.get("/requests")
def get_requests(db: Session = Depends(get_db)):
    data = [request_to_dict(r) for r in db.query(AIRequest).all()]
    return {"total": len(data), "data": data}


@router.get("/metrics")
def get_metrics(db: Session = Depends(get_db)):
    requests = db.query(AIRequest).all()
    total = len(requests)

    if total == 0:
        return {
            "total_requests": 0,
            "success_rate": 0,
            "average_latency_ms": 0,
            "average_quality": 0,
            "average_relevance": 0,
            "average_correctness": 0,
            "average_faithfulness": 0,
            "hallucination_rate": 0,
            "total_cost": 0,
        }

    ok = [r for r in requests if r.success]
    n_ok = len(ok) or 1  # avoid divide-by-zero

    def avg(attr):
        return sum((getattr(r, attr) or 0) for r in ok) / n_ok

    hallucinated = sum(1 for r in ok if (r.hallucination or 0) > 0.20)

    return {
        "total_requests": total,
        "success_rate": round(len(ok) / total * 100, 2),
        "average_latency_ms": round(sum((r.latency_ms or 0) for r in requests) / total, 2),
        "average_quality": round(avg("quality_score"), 4),
        "average_relevance": round(avg("relevance"), 4),
        "average_correctness": round(avg("correctness"), 4),
        "average_faithfulness": round(avg("faithfulness"), 4),
        "hallucination_rate": round(hallucinated / n_ok * 100, 2),
        "total_cost": round(sum((r.cost or 0) for r in requests), 4),
    }


@router.post("/evaluate/{request_id}")
def evaluate_single(request_id: str):
    result = evaluate_request(request_id)
    if not result["success"]:
        raise HTTPException(status_code=404, detail=result["message"])
    return result


@router.post("/evaluate-all")
def evaluate_all():
    return evaluate_all_requests()


@router.post("/rag/retrieve")
def retrieve_documents(question: str):
    try:
        results = get_rag().retrieve(question)
    except RuntimeError as e:
        raise HTTPException(status_code=500, detail=str(e))
    return {"question": question, "results": results}