def build_prompt(
    question,
    retrieved_documents
):

    context = "\n\n".join(
        [
            (
                f"Source: {doc['filename']}\n"
                f"{doc['text']}"
            )
            for doc in retrieved_documents
        ]
    )

    prompt = f"""
You are a customer support AI assistant.

Answer the user's question using only
the provided context.

If the answer cannot be found in the
context, say that the information is
not available.

Do not invent policies.

Context:
{context}

Question:
{question}

Answer:
"""

    return prompt