
from google import genai
from dotenv import load_dotenv

load_dotenv()

client = genai.Client()


def generate_answer(question, relevant_chunks):

    context = ""

    for chunk in relevant_chunks:
        context += f"\nPage {chunk['page']}:\n{chunk['text']}\n"

    prompt = f"""
    Answer the question using ONLY the information
    provided in the PDF context below.

    If the answer is not available in the context,
    say: "The answer is not found in the PDF."

    PDF Context:
    {context}

    Question:
    {question}

    Give a clear and simple answer.
    """

    response = client.models.generate_content(
        model="gemini-3.5-flash-lite",
        contents=prompt
    )

    return response.text
