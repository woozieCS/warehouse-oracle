from langchain_ollama import OllamaLLM
from langchain_community.utilities import SQLDatabase

# ==========================================
# CONFIGURATION
# ==========================================
db_uri = "postgresql://postgres:admin@localhost:5432/warehouse_inventory"
db = SQLDatabase.from_uri(db_uri)

llm = OllamaLLM(model="llama3")

def get_sql_from_ai(question):
    # 1. Get the Schema (The Map)
    schema = db.get_table_info()
    
    # 2. Construct the Prompt (The Instructions)
    # We explicitly tell Llama 3 what to do, bypassing the complex Chain logic.
    prompt = f"""
    You are an expert SQL Data Analyst. 
    Here is the database schema:
    {schema}
    
    Write a valid PostgreSQL query to answer this question: "{question}"
    
    IMPORTANT RULES:
    1. Return ONLY the SQL query. 
    2. Do not include markdown formatting (like ```sql).
    3. Do not include explanations.
    """
    
    # 3. Get the SQL (The Brain)
    response = llm.invoke(prompt)
    
    # Clean up the response (remove backticks or extra words)
    cleaned_sql = response.replace("```sql", "").replace("```", "").strip()
    return cleaned_sql

def ask_the_oracle(question):
    print(f"\nUser Question: {question}")
    print("Thinking...")
    
    try:
        # Step A: Generate SQL
        sql_query = get_sql_from_ai(question)
        print(f"Generated SQL: {sql_query}")
        
        # Step B: Run SQL
        # This is the moment of truth where Python hits the Database
        result = db.run(sql_query)
        print(f"Database Answer: {result}")
        
    except Exception as e:
        print(f"Error: {e}")

# ==========================================
# TEST LOOP
# ==========================================
if __name__ == "__main__":
    ask_the_oracle("How many shipments are currently 'Delayed'?")
    ask_the_oracle("Show me the top 3 most expensive products")