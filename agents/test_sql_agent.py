
from agents.sql_agent import run_sql_agent

question = "Which product generated the highest total revenue?"

sql_query, results = run_sql_agent(question)

print("\nSQL AGENT RESULTS:")
print(results.to_string(index=False))
