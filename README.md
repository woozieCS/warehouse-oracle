# Warehouse Oracle: Supply Chain Intelligence System

**Overview**
The Warehouse Oracle is an end-to-end data engineering solution designed to streamline inventory management through natural language processing. It bridges the gap between complex database schemas and non-technical stakeholders by replacing manual SQL reporting with a Text-to-SQL interface.

**Key Features**

* **Text-to-SQL Interface:** Integrates a local Llama 3 model to translate natural language queries (e.g., "Identify suppliers with delay rates over 20%") into executable SQL.
* **Executive Dashboard:** Visualizes real-time metrics including total inventory value, stockout alerts, and shipment status using Plotly.
* **Supplier Performance Audit:** Implements a reliability analysis module that contrasts contracted reliability scores against actual shipment delay data to identify vendor performance gaps.
* **Schema Design & Data Simulation:** Utilizes a normalized PostgreSQL Star Schema populated with custom Python ETL scripts that generate realistic, variable supply chain data for robust testing.

**Technical Stack**

* **Database:** PostgreSQL 15
* **Backend & ETL:** Python 3.10+, SQLAlchemy
* **AI & Inference:** LangChain, Ollama (Llama 3 Local Inference)
* **Visualization:** Streamlit, Pandas, Plotly

**System Architecture**

1.  **Data Ingestion:** Python scripts generate and seed the PostgreSQL database with transactional supply chain records.
2.  **Schema Inference:** LangChain dynamically maps the database structure for the AI model.
3.  **Query Generation:** The local Large Language Model converts user input into syntactically accurate SQL queries.
4.  **Execution & Visualization:** Streamlit executes the query against the database and renders the results into data tables and charts.

---
*Developed by [Your Name] as a Data Engineering Portfolio Project.*