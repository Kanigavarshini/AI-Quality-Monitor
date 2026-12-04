from evaluator.evaluator import tokenize


def calculate_context_overlap(
    response,
    context
):

    response_words = tokenize(
        response
    )

    context_words = tokenize(
        context
    )

    if not response_words:
        return 0.0

    overlap = (
        response_words.intersection(
            context_words
        )
    )

    return round(
        len(overlap)
        /
        len(response_words),
        4
    )


def evaluate_rag_response(
    response,
    retrieved_documents
):

    context = " ".join(
        doc["text"]
        for doc in retrieved_documents
    )

    faithfulness = (
        calculate_context_overlap(
            response,
            context
        )
    )

    hallucination = round(
        1 - faithfulness,
        4
    )

    return {
        "faithfulness":
            faithfulness,

        "hallucination":
            hallucination
    }