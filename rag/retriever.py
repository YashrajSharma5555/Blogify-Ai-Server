# retrieval

from dotenv import load_dotenv
from langchain_openai import OpenAIEmbeddings
from langchain_qdrant import QdrantVectorStore
from openai import OpenAI
import os
from langchain_google_genai import GoogleGenerativeAIEmbeddings


load_dotenv()

QDRANT_URL = os.getenv("QDRANT_URL")
# QDRANT_COLLECTION = os.getenv("QDRANT_COLLECTION")
API_KEY_GEMINI = os.getenv("API_KEY_GEMINI")
QDRANT_API_KEY = os.getenv("QDRANT_API_KEY")


openai_client = OpenAI(
    api_key=os.getenv("OPENAI_API_KEY_GEMINI"),
    base_url="https://generativelanguage.googleapis.com/v1beta/openai/",
)


embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001",
    google_api_key=API_KEY_GEMINI
)



def retrieve(user_query:str, QdrantColl:str):


    vector_db = QdrantVectorStore.from_existing_collection(
    url=QDRANT_URL,
    api_key=QDRANT_API_KEY,
    collection_name=QdrantColl,
    embedding=embedding_model,
)

    # Take user input
    # user_query = input("what is amazon")

    # relevant chunks from the vector database
    search_results = vector_db.similarity_search(query=user_query)

    context = "\n\n\n".join([f"Page Content: {result.page_content}\n" for result in search_results])

    SYSTEM_PROMPT = f"""
    You are a helpful AI assistant who answers user query based on the available context retrieved from a PDF file along with page_content and page_number.

    You should only answer the user based on the following context and navigate the user to open the right page number to know more.

    Context:
    {context}
    """

    response = openai_client.chat.completions.create(
        model = "gemini-2.5-flash",
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_query}
        ]
    )
    return response.choices[0].message.content

    # print(model_resp)

    # print("AI Assistant: ", response.choices[0].message.content)

