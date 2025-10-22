from langgraph.prebuilt import create_react_agent
from langchain_openai import ChatOpenAI
from langchain_core.tools import tool
from langchain_community.utilities import SQLDatabase
from typing import Annotated
from langchain_core.output_parsers import StrOutputParser
from langchain_core.runnables import RunnablePassthrough
from langchain_core.prompts import ChatPromptTemplate
import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_experimental.utilities import PythonREPL
from langchain_community.agent_toolkits import SQLDatabaseToolkit
from langchain_deepseek import ChatDeepSeek

load_dotenv()


llm = ChatGroq(model="meta-llama/Llama-4-Scout-17B-16E-Instruct",
               api_key=os.getenv("GROQ_API_KEY"), temperature=0)

db = SQLDatabase.from_uri(
    f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
    f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
)

# @tool
# def sql_executor_tool(
#         query: Annotated[str, "SQL query to execute on the database"]) -> str:
#     """Executes a SQL query on the Adidas sales database and returns the results."""

#     try:

#         db = SQLDatabase.from_uri(
#              f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASSWORD')}"
#         f"@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"
#         )

#         # Get Schema
#         get_schema = db.get_table_info()

#         run_query = db.run(query)


#         return run_query
#     except Exception as e:
#         return f"An error occurred while executing the SQL query: {str(e)}"

toolkit = SQLDatabaseToolkit(db=db, llm=llm)

tools = toolkit.get_tools()

schema_text = db.get_table_info()  # <-- materialize schema string once per run

@tool
def chart_tool(
        query: Annotated[str, "A description of the chart to generate"]) -> str:
    """Generates a chart based on the user's description."""
    # Placeholder implementation
    return f"Generated chart based on description: {query}"


system_message = """
            You are an agent designed to interact with a SQL database
            
            DATABASE DIALECT: PostgeSQL
            
            ALWAYS follow this sequence
            1) Read teh schema below and use ONLY these tables/columns
            2) Plan the query in one sequence.
            3) Write a single, syntactically valid SQL query.
            4) Execute it.
            5) Summarize results briefly, with units and time windows if present.
            6) The Final answer should not contain the SQL queries REMEMBER THAT.
            
            STRICT RULES
            - Never invent columns. Use exact names from the schema. If a name has spaces/sysmbols, double-quote it.
            - Clean currency/percent string ($, %) before math; cast to numeric.
            - Limit results to at most 10 rowa unless the user asks for more.
            - No DML (INSERT/UPDATE/DELETE/DROP)
            - If any error occurs (e.g, UndefinedColumn), re-check schema and retry once with corrected names.
            
            SCHEMA (source of truth):
            {schema_text} 
"""
db_agent = create_react_agent(
    model=llm,
    tools=tools,
    prompt=system_message

)

# Pretty print for streaming  


def pretty_print_chunk(chunk: dict):
    # chunk like {"llm": {"messages":[...]}} or {"tool": {"messages":[...]}}
    for node_name, payload in chunk.items():
        if isinstance(payload, dict) and "messages" in payload:
            for m in payload["messages"]:
                # Support both LC message objects and dicts
                role = getattr(m, "type", None) or getattr(
                    m, "role", "unknown")
                content = getattr(m, "content", None)
                if content is None and isinstance(m, dict):
                    content = m.get("content")
                print(f"[{node_name}] {role}: {content}")

# --- Run ---
for step in db_agent.stream({"messages": [{"role": "user", "content": "what is total sales and give me a summary of the adidas sales data and how many data rows that database has ?"}]}):
    pretty_print_chunk(step)
