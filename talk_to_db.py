from langchain_ollama import OllamaLLM
from langchain_community.utilities import SQLDatabase
from langchain.chains import create_sql_query_chain

db_uri = "postgresql://postgres:admin@localhost:5432/warehouse_inventory"
db = SQLDatabase.from_uri(db_uri)

llm = OllamaLLM(model="llama3")

chain = create_sql_query_chain(llm, db)

def ask_the_oracle(question):
    print(f"\nUser Query: {question}")
    print("Thinking...")

    try:
        response = chain.invoke({"question":question})

        cleaned_sql = response.strip()
        if "SQLQuery:" in cleaned_sql:
            cleaned_sql = cleaned_sql.split("SQLQuery:")[1]
        
        print(f"Generated SQL:{cleaned_sql}")

        result = db.run(cleaned_sql)
        print(f"Database Answer: {result}")
    
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    ask_the_oracle("How many shipments are currently 'Delayed'?")
    ask_the_oracle("List the names of all products provided by the supplier 'Johnson-Pope'")

