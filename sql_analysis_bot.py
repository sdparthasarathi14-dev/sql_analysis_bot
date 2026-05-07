import streamlit as st
import pandas as pd
import sqlite3
import os
import re
from dotenv import load_dotenv
from langchain_groq import ChatGroq

# ---------------- PAGE CONFIG ---------------- #
st.set_page_config(page_title="SQL Data Analysis Bot")
st.title("🗄️ SQL Data Analysis Bot")

# ---------------- LOAD API KEY ---------------- #
load_dotenv()

llm = ChatGroq(
    groq_api_key=os.getenv("GROQ_API_KEY"),
    model="llama-3.3-70b-versatile"
)

# ---------------- CLEAN SQL ---------------- #
def clean_sql(sql):
    sql = re.sub(r"```sql", "", sql)
    sql = sql.replace("```", "")
    return sql.strip()

# ---------------- FILE UPLOAD ---------------- #
file = st.file_uploader("Upload CSV File", type=["csv"])

if file:

    # Read CSV
    df = pd.read_csv(file)

    # Preview
    st.subheader("📄 Data Preview")
    st.dataframe(df.head())

    # Create SQLite Database
    conn = sqlite3.connect(":memory:")
    df.to_sql("data_table", conn, index=False, if_exists="replace")

    # User Question
    question = st.text_input("Ask a question about your data")

    if question:

        # ---------------- PROMPT ---------------- #
        prompt = f"""
You are an expert SQL data analyst.

Table name: data_table

Columns:
{list(df.columns)}

Write ONLY SQLite SQL query.

Rules:
- No explanation
- No markdown
- Only SQL query

Question:
{question}
"""

        # Generate SQL
        response = llm.invoke(prompt)

        sql_query = clean_sql(response.content)

        # Show SQL
        st.subheader("🧠 Generated SQL Query")
        st.code(sql_query, language="sql")

        # Execute SQL
        try:
            result = pd.read_sql_query(sql_query, conn)

            st.subheader("📊 Query Result")
            st.dataframe(result)

        except Exception as e:
            st.error(f"SQL Execution Error: {e}")