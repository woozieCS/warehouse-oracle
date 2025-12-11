# Warehouse Oracle: Supply Chain Intelligence System

**Overview**

Warehouse Oracle is an application providing complete supply chain visibility, is designed for visualizing warehouse inventory and controlling suppliers through the use of Natural Language Processing (NLP). It allows very complicated database schema and querying work to be done by a non-technical person via the substitution of a Text-to-SQL interface fist the manual SQL query.

**Main Characteristics**

* **Text-to-SQL Interface:** Includes a local Llama 3 model, providing the ability to translate plain SQL statements from natural language questions (e.g., "Identify suppliers with delay rates over 20%") into executable SQL. 
* **Executives Dashboard:** It uses Plotly to visualize real-time metrics like total inventory value, stockout alerts, and shipment status.
* **Supplier Performance Audit:** An embedded reliability analysis module that measures the contracted reliability scores against actual shipment delay data to arrive at the vendor performance gaps.
* **Schema Design & Data Simulation:** The PostgreSQL Star schema was filled with Python ETL scripts production configuration that simulates variable and realistic supply chain data for massive testing.

**Technical Stack**

* **Database:** PostgreSQL 15
* **Backend & ETL:** Python 3.10+, SQLAlchemy
* **AI & Inference:** LangChain, Ollama (Llama 3 Local Inference)
* **Visualization:** Streamlit, Pandas, Plotly

**System Architecture**

1.  **Data Generation:** Python scripts are the main instruments responsible for the creation and population of the PostgreSQL database with retail supply records.
2.  **Schema Inference:** LangChain is the application that is designated for the dynamic mapping of the database for the AI model.
3.  **Query Generation:** Local Large Language Model takes user interactions and issues SQL queries which are sanctioned by the system. 
4.  **Execution & Visualization:** Streamlit functions as the front-end for extracting data from the repository, and display the outcomes in tabular and graphical forms.
-----
*Developed by Raghavender G. as a portfolio project based in Data Analytics & Visualizations*
