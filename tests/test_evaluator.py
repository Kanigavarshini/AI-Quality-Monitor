from evaluator.evaluator import calculate_relevance, evaluate_response


def test_relevant_beats_irrelevant():
    good = calculate_relevance("What is the refund policy?", "Our refund policy allows returns in 7 days.")
    bad = calculate_relevance("What is the refund policy?", "Our company was founded in 2012.")
    assert good > bad


def test_evaluate_response_keys():
    result = evaluate_response("How can I track my order?", "You can track your order in your account.")
    for key in ["relevance", "correctness", "faithfulness", "hallucination", "quality_score"]:
        assert key in result
    assert 0 <= result["quality_score"] <= 1


def test_risky_answer_has_hallucination():
    result = evaluate_response("What is the refund policy?", "Refunds are definitely guaranteed always.")
    assert result["hallucination"] > 0.2