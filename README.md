# Agentic RAG Chatbot using MCP

This is an agent-based Retrieval-Augmented Generation (RAG) chatbot that can answer questions using uploaded documents of various formats (PDF, PPTX, CSV, DOCX, TXT/Markdown).

The architecture follows a multi-agent structure and incorporates an in-memory Model Context Protocol (MCP) as the communication mechanism between agents.

## Architecture

1. **CoordinatorAgent**: Orchestrates the workflow and acts as the interface between the Streamlit UI and other agents.
2. **IngestionAgent**: Parses and preprocesses diverse document formats.
3. **RetrievalAgent**: Handles text embeddings (HuggingFace) and vector database (FAISS) for semantic retrieval.
4. **LLMResponseAgent**: Uses the Groq API to format prompts with retrieved context and generate an answer.

The agents communicate exclusively by exchanging `MCPMessage` objects through an in-memory `MessageBus`.

## Setup Instructions

### Prerequisites
- Python 3.10+
- [Groq API Key](https://console.groq.com/keys)

### Installation

1. Clone this repository.
2. Install the required dependencies:
```bash
pip install -r requirements.txt
```

### Running the Application

1. Start the Streamlit application:
```bash
streamlit run app.py
```
2. Open the application in your browser (usually `http://localhost:8501`).
3. Enter your Groq API key in the sidebar.
4. Upload your documents (PDF, PPTX, CSV, DOCX, TXT).
5. Click **Process Documents**.
6. Ask multi-turn questions in the chat interface!

## Viewing Internal MCP Messages
You can view the underlying Model Context Protocol (MCP) messages passing between the agents in real-time by toggling the "Show internal messages" checkbox in the sidebar.
