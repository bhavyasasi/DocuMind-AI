# 📚 DocuMind AI – Intelligent Document Assistant

## About the Project
DocuMind AI is an AI-powered PDF chatbot that allows users to upload PDF documents and ask questions about their content.

It uses Retrieval-Augmented Generation (RAG) to retrieve relevant information from uploaded documents and generate accurate answers.

## Features
- Upload PDF documents.
- Extract text from PDFs.
- Split text into smaller chunks.
- Generate embeddings using Gemini.
- Store and search vectors using FAISS.
- Ask questions about PDF content.
- Display source page numbers.
- Save chat history using SQLite.
- Continue previous conversations.

## Technologies Used
- Python
- Streamlit
- Google Gemini API
- FAISS
- SQLite
- PyPDF
- LangChain Text Splitters

## How to Run

1. Clone the repository.
2. Install dependencies using `pip install -r requirements.txt`.
3. Create a `.env` file and add your Gemini API key.
4. Run the application:

`streamlit run app.py`

## Project Type
AI | RAG | PDF Chatbot | Document Assistant