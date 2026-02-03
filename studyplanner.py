import google.generativeai as genai
import os

genai.configure(api_key=os.getenv("AIzaSyB6ngy1qdlvH8Rm4kw9_-lV0c6xY3E6P9M"))
model = genai.GenerativeModel("gemini-pro")

def generate_study_plan(book_text):
    prompt = f"""
    Create a structured 7-day study plan from this textbook content.

    Format strictly like:
    Day 1: Topic
    Day 2: Topic
    ...
    Day 7: Topic

    Text:
    {book_text[:2000]}
    """

    response = model.generate_content(prompt)

    plan_lines = response.text.strip().split("\n")

    plan = []
    for line in plan_lines:
        if ":" in line:
            day, topic = line.split(":", 1)
            plan.append((day.strip(), topic.strip()))

    return plan
