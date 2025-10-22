from fastapi import FastAPI
import uvicorn
from model import model
from rag.indexing import indexing
from rag.retriever import retrieve
from typing import Optional
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel



app = FastAPI()


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],  # GET, POST, OPTIONS, etc.
    allow_headers=["*"],
)


class QueryModel(BaseModel):
    query: str


class RAGRequest(BaseModel):
    query: str
    QdrantColl: str
    blog: Optional[str] = None

@app.post("/rag")
def rag(payload: RAGRequest):
    print("blog Content", payload.blog)
    indexing(blog=payload.blog, QdrantColl=payload.QdrantColl)

    response = retrieve(payload.query, payload.QdrantColl)
    return {"response": response}


@app.post("/chat")
def chat(payload:QueryModel):
    response = model(payload.query)
    return {"response": response}





if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)