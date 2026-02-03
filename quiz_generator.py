from openai import OpenAI
import os

# Create OpenAI Client (New API)
client = OpenAI(api_key=os.getenv("AIzaSyB6ngy1qdlvH8Rm4kw9_-lV0c6xY3E6P9M"))

# =====================================================
# Generate MCQs using OpenAI GPT
# =====================================================
def generate_mcqs(chapter_text, num_q=10):
    prompt = f"""
    Generate exactly {num_q} multiple choice questions from this chapter.

    Format strictly:
    Q: Question
    A) Option
    B) Option
    C) Option
    D) Option
    Answer: A/B/C/D

    Chapter Content:
    {chapter_text}
    """

    response = client.chat.completions.create(
        model="gpt-4o-mini",
        messages=[
            {"role": "user", "content": prompt}
        ]
    )

    return response.choices[0].message.content


# =====================================================
# Parse MCQs into Structured Format
# =====================================================
def parse_mcqs(raw_text):
    questions = []

    blocks = raw_text.split("Q:")

    for b in blocks[1:]:
        lines = b.strip().split("\n")

        # Ensure correct format
        if len(lines) < 6:
            continue

        q = lines[0]
        A = lines[1][3:].strip()
        B = lines[2][3:].strip()
        C = lines[3][3:].strip()
        D = lines[4][3:].strip()
        ans = lines[5].replace("Answer:", "").strip()

        questions.append((q, A, B, C, D, ans))

    return questions
