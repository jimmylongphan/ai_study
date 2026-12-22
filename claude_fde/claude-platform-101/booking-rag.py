import re

from anthropic import Anthropic

client = Anthropic(base_url="http://localhost:11434", api_key="ollama")

# Three passages from a fictional booking confirmation.
passages = {
    "check-in": "Check-in begins at 3 PM. The front desk closes at 10 PM.",
    "cancellation": "Cancellation terms: The booked rate is nonrefundable.",
    "parking": "Overnight parking costs $20 per vehicle.",
}


def keywords(text: str) -> set[str]:
    common_words = {"a", "an", "the", "is", "at", "for", "of", "what", "this"}
    return set(re.findall(r"[a-z]+", text.lower())) - common_words


def answer_question(question: str) -> None:
    # Retrieve the passage with the most query words in common.
    query_words = keywords(question)
    scores = {
        section: len(query_words & keywords(text))
        for section, text in passages.items()
    }
    best_section = max(scores, key=scores.get)

    print(f"\nQuestion: {question}")
    print(f"Retrieval scores: {scores}")

    if scores[best_section] == 0:
        print("No matching passage found.")
        return

    # This is the exact evidence that goes into the model request.
    evidence = passages[best_section]
    print(f"Passage sent [{best_section}]: {evidence}")

    response = client.messages.create(
        model="qwen2.5-coder:7b",
        max_tokens=150,
        system=(
            "Answer using only the booking passage provided. "
            "If it does not contain the requested detail, say so."
        ),
        messages=[{
            "role": "user",
            "content": f"Question: {question}\nBooking passage: {evidence}",
        }],
    )

    for block in response.content:
        if block.type == "text":
            print(f"Answer: {block.text}")


if __name__ == "__main__":
    answer_question("What is the cancellation policy?")
    answer_question("What is the cancellation deadline?")
    answer_question("Can I get my money back?")
