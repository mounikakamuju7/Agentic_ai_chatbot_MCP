import streamlit as st
import os
from dotenv import load_dotenv

load_dotenv()

st.set_page_config(page_title="Agentic RAG Chatbot", layout="wide")

from core.mcp import MessageBus
from agents.coordinator_agent import CoordinatorAgent
from agents.ingestion_agent import IngestionAgent
from agents.retrieval_agent import RetrievalAgent
from agents.llm_response_agent import LLMResponseAgent

if "initialized" not in st.session_state:
    st.session_state.bus = MessageBus()
    st.session_state.coordinator = CoordinatorAgent("CoordinatorAgent", st.session_state.bus)
    st.session_state.ingestion = IngestionAgent("IngestionAgent", st.session_state.bus)
    st.session_state.retrieval = RetrievalAgent("RetrievalAgent", st.session_state.bus)
    st.session_state.llm = LLMResponseAgent("LLMResponseAgent", st.session_state.bus)
    st.session_state.initialized = True

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

st.title("Agentic RAG Chatbot (MCP Architecture)")

with st.sidebar:
    st.header("1. Settings")
    if os.environ.get("GROQ_API_KEY"):
        st.success("Groq API Key configured.")
    
    groq_api_key = st.text_input("Update Groq API Key", type="password", value="")
    if groq_api_key:
        os.environ["GROQ_API_KEY"] = groq_api_key
        st.session_state.llm.client.api_key = groq_api_key

    st.header("2. Upload Documents")
    uploaded_files = st.file_uploader("Upload PDFs, PPTXs, CSVs, DOCXs, TXTs", accept_multiple_files=True)
    
    if st.button("Process Documents"):
        if not uploaded_files:
            st.warning("Please upload files first.")
        else:
            with st.spinner("Processing documents with IngestionAgent & RetrievalAgent..."):
                for uploaded_file in uploaded_files:
                    file_name = uploaded_file.name
                    file_type = file_name.split(".")[-1].lower()
                    file_bytes = uploaded_file.read()
                    
                    res = st.session_state.coordinator.process_upload(file_bytes, file_name, file_type)
                    if res.get("status") == "stored":
                        st.success(f"Processed {file_name}: {res.get('count')} chunks stored.")
                    else:
                        st.error(f"Failed to process {file_name}: {res.get('message')}")
                        
    st.header("3. MCP Logs")
    if st.checkbox("Show internal messages"):
        for log in st.session_state.bus.logs:
            st.json(log.model_dump())

st.header("Chat")

for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "context" in msg:
            with st.expander("View Source Context"):
                for ctx in msg["context"]:
                    st.markdown(f"```\n{ctx}\n```")

user_query = st.chat_input("Ask a question about the documents...")

if user_query:
    if not os.environ.get("GROQ_API_KEY"):
        st.error("Please enter your Groq API Key in the sidebar.")
    else:
        st.session_state.chat_history.append({"role": "user", "content": user_query})
        with st.chat_message("user"):
            st.markdown(user_query)
            
        with st.chat_message("assistant"):
            with st.spinner("Agents are thinking..."):
                res = st.session_state.coordinator.answer_query(user_query)
                
                if res.get("status") == "answered":
                    answer = res.get("answer")
                    context = res.get("context_used")
                    
                    st.markdown(answer)
                    with st.expander("View Source Context"):
                        for ctx in context:
                            st.markdown(f"```\n{ctx}\n```")
                            
                    st.session_state.chat_history.append({
                        "role": "assistant", 
                        "content": answer,
                        "context": context
                    })
                else:
                    st.error("Failed to generate response: " + res.get("message", ""))
