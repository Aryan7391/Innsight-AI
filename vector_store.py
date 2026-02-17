import os
import chromadb
from sentence_transformers import SentenceTransformer
import streamlit as st

@st.cache_resource
def get_embedding_model():
    return SentenceTransformer("all-MiniLM-L6-v2")
CHROMA_PATH = "storage/chroma_db"

os.makedirs(CHROMA_PATH, exist_ok=True)

# Persistent Chroma client
client = chromadb.PersistentClient(path=CHROMA_PATH)

collection = client.get_or_create_collection(
    name="innsight_documents"
)

_embedding_model = None


def get_embedding_model():
    global _embedding_model
    if _embedding_model is None:
        _embedding_model = SentenceTransformer("all-MiniLM-L6-v2")
    return _embedding_model


def chunk_text(text, chunk_size=500):
    words = text.split()
    chunks = []
    for i in range(0, len(words), chunk_size):
        chunks.append(" ".join(words[i:i + chunk_size]))
    return chunks


def add_document(text, metadata, file_hash):
    model = get_embedding_model()
    chunks = chunk_text(text)

    if not chunks:
        return

    embeddings = model.encode(chunks).tolist()

    ids = [f"{file_hash}_{i}" for i in range(len(chunks))]

    metadatas = [{
        "file_hash": file_hash,
        "filename": metadata["filename"],
        "file_type": metadata["file_type"]
    } for _ in chunks]

    collection.add(
        embeddings=embeddings,
        documents=chunks,
        ids=ids,
        metadatas=metadatas
    )


def delete_by_file_hash(file_hash):
    results = collection.get(where={"file_hash": file_hash})
    if results["ids"]:
        collection.delete(ids=results["ids"])


def query_vector_store(query, top_k=5):
    model = get_embedding_model()

    query_embedding = model.encode([query]).tolist()

    results = collection.query(
        query_embeddings=query_embedding,
        n_results=top_k
    )

    if not results["documents"]:
        return []

    return results["documents"][0]


def get_vector_count():
    return collection.count()
