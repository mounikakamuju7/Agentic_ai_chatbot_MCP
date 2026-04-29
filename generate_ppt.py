from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.enum.text import PP_ALIGN

def create_presentation():
    prs = Presentation()

    # Title Slide
    slide = prs.slides.add_slide(prs.slide_layouts[0])
    title = slide.shapes.title
    subtitle = slide.placeholders[1]
    title.text = "Agentic RAG Chatbot using MCP"
    subtitle.text = "Multi-Format Document QA System\nPowered by Groq & Streamlit"

    # Slide 2: Agent-based Architecture
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Agent-Based Architecture with MCP"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "The system uses an in-memory Model Context Protocol (MCP) to manage messages between 4 specialized agents:"
    p = tf.add_paragraph()
    p.text = "1. CoordinatorAgent: Routes UI requests and manages workflow."
    p.level = 1
    p = tf.add_paragraph()
    p.text = "2. IngestionAgent: Parses multiple formats (PDF, DOCX, PPTX, CSV, TXT) and creates chunks."
    p.level = 1
    p = tf.add_paragraph()
    p.text = "3. RetrievalAgent: Manages HuggingFace Embeddings & FAISS Vector DB."
    p.level = 1
    p = tf.add_paragraph()
    p.text = "4. LLMResponseAgent: Compiles context and calls Groq API for responses."
    p.level = 1

    # Slide 3: System Flow Diagram
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "System Flow & Message Passing"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "MCP Event Flow:"
    p = tf.add_paragraph()
    p.text = "User Uploads File -> Coordinator -> [UPLOAD_DOCUMENT]"
    p.level = 1
    p = tf.add_paragraph()
    p.text = "[UPLOAD_DOCUMENT] -> IngestionAgent -> [PARSED_DOCUMENT]"
    p.level = 1
    p = tf.add_paragraph()
    p.text = "[PARSED_DOCUMENT] -> RetrievalAgent -> [CHUNKS_STORED]"
    p.level = 1
    p = tf.add_paragraph()
    p.text = "User Asks Question -> Coordinator -> [RETRIEVE_CONTEXT]"
    p.level = 1
    p = tf.add_paragraph()
    p.text = "[RETRIEVE_CONTEXT] -> RetrievalAgent -> [RETRIEVAL_RESULT]"
    p.level = 1
    p = tf.add_paragraph()
    p.text = "[RETRIEVAL_RESULT] -> LLMResponseAgent -> [LLM_RESPONSE] -> UI"
    p.level = 1

    # Slide 4: Tech Stack
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Tech Stack"
    content = slide.placeholders[1]
    tf = content.text_frame
    p = tf.add_paragraph()
    p.text = "Frontend: Streamlit"
    p = tf.add_paragraph()
    p.text = "LLM API: Groq (llama-3.1-8b-instant)"
    p = tf.add_paragraph()
    p.text = "Embeddings: HuggingFace (all-MiniLM-L6-v2)"
    p = tf.add_paragraph()
    p.text = "Vector DB: FAISS"
    p = tf.add_paragraph()
    p.text = "Document Parsers: PyMuPDF, python-pptx, python-docx, pandas"

    # Slide 5: Challenges & Future Scope
    slide = prs.slides.add_slide(prs.slide_layouts[1])
    title = slide.shapes.title
    title.text = "Challenges & Future Scope"
    content = slide.placeholders[1]
    tf = content.text_frame
    tf.text = "Challenges:"
    p = tf.add_paragraph()
    p.text = "Handling diverse document formats gracefully (e.g. CSVs vs PDFs)."
    p.level = 1
    p = tf.add_paragraph()
    p.text = "Mapping asynchronous MCP messages to Streamlit's synchronous UI flow."
    p.level = 1
    p = tf.add_paragraph()
    p.text = "Future Improvements:"
    p.level = 0
    p = tf.add_paragraph()
    p.text = "Implement true async/pub-sub for scale (e.g. RabbitMQ / Redis)."
    p.level = 1
    p = tf.add_paragraph()
    p.text = "Add conversational memory to the LLMResponseAgent context."
    p.level = 1

    prs.save('Architecture_Presentation.pptx')
    print("Presentation created successfully as 'Architecture_Presentation.pptx'")

if __name__ == "__main__":
    create_presentation()
