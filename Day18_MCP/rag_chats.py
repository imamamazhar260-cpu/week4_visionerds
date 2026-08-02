import os
import sys

from langchain_community.document_loaders import PyPDFLoader
from langchain_experimental.text_splitter import SemanticChunker
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from langchain_core.documents import Document

from rank_bm25 import BM25Okapi


embedding_model = HuggingFaceEmbeddings(
    model_name="BAAI/bge-m3"
)

DB_PATH = "chroma_db"
PDF_PATH = "Data/week 12-13.pdf"


if os.path.exists(DB_PATH):
    print("Loading Existing ChromaDB...", file=sys.stderr)

    vector_db = Chroma(
        persist_directory=DB_PATH,
        embedding_function=embedding_model
    )

else:

    print("ChromaDB not found.")
    print("Creating Vector Database...\n")

    loader = PyPDFLoader(PDF_PATH)

    documents = loader.load()

    print(f"Pages Loaded : {len(documents)}")

    text_splitter = SemanticChunker(
        embeddings=embedding_model
    )

    chunks = text_splitter.split_documents(documents)

    print(f"Chunks Created : {len(chunks)}")

    vector_db = Chroma.from_documents(
        documents=chunks,
        embedding=embedding_model,
        persist_directory=DB_PATH
    )

    print("Vector Database Created Successfully")


data = vector_db.get()

texts = data["documents"]

metadatas = data["metadatas"]

tokenized_texts = [
    text.split()
    for text in texts
]

bm25 = BM25Okapi(tokenized_texts)

print("\nHybrid Retriever Ready", file=sys.stderr)

def dense_search(query, k=3):

    results = vector_db.similarity_search_with_score(
        query=query,
        k=k
    )

    return results


def keyword_search(query, k=3):

    scores = bm25.get_scores(query.split())

    ranked_indices = sorted(
        range(len(scores)),
        key=lambda i: scores[i],
        reverse=True
    )

    documents = []

    for i in ranked_indices[:k]:

        documents.append(
            Document(
                page_content=texts[i],
                metadata=metadatas[i]
            )
        )

    return documents


def hybrid_search(query, k=5):

    dense_results = dense_search(query, k=3)

    keyword_results = keyword_search(query, k=3)

    final_results = []

    seen = set()

    for doc, score in dense_results:

        if doc.page_content not in seen:

            final_results.append(
                {
                    "document": doc,
                    "score": score,
                    "source": "Dense"
                }
            )

            seen.add(doc.page_content)

    for doc in keyword_results:

        if doc.page_content not in seen:

            final_results.append(
                {
                    "document": doc,
                    "score": None,
                    "source": "BM25"
                }
            )

            seen.add(doc.page_content)

    return final_results[:k]


def create_context(retrieved_docs):

    context = ""

    for i, item in enumerate(retrieved_docs[:2], start=1):

        doc = item["document"]

        page = doc.metadata.get("page", 0) + 1

        context += (
            f"[Source {i} | Page {page}]\n"
            f"{doc.page_content[:350]}\n\n"
        )

    return context


# =====================================================
# Function that the MCP Server will expose as a tool
# =====================================================

def search_vector(query):

    retrieved_docs = hybrid_search(query)

    context = create_context(retrieved_docs)

    return context