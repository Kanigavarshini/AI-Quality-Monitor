import csv
import random
from datetime import datetime, timedelta
from pathlib import Path

NUM_RECORDS = 1000

MODELS = {
    # model name: (min latency ms, max latency ms)
    "gpt-model-a": (800, 2200),
    "gpt-model-b": (1200, 3200),
    "claude-model-a": (700, 2000),
}

PROMPTS = [
    "What is the refund policy?",
    "How can I reset my password?",
    "How do I cancel my subscription?",
    "What are the payment methods?",
    "How can I contact customer support?",
    "What is the shipping policy?",
    "How long does delivery take?",
    "How can I update my account details?",
    "What should I do if my payment failed?",
    "How can I track my order?",
]

# RESPONSES[i] is the correct answer for PROMPTS[i]
RESPONSES = [
    "You can request a refund within 7 days. Our refund policy requires the product to be unused.",
    "Go to account settings and select the password reset option to reset your password.",
    "You can cancel your subscription from the account settings page before the next billing date.",
    "We accept credit cards, debit cards and online payment methods.",
    "You can contact customer support through the support section of our website.",
    "Our shipping policy allows standard delivery within 3 to 7 business days.",
    "Delivery usually takes between 3 and 7 business days to arrive.",
    "You can update your account details from your profile settings.",
    "If your payment failed, please verify your payment details and try again.",
    "You can track your order using the tracking option in your account.",
]

HALLUCINATED = [
    "Refunds are definitely guaranteed within 90 days, always, no questions asked.",
    "Our company was founded in 2012 and has offices in Mumbai.",
    "You must visit our physical store; this can never be done online.",
]


def generate_record(index):
    model = random.choice(list(MODELS))
    low, high = MODELS[model]
    i = random.randrange(len(PROMPTS))
    prompt = PROMPTS[i]
    response = RESPONSES[i]

    # ~8% bad answers (wrong or made-up content)
    if random.random() < 0.08:
        response = random.choice(HALLUCINATED + RESPONSES)

    latency_ms = random.randint(low, high)
    if random.random() < 0.04:
        latency_ms = random.randint(5000, 9000)  # slow request

    input_tokens = random.randint(100, 700)
    output_tokens = random.randint(50, 300)
    cost = round(input_tokens * 0.00001 + output_tokens * 0.00002, 6)

    success, status = True, "success"
    if random.random() < 0.03:
        success = False
        status = random.choice(["timeout", "llm_error", "retrieval_error"])

    timestamp = datetime.now() - timedelta(minutes=random.randint(0, 30 * 24 * 60))

    return {
        "request_id": f"REQ{index:05d}",
        "timestamp": timestamp.strftime("%Y-%m-%d %H:%M:%S"),
        "model": model,
        "user_prompt": prompt,
        "response": response,
        "latency_ms": latency_ms,
        "input_tokens": input_tokens,
        "output_tokens": output_tokens,
        "total_tokens": input_tokens + output_tokens,
        "cost": cost,
        "success": success,
        "status": status,
    }


def generate_dataset():
    records = [generate_record(i) for i in range(1, NUM_RECORDS + 1)]
    output_file = Path(__file__).parent / "dummy_requests.csv"

    with open(output_file, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=records[0].keys())
        writer.writeheader()
        writer.writerows(records)

    print(f"Generated {NUM_RECORDS} records -> {output_file}")


if __name__ == "__main__":
    generate_dataset()