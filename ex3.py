# Step 1: Import Required Libraries
import ollama
import gradio as gr
import re

# Step 2: Define Blog Generation Function
def generate_blog(topic, tone, length, outline):
    if not topic or not outline:
        return "Please provide both a topic and an outline."

    # Clean inputs (optional sanitization)
    topic = re.sub(r'\s+', ' ', topic).strip()
    outline = re.sub(r'\s+', ' ', outline).strip()

    # Step 3: Construct Prompt
    prompt = f"""
    Write a blog post about "{topic}" in a {tone} tone,
    approximately {length} words.
    Use the following outline:
    {outline}
    Make it well-structured, engaging, and plagiarism-free.
    """

    # Step 4: Call Local LLM via Ollama
    try:
        response = ollama.chat(
            model="mistral",  # Change to "gemma", "qwen", etc.
            messages=[{"role": "user", "content": prompt}]
        )
        blog_content = response['message']['content']
        return blog_content
    except Exception as e:
        return f"Error connecting to Ollama: {str(e)}"

# Step 5: Create Gradio Interface
iface = gr.Interface(
    fn=generate_blog,
    inputs=[
        gr.Textbox(label="Blog Topic", placeholder="e.g., Role of AI in Education"),
        gr.Dropdown(["Informative", "Conversational", "Formal", "Casual"], label="Writing Tone"),
        gr.Dropdown(["300", "500", "800", "1000"], label="Word Length"),
        gr.Textbox(label="Blog Outline", placeholder="Introduction\nKey Applications\nFuture Trends\nConclusion", lines=5),
    ],
    outputs=gr.Textbox(label="Generated Blog Content", lines=20),
    title="Local AI Blog Generator (Ollama + Mistral)",
    description="Generate structured blog posts using local LLMs like Mistral or Gemma via Ollama."
)

# Launch App
iface.launch()
