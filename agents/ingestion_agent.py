import io
import pandas as pd
import fitz  # PyMuPDF
from docx import Document
from pptx import Presentation
from core.mcp import MCPMessage, MessageBus

class IngestionAgent:
    def __init__(self, name: str, bus: MessageBus):
        self.name = name
        self.bus = bus
        self.bus.subscribe(self.name, self.handle_message)
        
    def handle_message(self, message: MCPMessage):
        if message.type == "UPLOAD_DOCUMENT":
            self.process_document(message)
            
    def process_document(self, message: MCPMessage):
        file_bytes = message.payload.get("file_bytes")
        file_name = message.payload.get("file_name")
        file_type = message.payload.get("file_type")
        
        text = ""
        try:
            if file_type == "pdf":
                doc = fitz.open(stream=file_bytes, filetype="pdf")
                for page in doc:
                    text += page.get_text() + "\n"
            elif file_type == "docx":
                doc = Document(io.BytesIO(file_bytes))
                for para in doc.paragraphs:
                    text += para.text + "\n"
            elif file_type == "pptx":
                prs = Presentation(io.BytesIO(file_bytes))
                for slide in prs.slides:
                    for shape in slide.shapes:
                        if hasattr(shape, "text"):
                            text += shape.text + "\n"
            elif file_type == "csv":
                df = pd.read_csv(io.BytesIO(file_bytes))
                text = df.to_string()
            elif file_type in ["txt", "md", "markdown"]:
                text = file_bytes.decode("utf-8")
        except Exception as e:
            text = f"Error processing {file_name}: {str(e)}"
            
        chunks = self.chunk_text(text, source=file_name)
        
        response_msg = MCPMessage(
            trace_id=message.trace_id,
            type="PARSED_DOCUMENT",
            sender=self.name,
            receiver=message.sender,
            payload={
                "file_name": file_name,
                "chunks": chunks
            }
        )
        self.bus.publish(response_msg)
        
    def chunk_text(self, text: str, source: str, chunk_size: int = 1000, overlap: int = 200) -> list:
        from langchain_text_splitters import RecursiveCharacterTextSplitter
        
        text_splitter = RecursiveCharacterTextSplitter(
            chunk_size=chunk_size,
            chunk_overlap=overlap,
            length_function=len,
            is_separator_regex=False,
        )
        texts = text_splitter.split_text(text)
        
        chunks = []
        for t in texts:
            chunks.append({"text": t, "metadata": {"source": source}})
        return chunks
