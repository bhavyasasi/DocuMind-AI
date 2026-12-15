
import os
import streamlit as st
from google import genai
from google.genai import types
from dotenv import load_dotenv

# Load API key from local .env file
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

# If API key is not found locally, get it from Streamlit Cloud Secrets
if not api_key:
    api_key = st.secrets["GEMINI_API_KEY"]

# Create Gemini client
client = genai.Client(api_key=api_key)


# Generate embeddings for PDF chunks
def generate_embeddings(chunks):

    texts = [chunk["text"] for chunk in chunks]

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=texts,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_DOCUMENT"
        )
    )

    embeddings = [
        item.values for item in response.embeddings
    ]

    return embeddings


# Generate embedding for user question
def generate_query_embedding(question):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question,
        config=types.EmbedContentConfig(
            task_type="RETRIEVAL_QUERY"
        )
    )

    return response.embeddings[0].values
