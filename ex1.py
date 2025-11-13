import ollama
client=ollama.Client()
model="llama2"
print("Vaisnave I M - URK22CS3008")
while True:
    prompt=input("Enter a prompt : ")
    if (prompt=="exit"):
        print("bye")
        break
    response=client.generate(model=model,prompt=prompt)
    print("Response from llm : ")
    print(response.response)