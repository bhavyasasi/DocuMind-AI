
import streamlit as st
import os
import json
import uuid
import faiss

from pdf_reader import extract_text
from chunking import create_chunks
from embeddings import generate_embeddings, generate_query_embedding
from vector_store import create_faiss_index, search_similar_chunks
from rag import generate_answer

from db import (
    create_tables,
    create_chat,
    save_message,
    get_messages,
    get_all_chats,
    update_chat_files,
    get_chat_files
)


create_tables()


# Page configuration
st.set_page_config(
    page_title="DocuMind AI",
    page_icon="📚",
    layout="wide"
)


st.markdown("""
<style>

/* Main background */
.stApp {
    background-color: #0B0F14 !important;
    color: #F1F5F9;
}

/* Main content */
.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1200px;
}

/* Top navbar */
header[data-testid="stHeader"] {
    background-color: #0B0F14 !important;
}

/* Footer and bottom chat area */
[data-testid="stBottom"],
[data-testid="stBottom"] > div,
[data-testid="stBottom"] > div > div,
.stChatInputContainer {
    background-color: #0B0F14 !important;
}

/* Headings */
h1, h2, h3 {
    color: #F1F5F9 !important;
}

/* Normal text */
p, label, span {
    color: #CBD5E1;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background-color: #161D27;
    border-right: 1px solid #252D38;
}

/* Sidebar headings */
section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #CBD5E1 !important;
}

/* Buttons */
.stButton > button {
    background-color: #161D27;
    color: #F1F5F9 !important;
    border: 1px solid #303B49;
    border-radius: 9px;
    padding: 10px;
    font-weight: 600;
}

.stButton > button:hover {
    background-color: #252F3D;
    border-color: #64748B;
}

/* PDF upload area */
[data-testid="stFileUploader"] {
    background-color: #0B0F14 !important;
    border: 1px solid #303B49;
    border-radius: 12px;
    padding: 18px;
}

/* Inner file uploader box */
[data-testid="stFileUploaderDropzone"] {
    background-color: #0B0F14 !important;
    border: 1px solid #303B49 !important;
    border-radius: 9px;
}

/* Chat messages */
[data-testid="stChatMessage"] {
    background-color: #161D27;
    border: 1px solid #303B49;
    border-radius: 12px;
    padding: 16px;
    margin-bottom: 12px;
}

/* Chat input */
[data-testid="stChatInput"],
[data-testid="stChatInput"] > div {
    background-color: #0B0F14 !important;
    border: 1px solid #303B49 !important;
    border-radius: 12px;
}

/* Metrics */
[data-testid="stMetric"] {
    background-color: #161D27;
    border: 1px solid #303B49;
    border-radius: 12px;
    padding: 16px;
}

/* Dividers */
hr {
    border-color: #303B49;
}

/* Main DocuMind AI title */
.main-title {
    font-size: 38px;
    font-weight: 750;
    text-align: center;
    color: #CBD5E1;
    margin-bottom: 8px;
}

/* Subtitle */
.subtitle {
    text-align: center;
    color: #94A3B8;
    font-size: 16px;
    margin-bottom: 30px;
}

</style>
""", unsafe_allow_html=True)


# SESSION STATE
if "pdf_processed" not in st.session_state:
    st.session_state.pdf_processed = False

if "current_chat" not in st.session_state:
    st.session_state.current_chat = None

if "viewing_history" not in st.session_state:
    st.session_state.viewing_history = False

if "document_paths" not in st.session_state:
    st.session_state.document_paths = None


# SIDEBAR
with st.sidebar:

    st.title("🔎 DocuMind AI")

    st.caption("INTELLIGENT DOCUMENT ASSISTANT")

    if st.button("＋ New Chat", use_container_width=True):

        st.session_state.current_chat = None
        st.session_state.viewing_history = False

        st.rerun()

    st.divider()

    st.subheader("🗑️ Chat History")

    chats = get_all_chats()

    for chat in chats:

        if st.button(
            chat["title"],
            key=f"chat_{chat['id']}",
            use_container_width=True
        ):

            chat_id = chat["id"]
            files = get_chat_files(chat_id)

            if (
                files
                and files["pdf_path"]
                and files["chunks_path"]
                and files["index_path"]
                and all(os.path.exists(files[key]) for key in [
                    "pdf_path", "chunks_path", "index_path"
                ])
            ):

                with open(files["chunks_path"], "r") as file:
                    st.session_state.chunks = json.load(file)

                st.session_state.index = faiss.read_index(
                    files["index_path"]
                )

                st.session_state.pdf_name = os.path.basename(
                    files["pdf_path"]
                )

                st.session_state.document_paths = {
                    "pdf_path": files["pdf_path"],
                    "chunks_path": files["chunks_path"],
                    "index_path": files["index_path"]
                }

                st.session_state.pdf_processed = True
                st.session_state.viewing_history = False

            else:

                st.session_state.pdf_processed = False
                st.session_state.viewing_history = True
                st.session_state.document_paths = None

            st.session_state.current_chat = chat_id

            st.rerun()


# MAIN PAGE
st.markdown("""
<div class="main-title">
     DocuMind AI
</div>

<div class="subtitle">
    Your intelligent AI-powered document assistant
</div>
""", unsafe_allow_html=True)

st.divider()


# PDF UPLOAD
st.subheader(" 📄 Upload Your Document")

pdf = st.file_uploader(
    "Choose your PDF document",
    type=["pdf"]
)


# PROCESS PDF
if st.button("⚡ Process PDF", use_container_width=True):

    if pdf is None:

        st.warning("Please upload a PDF first.")

    else:

        with st.spinner("Processing your document..."):

            pages = extract_text(pdf)

            if not pages:

                st.error("No readable text found in this PDF.")

            else:

                chunks = create_chunks(pages)
                embeddings = generate_embeddings(chunks)
                index = create_faiss_index(embeddings)

                document_id = uuid.uuid4().hex

                folder = os.path.join("documents", document_id)
                os.makedirs(folder, exist_ok=True)

                pdf_path = os.path.join(folder, "document.pdf")

                with open(pdf_path, "wb") as file:
                    file.write(pdf.getvalue())

                chunks_path = os.path.join(folder, "chunks.json")

                with open(chunks_path, "w") as file:
                    json.dump(chunks, file)

                index_path = os.path.join(folder, "index.faiss")

                faiss.write_index(index, index_path)

                st.session_state.chunks = chunks
                st.session_state.index = index
                st.session_state.pdf_processed = True
                st.session_state.pdf_name = pdf.name

                st.session_state.document_paths = {
                    "pdf_path": pdf_path,
                    "chunks_path": chunks_path,
                    "index_path": index_path
                }

                st.session_state.current_chat = None
                st.session_state.viewing_history = False

                st.success("Document processed successfully!")

                col1, col2 = st.columns(2)

                with col1:
                    st.metric("Total Pages", len(pages))

                with col2:
                    st.metric("Total Chunks", len(chunks))


st.divider()


# CHAT SECTION
st.subheader("💬 Chat with Your PDF")

current_chat = st.session_state.current_chat

if current_chat is not None:

    messages = get_messages(current_chat)

    for message in messages:

        with st.chat_message(message["role"]):

            st.write(message["content"])

            if message["source_pages"]:

                st.caption(
                    "📌 Source Pages: " +
                    ", ".join(
                        str(page)
                        for page in message["source_pages"]
                    )
                )

else:

    st.info("Upload a PDF and ask your first question to begin.")


# CHAT INPUT
question = st.chat_input(
    "Ask anything about your document...",
    disabled=not st.session_state.pdf_processed
)


if st.session_state.viewing_history:

    st.warning(
        "This old conversation does not have saved PDF files. "
        "Please upload and process its PDF again."
    )


if question:

    if st.session_state.current_chat is None:

        chat_id = create_chat(question[:30])

        st.session_state.current_chat = chat_id

        paths = st.session_state.document_paths

        update_chat_files(
            chat_id,
            paths["pdf_path"],
            paths["chunks_path"],
            paths["index_path"]
        )

    else:

        chat_id = st.session_state.current_chat


    save_message(
        chat_id,
        "user",
        question
    )


    with st.spinner("🔍 Finding your answer..."):

        query_embedding = generate_query_embedding(question)

        results = search_similar_chunks(
            st.session_state.index,
            query_embedding,
            st.session_state.chunks,
            top_k=3
        )

        answer = generate_answer(question, results)

        source_pages = sorted({
            chunk["page"] for chunk in results
        })


    save_message(
        chat_id,
        "assistant",
        answer,
        source_pages
    )

    st.rerun()
