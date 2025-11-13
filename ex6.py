import requests

# Ollama API settings
OLLAMA_URL = "http://localhost:11434/api/generate"
MODEL_NAME = "qwen2.5:0.5b"  # or "qwen:0.5b" depending on your model

# Step 1: Knowledge Base
knowledge_base = {
    "cold": {
        "keywords": ["sneeze", "runny nose", "congestion", "cough"],
        "advice": "It may be a common cold. Rest, drink warm fluids, and consider over-the-counter cold remedies."
    },
    "flu": {
        "keywords": ["fever", "body ache", "chills", "fatigue"],
        "advice": "It may be the flu. Stay hydrated, rest, and monitor your temperature."
    },
    "migraine": {
        "keywords": ["headache", "nausea", "sensitivity to light", "sensitivity to sound"],
        "advice": "It may be a migraine. Rest in a quiet, dark room and consider over-the-counter pain relief."
    },
    "indigestion": {
        "keywords": ["stomach pain", "nausea", "bloating", "heartburn"],
        "advice": "It may be indigestion. Avoid spicy food, drink water, and try small light meals."
    }
}

# Step 2: Knowledge Base Check
def check_knowledge_base(symptoms):
    for condition, data in knowledge_base.items():
        if any(word in symptoms.lower() for word in data["keywords"]):
            return f"Knowledge Base Suggestion: {data['advice']}"
    return None

# Step 3: Ask Ollama Qwen
def ollama_response(symptoms):
    prompt = f"""
You are a medical assistant AI.
Analyze the following symptoms and provide:
1. Possible common causes.
2. Basic home care advice.
3. When to seek professional medical help.
4. Always include a disclaimer that you are not a doctor.

Symptoms: {symptoms}
"""
    payload = {"model": MODEL_NAME, "prompt": prompt, "stream": False}
    response = requests.post(OLLAMA_URL, json=payload)
    if response.status_code == 200:
        return response.json().get("response", "").strip()
    else:
        return f"Error: {response.text}"

# Step 4: Combine KB + Ollama
def medical_assistant(symptoms):
    kb_answer = check_knowledge_base(symptoms)
    if kb_answer:
        return kb_answer
    else:
        return ollama_response(symptoms)

# ---- Interactive User Input ----
if __name__ == "__main__":
    print("🩺 Medical Assistant (Demo) 🩺")
    print("Type 'exit' to quit.\n")

    while True:
        user_input = input("Enter your symptoms: ")
        if user_input.lower() == "exit":
            print("Goodbye! Stay healthy.")
            break
        print("\nAssistant Response:\n", medical_assistant(user_input), "\n")
