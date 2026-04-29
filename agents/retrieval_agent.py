from typing import List, Dict
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_core.documents import Document
from core.mcp import MCPMessage, MessageBus

class RetrievalAgent:
    def __init__(self, name: str, bus: MessageBus):
        self.name = name
        self.bus = bus
        self.bus.subscribe(self.name, self.handle_message)
        
        self.embeddings = HuggingFaceEmbeddings(model_name="all-MiniLM-L6-v2")
        self.vector_store = None

    def handle_message(self, message: MCPMessage):
        if message.type == "STORE_CHUNKS":
            self.store_chunks(message)
        elif message.type == "RETRIEVE_CONTEXT":
            self.retrieve_context(message)

    def store_chunks(self, message: MCPMessage):
        chunks = message.payload.get("chunks", [])
        if not chunks:
            return
            
        docs = [
            Document(page_content=chunk["text"], metadata=chunk.get("metadata", {}))
            for chunk in chunks
        ]
        
        if self.vector_store is None:
            self.vector_store = FAISS.from_documents(docs, self.embeddings)
        else:
            self.vector_store.add_documents(docs)
            
        response_msg = MCPMessage(
            trace_id=message.trace_id,
            type="CHUNKS_STORED",
            sender=self.name,
            receiver=message.sender,
            payload={"status": "success", "count": len(chunks)}
        )
        self.bus.publish(response_msg)

    def retrieve_context(self, message: MCPMessage):
        query = message.payload.get("query", "")
        top_k = message.payload.get("top_k", 5)
        
        retrieved_context = []
        if self.vector_store is not None and query:
            docs = self.vector_store.similarity_search(query, k=top_k)
            retrieved_context = [
                f"[Source: {doc.metadata.get('source', 'Unknown')}]\n{doc.page_content}"
                for doc in docs
            ]
            
        response_msg = MCPMessage(
            trace_id=message.trace_id,
            type="RETRIEVAL_RESULT",
            sender=self.name,
            receiver=message.sender,
            payload={
                "query": query,
                "retrieved_context": retrieved_context
            }
        )
        self.bus.publish(response_msg)
