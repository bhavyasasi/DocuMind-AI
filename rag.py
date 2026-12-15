
import os
import streamlit as st
from google import genai
from dotenv import load_dotenv

# Load API key from local .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# If API key is not found locally, get it from Streamlit Cloud Secrets
if not api_key:
    api_key = st.secrets["GEMINI_API_KEY"]

# Create Gemini client
client = genai.Client(api_key=api_key)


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
