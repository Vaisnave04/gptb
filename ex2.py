import pandas as pd
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import ollama
print("Vaisnave I M - URK22CS3008")
# Load embedding model
embedding_model = SentenceTransformer('all-MiniLM-L6-v2')  # Lightweight and effective

# Load CSV and create embeddings
faq_df = pd.read_csv("ecommerce_faq.csv")
faq_df['embedding'] = faq_df['question'].apply(lambda q: embedding_model.encode(q))

# Define Ollama model and system role
ollama_model = "qwen2.5:0.5b"
system_prompt = {
    "role": "system",
    "content": "You are a helpful assistant that answers frequently asked questions for an e-commerce store. Be concise, friendly, and professional."
}

# Function: Find most similar FAQ question
def find_best_match(user_question):
    user_embedding = embedding_model.encode(user_question)
    similarities = [cosine_similarity([user_embedding], [emb])[0][0] for emb in faq_df['embedding']]
    best_index = similarities.index(max(similarities))
    return faq_df.iloc[best_index]['question'], faq_df.iloc[best_index]['answer']

# Chat loop
print("Welcome to E-Commerce FAQ Bot \nType 'exit' to quit.\n")

while True:
    user_input = input("You: ")
    if user_input.lower() in ['exit', 'quit']:
        break

    matched_question, matched_answer = find_best_match(user_input)
    prompt = [
        system_prompt,
        {"role": "user", "content": f"User asked: '{user_input}'\nClosest FAQ: '{matched_question}'\nAnswer accordingly."}
    ]

    response = ollama.chat(model=ollama_model, messages=prompt)
    print("Bot:", response['message']['content'], "\n")