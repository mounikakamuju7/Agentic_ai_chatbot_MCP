import uuid
import time
from typing import Optional, Dict
from core.mcp import MCPMessage, MessageBus

class CoordinatorAgent:
    def __init__(self, name: str, bus: MessageBus):
        self.name = name
        self.bus = bus
        self.bus.subscribe(self.name, self.handle_message)
        
        self._pending_results: Dict[str, dict] = {}
        
    def handle_message(self, message: MCPMessage):
        if message.type == "PARSED_DOCUMENT":
            store_msg = MCPMessage(
                trace_id=message.trace_id,
                type="STORE_CHUNKS",
                sender=self.name,
                receiver="RetrievalAgent",
                payload={"chunks": message.payload.get("chunks", [])}
            )
            self.bus.publish(store_msg)
            
        elif message.type == "CHUNKS_STORED":
            self._pending_results[message.trace_id] = {"status": "stored", "count": message.payload.get("count")}
            
        elif message.type == "RETRIEVAL_RESULT":
            llm_msg = MCPMessage(
                trace_id=message.trace_id,
                type="GENERATE_RESPONSE",
                sender=self.name,
                receiver="LLMResponseAgent",
                payload={
                    "query": message.payload.get("query"),
                    "retrieved_context": message.payload.get("retrieved_context")
                }
            )
            self.bus.publish(llm_msg)
            
        elif message.type == "LLM_RESPONSE":
            self._pending_results[message.trace_id] = {
                "status": "answered", 
                "answer": message.payload.get("answer"),
                "context_used": message.payload.get("context_used")
            }

    def process_upload(self, file_bytes: bytes, file_name: str, file_type: str) -> dict:
        trace_id = f"upload-{uuid.uuid4()}"
        msg = MCPMessage(
            trace_id=trace_id,
            type="UPLOAD_DOCUMENT",
            sender=self.name,
            receiver="IngestionAgent",
            payload={
                "file_bytes": file_bytes,
                "file_name": file_name,
                "file_type": file_type
            }
        )
        self.bus.publish(msg)
        
        timeout = 60
        start = time.time()
        while time.time() - start < timeout:
            if trace_id in self._pending_results:
                return self._pending_results.pop(trace_id)
            time.sleep(0.1)
        return {"status": "error", "message": "Timeout processing document"}

    def answer_query(self, query: str) -> dict:
        trace_id = f"query-{uuid.uuid4()}"
        msg = MCPMessage(
            trace_id=trace_id,
            type="RETRIEVE_CONTEXT",
            sender=self.name,
            receiver="RetrievalAgent",
            payload={
                "query": query,
                "top_k": 5
            }
        )
        self.bus.publish(msg)
        
        timeout = 60
        start = time.time()
        while time.time() - start < timeout:
            if trace_id in self._pending_results:
                return self._pending_results.pop(trace_id)
            time.sleep(0.1)
        return {"status": "error", "message": "Timeout generating answer"}
