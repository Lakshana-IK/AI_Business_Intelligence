
from agents.data_analyst import run_data_analyst
from agents.prediction_agent import run_prediction_agent
from agents.recommendation_agent import run_recommendation_agent
from agents.sql_agent import run_sql_agent


def select_agent(question):

    print("\nSupervisor Agent started!")

    q = question.lower()

    # Priority 1: Explicit SQL/database requests
    sql_keywords = [
        "sql",
        "sql query",
        "database query",
        "show the query",
        "generate query",
        "execute query"
    ]

    if any(keyword in q for keyword in sql_keywords):
        selected_agent = "sql"

    # Priority 2: Forecasting requests
    elif any(keyword in q for keyword in [
        "predict",
        "forecast",
        "future sales",
        "next 30 days",
        "future revenue"
    ]):
        selected_agent = "prediction"

    # Priority 3: Business recommendation requests
    elif any(keyword in q for keyword in [
        "recommend",
        "recommendation",
        "suggest",
        "improve",
        "improvement",
        "business strategy"
    ]):
        selected_agent = "recommendation"

    # Default: Historical sales analysis
    else:
        selected_agent = "data_analyst"

    print(f"Selected Agent: {selected_agent}")

    return selected_agent


def run_supervisor(question):

    if not question or not question.strip():
        return "Please enter a business question."

    selected_agent = select_agent(question)

    print("\nRouting question to the selected agent...")

    if selected_agent == "data_analyst":

        answer = run_data_analyst(question)

    elif selected_agent == "prediction":

        answer = run_prediction_agent(question)

    elif selected_agent == "recommendation":

        answer = run_recommendation_agent()

    elif selected_agent == "sql":

        sql_query, results = run_sql_agent(question)

        answer = (
            f"Generated SQL Query:\n{sql_query}\n\n"
            f"Query Results:\n{results.to_string(index=False)}"
        )

    else:
        answer = "Unable to identify the appropriate agent."

    print("\nSupervisor completed!")

    return answer
