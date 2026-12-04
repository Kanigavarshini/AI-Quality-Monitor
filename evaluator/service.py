from database.database import AIRequest, SessionLocal
from evaluator.evaluator import evaluate_response


def _apply_scores(request, result):
    request.relevance = result["relevance"]
    request.correctness = result["correctness"]
    request.faithfulness = result["faithfulness"]
    request.hallucination = result["hallucination"]
    request.quality_score = result["quality_score"]

    # failed requests produced no usable answer
    if not request.success:
        request.quality_score = 0.0


def evaluate_request(request_id: str) -> dict:
    db = SessionLocal()
    try:
        request = db.query(AIRequest).filter(AIRequest.request_id == request_id).first()

        if request is None:
            return {"success": False, "message": f"Request not found: {request_id}"}

        result = evaluate_response(request.user_prompt, request.response)
        _apply_scores(request, result)
        db.commit()

        return {"success": True, "request_id": request_id, "scores": result}
    finally:
        db.close()


def evaluate_all_requests() -> dict:
    db = SessionLocal()
    try:
        requests = db.query(AIRequest).all()
        total = len(requests)
        print(f"Found {total} requests. Starting evaluation...")

        for index, request in enumerate(requests, start=1):
            result = evaluate_response(request.user_prompt, request.response)
            _apply_scores(request, result)

            if index % 100 == 0:
                db.commit()
                print(f"Evaluated {index}/{total}")

        db.commit()
        print("Evaluation completed successfully.")

        return {
            "success": True,
            "total_requests": total,
            "evaluated_requests": total,
            "message": "All requests evaluated successfully",
        }
    finally:
        db.close()


if __name__ == "__main__":
    evaluate_all_requests()