import json
from urllib.request import Request, urlopen
from anthropic import Anthropic

client = Anthropic(base_url="http://localhost:11434", api_key="ollama")

# Three passages from a fictional booking confirmation.
passages = {
    "check-in": "Check-in begins at 3 PM. The front desk closes at 10 PM.",
    "cancellation": "Cancellation terms: The booked rate is nonrefundable.",
    "parking": "Overnight parking costs $20 per vehicle.",
}

def embed(texts):
    payload = {"model": "all-minilm", "input": texts}
    request = Request(
        "http://localhost:11434/api/embed",
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )
    with urlopen(request, timeout=60) as response:
        return json.load(response)["embeddings"]


# Embed each passage once. Keep its label paired with its vector.
labels = list(passages)
vectors = embed([passages[label] for label in labels])
passage_vectors = dict(zip(labels, vectors, strict=True))

question = "Can I get my money back?"
# question = "What is the cancellation deadline?"
question_vector = embed([question])[0]

# Compare the question vector with each passage vector.
scores = {}
for label, passage_vector in passage_vectors.items():
    pairs = zip(question_vector, passage_vector, strict=True)
    scores[label] = sum(q * p for q, p in pairs)

print(f"Question: {question}")
for label in sorted(scores, key=scores.get, reverse=True):
    print(f"{label}: {scores[label]:.4f}")

best_label = max(scores, key=scores.get)
passage = passages[best_label]
print(f"Passage sent [{best_label}]: {passage}")

response = client.messages.create(
    model="qwen2.5-coder:7b",
    max_tokens=150,
    system=(
        "Answer the question using only the booking passage. "
        "If the passage does not provide the requested information, say so."
    ),
    messages=[{
        "role": "user",
        "content": f"Booking passage:\n{passage}\n\nQuestion:\n{question}",
    }],
)

for block in response.content:
    if block.type == "text":
        print(f"Answer: {block.text}")