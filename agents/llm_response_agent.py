import os
from groq import Groq
from core.mcp import MCPMessage, MessageBus

class LLMResponseAgent:
    def __init__(self, name: str, bus: MessageBus):
        self.name = name
        self.bus = bus
        self.bus.subscribe(self.name, self.handle_message)
        
        self.client = Groq(api_key=os.environ.get("GROQ_API_KEY", ""))

    def handle_message(self, message: MCPMessage):
        if message.type == "GENERATE_RESPONSE":
            self.generate_response(message)

    def generate_response(self, message: MCPMessage):
        query = message.payload.get("query", "")
        retrieved_context = message.payload.get("retrieved_context", [])
        
        context_str = "\n\n".join(retrieved_context)
        
        prompt = f"""You are a helpful AI assistant answering questions based on the provided documents.
        
Context:
{context_str}

User Question: {query}

Answer the question based only on the provided context. If the answer is not in the context, say so.
"""

        try:
            chat_completion = self.client.chat.completions.create(
                messages=[
                    {"role": "system", "content": "You are a specialized RAG assistant."},
                    {"role": "user", "content": prompt}
                ],
                model="llama-3.1-8b-instant", 
                temperature=0.3,
            )
            response_text = chat_completion.choices[0].message.content
        except Exception as e:
            response_text = f"Error generating response from Groq API: {str(e)}"
            
        response_msg = MCPMessage(
            trace_id=message.trace_id,
            type="LLM_RESPONSE",
            sender=self.name,
            receiver=message.sender,
            payload={
                "answer": response_text,
                "context_used": retrieved_context
            }
        )
        self.bus.publish(response_msg)
