import gradio as gr
import requests
from PyPDF2 import PdfReader
from docx import Document
import json

# Ollama API setup
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:0.5b"  # Ensure this model is pulled in Ollama

# Function to extract text from uploaded files
def extract_text(file):
    filename = file.name
    text = ""
    if filename.endswith(".pdf"):
        reader = PdfReader(filename)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    elif filename.endswith(".docx"):
        doc = Document(filename)
        text = "\n".join([p.text for p in doc.paragraphs if p.text.strip() != ""])
    elif filename.endswith(".txt"):
        with open(filename, "r", encoding="utf-8") as f:
            text = f.read()
    else:
        return "Unsupported file type."
    return text.strip()

# Helper function to call Ollama (handles streaming JSON properly)
def ollama_generate(prompt, max_tokens=1000):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "temperature": 0.2,
                "max_tokens": max_tokens,
                "stream": True  # enforce streaming
            },
            stream=True
        )

        full_output = ""
        for line in response.iter_lines(decode_unicode=True):
            if not line:
                continue
            try:
                obj = json.loads(line)
                if "response" in obj:
                    full_output += obj["response"]
                if obj.get("done", False):
                    break
            except json.JSONDecodeError:
                continue

        return full_output.strip() if full_output else "No response content."
    except Exception as e:
        return f"Error connecting to Ollama API: {e}"

# Function to summarize content and optionally answer a question
def summarize_content(file, user_question=None):
    text = extract_text(file)
    if text.startswith("Unsupported"):
        return text

    base_prompt = f"""
    You are a legal assistant. Summarize the content clearly.

    Content Text:
    {text}
    """
    summary = ollama_generate(base_prompt, max_tokens=800)

    if user_question and user_question.strip() != "":
        qa_prompt = f"""
        You are a legal assistant. The content text is:
        {text}

        Answer the following question accurately:
        {user_question}
        """
        answer = ollama_generate(qa_prompt, max_tokens=500)
        return f"---Summary---\n{summary}\n\n---Q&A---\nQuestion: {user_question}\nAnswer: {answer}"

    return f"---Summary---\n{summary}"

# Gradio Interface
iface = gr.Interface(
    fn=summarize_content,
    inputs=[
        gr.File(file_types=[".pdf", ".docx", ".txt"], label="Upload Content"),
        gr.Textbox(lines=2, placeholder="Optional: Ask a question about this content", label="Ask Question")
    ],
    outputs=gr.Textbox(lines=20, placeholder="Summary and Q&A will appear here..."),
    title="Automated Legal Document Analyzer",
    description="Upload a content and get a structured summary. Optionally, ask a question about the content."
)

iface.launch()
