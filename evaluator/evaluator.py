import re

STOPWORDS = {
    "what", "when", "where", "which", "with", "have", "does", "from", "that",
    "this", "your", "they", "should", "could", "would", "about", "long", "will",
    "into", "there", "their", "been", "were",
}

RISKY_WORDS = {
    "definitely", "guaranteed", "always", "never", "certainly",
    "absolutely", "100%", "no questions asked",
}


def _stem(word: str) -> str:
    if len(word) > 4 and word.endswith("s"):
        return word[:-1]
    return word


def tokenize(text: str) -> set:
    words = re.findall(r"\b[a-zA-Z]{4,}\b", (text or "").lower())
    return {_stem(w) for w in words if w not in STOPWORDS}


def calculate_relevance(prompt: str, response: str) -> float:
    prompt_words = tokenize(prompt)
    if not prompt_words:
        return 0.0
    overlap = prompt_words & tokenize(response)
    return round(len(overlap) / len(prompt_words), 4)


def calculate_correctness(prompt: str, response: str) -> float:
    if not response or not response.strip():
        return 0.0
    relevance = calculate_relevance(prompt, response)
    completeness = min(len(response.split()) / 8, 1.0)
    return round(0.7 * relevance + 0.3 * completeness, 4)


def detect_hallucination(response: str, relevance: float = 1.0, context: str = None) -> float:
    """0 = no hallucination, 1 = fully hallucinated."""
    response_words = tokenize(response)

    if context:
        if not response_words:
            return 1.0
        unsupported = response_words - tokenize(context)
        return round(len(unsupported) / len(response_words), 4)

    text = (response or "").lower()
    risky_hits = sum(1 for w in RISKY_WORDS if w in text)
    score = (1 - relevance) * 0.4 + 0.15 * risky_hits
    return round(min(score, 1.0), 4)


def calculate_faithfulness(response: str, hallucination: float, context: str = None) -> float:
    if context:
        response_words = tokenize(response)
        if not response_words:
            return 0.0
        supported = response_words & tokenize(context)
        return round(len(supported) / len(response_words), 4)
    return round(1 - hallucination, 4)


def evaluate_response(prompt: str, response: str, context: str = None) -> dict:
    relevance = calculate_relevance(prompt, response)
    correctness = calculate_correctness(prompt, response)
    hallucination = detect_hallucination(response, relevance, context)
    faithfulness = calculate_faithfulness(response, hallucination, context)

    quality_score = (
        0.35 * relevance
        + 0.25 * correctness
        + 0.25 * faithfulness
        + 0.15 * (1 - hallucination)
    )

    return {
        "relevance": relevance,
        "correctness": correctness,
        "faithfulness": faithfulness,
        "hallucination": hallucination,
        "quality_score": round(quality_score, 4),
    }


if __name__ == "__main__":
    result = evaluate_response(
        "What is the refund policy?",
        "You can request a refund within 7 days.",
    )
    print("Evaluation Result")
    print("-----------------")
    for key, value in result.items():
        print(f"{key}: {value}")