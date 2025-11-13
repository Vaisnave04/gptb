import gradio as gr
import requests
from PyPDF2 import PdfReader
from docx import Document
from docx.shared import Pt
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
import json
import os

print("Vaisnave I M - URK22CS3008")

# Ollama API setup
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:0.5b"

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

# Helper function to call Ollama
def ollama_generate(prompt, max_tokens=1000):
    try:
        response = requests.post(
            OLLAMA_URL,
            json={
                "model": MODEL_NAME,
                "prompt": prompt,
                "temperature": 0.2,
                "max_tokens": max_tokens,
                "stream": True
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

# Function to get different summary levels
def get_summaries(text):
    # Short summary
    short_prompt = f"Provide a 1-2 sentence summary of this text:\n\n{text[:2000]}"
    short_summary = ollama_generate(short_prompt, max_tokens=100)
    
    # Medium summary
    medium_prompt = f"Provide a one paragraph summary of this text:\n\n{text[:3000]}"
    medium_summary = ollama_generate(medium_prompt, max_tokens=300)
    
    # Detailed summary
    detailed_prompt = f"Provide a detailed section-wise analysis with headings:\n\n{text[:4000]}"
    detailed_summary = ollama_generate(detailed_prompt, max_tokens=800)
    
    return short_summary, medium_summary, detailed_summary

# Function to extract key clauses/themes
def extract_key_points(text):
    prompt = f"""
    Extract and list key clauses, themes, or important points from this text.
    Format as bullet points.
    
    Text:
    {text[:3000]}
    """
    return ollama_generate(prompt, max_tokens=500)

# Main analysis function
def analyze_document(file, user_question=None, summary_level="Medium"):
    text = extract_text(file)
    if text.startswith("Unsupported"):
        return text, "", "", ""
    
    # Get summaries
    short, medium, detailed = get_summaries(text)
    
    # Select summary based on level
    if summary_level == "Short":
        summary_output = f"**Short Summary:**\n{short}"
    elif summary_level == "Medium":
        summary_output = f"**Medium Summary:**\n{medium}"
    else:
        summary_output = f"**Detailed Summary:**\n{detailed}"
    
    # Q&A
    qa_output = ""
    if user_question and user_question.strip():
        qa_prompt = f"""
        Based on this text:
        {text[:3000]}
        
        Answer: {user_question}
        """
        answer = ollama_generate(qa_prompt, max_tokens=500)
        qa_output = f"**Question:** {user_question}\n\n**Answer:** {answer}"
    
    # Key points
    key_points = extract_key_points(text)
    
    return summary_output, qa_output, key_points, text

# Export functions
def export_to_txt(content, filename="output.txt"):
    filepath = os.path.join(os.getcwd(), filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(content)
    return filepath

def export_to_docx(content, filename="output.docx"):
    filepath = os.path.join(os.getcwd(), filename)
    doc = Document()
    doc.add_heading('Document Analysis Report', 0)
    for line in content.split('\n'):
        p = doc.add_paragraph(line)
        p.style.font.size = Pt(11)
    doc.save(filepath)
    return filepath

def export_to_pdf(content, filename="output.pdf"):
    filepath = os.path.join(os.getcwd(), filename)
    c = canvas.Canvas(filepath, pagesize=letter)
    width, height = letter
    
    c.setFont("Helvetica-Bold", 16)
    c.drawString(50, height - 50, "Document Analysis Report")
    
    c.setFont("Helvetica", 10)
    y_position = height - 80
    
    for line in content.split('\n'):
        if y_position < 50:
            c.showPage()
            c.setFont("Helvetica", 10)
            y_position = height - 50
        
        c.drawString(50, y_position, line[:80])
        y_position -= 15
    
    c.save()
    return filepath

# Export handler
def handle_export(summary, qa, keywords, export_format):
    content = f"SUMMARY\n{'-'*50}\n{summary}\n\n"
    content += f"Q&A\n{'-'*50}\n{qa}\n\n"
    content += f"KEY POINTS\n{'-'*50}\n{keywords}\n"
    
    if export_format == "TXT":
        return export_to_txt(content)
    elif export_format == "DOCX":
        return export_to_docx(content)
    elif export_format == "PDF":
        return export_to_pdf(content)

# Gradio Interface with Tabs
with gr.Blocks(title="AI Document Analyzer") as demo:
    gr.Markdown("# 📄 Automated Document Analyzer")
    gr.Markdown("Upload documents and get AI-powered summaries, Q&A, and key insights")
    
    with gr.Row():
        file_input = gr.File(file_types=[".pdf", ".docx", ".txt"], label="Upload Document")
        summary_level = gr.Radio(["Short", "Medium", "Detailed"], value="Medium", label="Summary Level")
    
    question_input = gr.Textbox(lines=2, placeholder="Ask a question about the document...", label="Question (Optional)")
    analyze_btn = gr.Button("Analyze Document", variant="primary")
    
    with gr.Tabs():
        with gr.Tab("📝 Summary"):
            summary_output = gr.Textbox(lines=15, label="Summary", show_copy_button=True)
        
        with gr.Tab("💬 Q&A"):
            qa_output = gr.Textbox(lines=15, label="Question & Answer", show_copy_button=True)
        
        with gr.Tab("🔑 Key Points"):
            keywords_output = gr.Textbox(lines=15, label="Keywords/Themes", show_copy_button=True)
        
        with gr.Tab("📥 Export"):
            export_format = gr.Radio(["TXT", "DOCX", "PDF"], value="TXT", label="Export Format")
            export_btn = gr.Button("Export Report")
            export_file = gr.File(label="Download")
    
    # Hidden state to store full text
    full_text = gr.State()
    
    # Event handlers
    analyze_btn.click(
        fn=analyze_document,
        inputs=[file_input, question_input, summary_level],
        outputs=[summary_output, qa_output, keywords_output, full_text]
    )
    
    export_btn.click(
        fn=handle_export,
        inputs=[summary_output, qa_output, keywords_output, export_format],
        outputs=export_file
    )

demo.launch()