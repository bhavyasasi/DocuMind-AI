
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

client = genai.Client()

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
