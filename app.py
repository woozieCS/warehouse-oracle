import streamlit as st
import pandas as pd
import plotly.express as px
from langchain_ollama import OllamaLLM
from langchain_community.utilities import SQLDatabase
from sqlalchemy import create_engine

# ==========================================
# CONFIGURATION
# ==========================================
st.set_page_config(page_title="The Warehouse Oracle", page_icon="📦", layout="wide")

DB_URI = "postgresql://postgres:admin@localhost:5432/warehouse_inventory"
db = SQLDatabase.from_uri(DB_URI)
engine = create_engine(DB_URI)
llm = OllamaLLM(model="llama3")

# ==========================================
# FUNCTIONS
# ==========================================
def get_sql_from_ai(question):
    schema = db.get_table_info()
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
    response = llm.invoke(prompt)
    return response.replace("```sql", "").replace("```", "").strip()

def run_query(query):
    return pd.read_sql(query, engine)

# ==========================================
# UI LAYOUT
# ==========================================
st.title("📦 The Warehouse Oracle")
st.markdown("### AI-Powered Supply Chain Intelligence")

tab1, tab2 = st.tabs(["📊 Executive Dashboard", "💬 Ask the Oracle"])

# --- TAB 1: EXECUTIVE DASHBOARD ---
with tab1:
    st.header("Real-Time Overview")
    
    # --- ROW 1: KPIs ---
    try:
        col1, col2, col3 = st.columns(3)
        
        val_df = run_query("SELECT SUM(unit_price * quantity_on_hand) as total_val FROM products p JOIN inventory_snapshot i ON p.product_id = i.product_id")
        total_val = val_df.iloc[0]['total_val']
        col1.metric("Total Inventory Value", f"${total_val:,.2f}")
        
        delay_df = run_query("SELECT COUNT(*) as delays FROM shipments WHERE status = 'Delayed'")
        delays = delay_df.iloc[0]['delays']
        col2.metric("Active Delays", delays, delta="-High" if delays > 10 else "Normal", delta_color="inverse")
        
        stock_df = run_query("SELECT COUNT(*) as low_stock FROM inventory_snapshot WHERE quantity_on_hand < minimum_stock_level")
        low_stock = stock_df.iloc[0]['low_stock']
        col3.metric("Low Stock Alerts", low_stock, delta="Needs Action" if low_stock > 0 else "Good")
        
    except Exception as e:
        st.error(f"KPI Error: {e}")

    st.divider()

    # --- ROW 2: SUPPLIER SCORECARD (The New Feature) ---
    st.subheader("🕵️ Supplier Performance Audit")
    
    try:
        # Complex Query: Joins Suppliers -> Products -> Shipments
        audit_sql = """
            SELECT 
                s.name as "Supplier",
                s.country as "Country",
                s.reliability_score as "Reliability Score (0-5)",
                COUNT(sh.shipment_id) as "Total Shipments",
                SUM(CASE WHEN sh.status = 'Delayed' THEN 1 ELSE 0 END) as "Delayed Count"
            FROM suppliers s
            JOIN products p ON s.supplier_id = p.supplier_id
            JOIN shipments sh ON p.product_id = sh.product_id
            GROUP BY s.name, s.country, s.reliability_score
        """
        audit_df = run_query(audit_sql)
        
        # Calculate actual "Defect Rate" using Pandas
        audit_df["Actual Delay Rate %"] = round((audit_df["Delayed Count"] / audit_df["Total Shipments"]) * 100, 1)
        
        col_chart, col_data = st.columns([2, 1])
        
        with col_chart:
            # Scatter Plot: Stated Reliability vs Actual Performance
            fig_perf = px.scatter(
                audit_df, 
                x="Reliability Score (0-5)", 
                y="Actual Delay Rate %",
                size="Total Shipments",
                color="Country",
                hover_name="Supplier",
                title="The Lie Detector: Contract Score vs. Actual Delays",
                color_continuous_scale="RdYlGn"
            )
            # Add a reference line (Ideal world)
            fig_perf.add_hline(y=15, line_dash="dot", annotation_text="Target Max Delay (15%)")
            st.plotly_chart(fig_perf, use_container_width=True)
            
        with col_data:
            st.write("**Top Offenders (High Delays)**")
            # Show a simple heatmap-style table
            st.dataframe(
                audit_df.sort_values("Actual Delay Rate %", ascending=False)[["Supplier", "Actual Delay Rate %"]].head(10).style.background_gradient(cmap="Reds"),
                use_container_width=True
            )

    except Exception as e:
        st.error(f"Audit Error: {e}")

# --- TAB 2: ASK THE ORACLE ---
with tab2:
    st.header("Ad-Hoc Analysis")
    question = st.text_input("Your Question:", key="query_input")
    
    if st.button("Generate Insight"):
        if question:
            with st.spinner("Analyzing Supply Chain Data..."):
                try:
                    sql_query = get_sql_from_ai(question)
                    st.code(sql_query, language="sql")
                    df_result = run_query(sql_query)
                    if not df_result.empty:
                        st.dataframe(df_result, use_container_width=True)
                        st.success(f"Query returned {len(df_result)} rows.")
                    else:
                        st.warning("No data found.")
                except Exception as e:
                    st.error(f"AI Error: {e}")