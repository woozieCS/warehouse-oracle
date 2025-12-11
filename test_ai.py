from langchain_community.llms import Ollama

print("Connecting to Llama 3...")
llm = Ollama(model = "llama3")

response = llm.invoke("What is the difference between inner join and left join? Keep it short.")

print("--")
print(response)
print("--")