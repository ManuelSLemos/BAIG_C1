from langchain_community.utilities import SQLDatabase

db = SQLDatabase.from_uri("sqlite:///Chinook.db")
print(db.dialect)
print(db.get_usable_table_names())

db.run("SELECT * FROM Artist LIMIT 5")

from typing import TypedDict

class State(TypedDict):
    question: str
    query: str
    result: str
    answer: str

import getpass
import os

if not os.environ.get("OPENAI_API_KEY"):
    os.environ["OPENAI_API_KEY"] = getpass.getpass("Enter your OpenAI API key: ")

from langchain.chat_models import init_chat_model

llm = init_chat_model(model="gpt-5", model_provider="openai")

from langchain_core.prompts import ChatPromptTemplate

system_message = """
Given an input question, create a syntactically correct {dialect} query to
run to help find the answer. Unless the user specifies in his question a
specific number of examples they wish to obtain, always limit your query to
at most {top_k} results. You can order the results by a relevant column to
return the most interesting examples in the database.

Never query for all the columns from a specific table, only ask for a the
few relevant columns given the question.

Pay attention to use only the column names that you can see in the schema
description. Be careful to not query for columns that do not exist. Also,
pay attention to which column is in which table.

Only use the following tables:
{table_info}

Examples:
Question: How many employees are there?
SQL Query: SELECT COUNT(EmployeeId) AS EmployeeCount FROM Employee;

"""

user_prompt = "Question: {input}"

query_prompt_template = ChatPromptTemplate.from_messages([
    ("system", system_message),
    ("user", user_prompt)
])

from typing import Annotated

class QueryOutput(TypedDict):
    query: Annotated[str, "The SQL query to run"]

def write_query(state: State) -> QueryOutput:
    prompt = query_prompt_template.format_prompt(
        dialect=db.dialect,
        top_k=5,
        table_info=db.get_table_info(),
        input=state["question"]
    )

    structure_llm = llm.with_structured_output(QueryOutput)
    result = structure_llm.invoke(prompt)

    return { "query": result["query"] }

write_result = write_query({ "question": "How many artists are there?" })
print(write_result)

from langchain_community.tools import QuerySQLDatabaseTool

class ExecuteOutput(TypedDict):
    result: Annotated[str, "The result of the SQL query"]

def execute_query(state: State) -> ExecuteOutput:
    execute_query_tool = QuerySQLDatabaseTool(db=db)
    result = execute_query_tool.invoke(state["query"])

    return { "result": result }

execute_result = execute_query({ "query": write_result["query"] })
print(execute_result)

def answer_question(state: State) -> State:
    prompt = (
        "Given the following user question, corresponding SQL query, "
        "and SQL result, answer the user question.\n\n"
        f"Question: {state['question']}\n"
        f"SQL Query: {state['query']}\n"
        f"SQL Result: {state['result']}"
    )

    response = llm.invoke(prompt)

    return { "answer": response.content }

answer_result = answer_question({ "question": "How many artists are there?", "query": write_result["query"], "result": execute_result["result"] })
print(answer_result)

from langgraph.graph import StateGraph, START

graph_builder = StateGraph(State).add_sequence([
    write_query,
    execute_query,
    answer_question,
])

graph_builder.add_edge(START, "write_query")

from langgraph.checkpoint.memory import MemorySaver

memory = MemorySaver()

graph = graph_builder.compile(
    checkpointer=memory,
    interrupt_before=["execute_query"]
)

config = {"configurable": {"thread_id": "1"}}

for step in graph.stream(
    {"question": "Cuales son los 10 albumes mas vendidos?"},
    config=config,
    stream_mode="updates"
):
    print(step)

try:
    user_approval = input("Do you approve of the query? (y/n): ")
except Exception as e:
    user_approval = "n"

if user_approval == "y":
    for step in graph.stream(
        None, 
        config, 
        stream_mode="updates"
    ):
        print(step)
else:
    print("Query not approved. Exiting...")	