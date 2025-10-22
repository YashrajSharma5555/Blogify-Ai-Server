# import os
# from dotenv import load_dotenv
# from langchain_community.document_loaders import TextLoader
# from langchain_text_splitters import RecursiveCharacterTextSplitter
# from langchain_openai import OpenAIEmbeddings
# from langchain_community.vectorstores import Qdrant
# from qdrant_client import QdrantClient
# from langchain_google_genai import GoogleGenerativeAIEmbeddings
# from langchain_core.documents import Document



# load_dotenv()


# # --- CONFIG ---
# QDRANT_URL = os.getenv("QDRANT_URL")
# API_KEY_GEMINI = os.getenv("API_KEY_GEMINI")
# # QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION")


# def indexing(blog:str, QdrantColl:str):
        
#     # --- 1. Load documents ---
#     # loader = TextLoader(file_path, encoding="utf-8")
#     # documents = loader.load()

#     documents = [Document(page_content=blog)]


#     # --- 2. Split into chunks ---
#     splitter = RecursiveCharacterTextSplitter(
#         chunk_size=500,
#         chunk_overlap=50,
#     )
#     texts = splitter.split_documents(documents)


#     # --- 3. Create embeddings ---
#     embeddings = GoogleGenerativeAIEmbeddings(
#         model="gemini-embedding-001",
#         google_api_key=API_KEY_GEMINI
#     )


#     # --- 4. Connect to Qdrant ---
#     qdrant = Qdrant.from_documents(
#         texts,
#         embeddings,
#         url=QDRANT_URL,
#         collection_name=QdrantColl,
#     )


import hashlib
import json
import os
from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_community.vectorstores import Qdrant
from qdrant_client import QdrantClient
from dotenv import load_dotenv

load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
API_KEY_GEMINI = os.getenv("API_KEY_GEMINI")
INDEX_FILE = "indexed_blogs.json"
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")

def get_vector_id(blog: str) -> str:
    return hashlib.md5(blog.encode("utf-8")).hexdigest()


def load_indexed_ids():
    if not os.path.exists(INDEX_FILE):
        return set()
    with open(INDEX_FILE, "r") as f:
        data = json.load(f)
    return set(data.get("vector_ids", []))


def save_indexed_id(vector_id: str):
    ids = load_indexed_ids()
    ids.add(vector_id)
    with open(INDEX_FILE, "w") as f:
        json.dump({"vector_ids": list(ids)}, f)


def indexing(blog: str, QdrantColl: str):
    vector_id = get_vector_id(blog)
    indexed_ids = load_indexed_ids()

    if vector_id in indexed_ids:
        print("Blog already indexed. Skipping...")
        return

    # Split blog into chunks
    documents = [Document(page_content=blog)]
    splitter = RecursiveCharacterTextSplitter(chunk_size=500, chunk_overlap=50)
    texts = splitter.split_documents(documents)

    # Generate embeddings
    embeddings = GoogleGenerativeAIEmbeddings(
        model="gemini-embedding-001",
        google_api_key=API_KEY_GEMINI
    )

    # Index in Qdrant
    qdrant = Qdrant.from_documents(
        texts,
        embeddings,
        url=QDRANT_URL,
        api_key=QDRANT_API_KEY,
        collection_name=QdrantColl,
        ids=[vector_id] * len(texts)
    )

    # Save the vector_id locally
    save_indexed_id(vector_id)
    print("Blog indexed successfully.")

