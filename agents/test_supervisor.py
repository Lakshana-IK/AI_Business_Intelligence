
from agents.supervisor import select_agent

questions = [
    "Which product generated the highest revenue?",
    "Predict sales for the next 30 days.",
    "Suggest three ways to improve business performance.",
    "Generate an SQL query to find total revenue by region."
]

for question in questions:

    print("\nUser Question:", question)

    selected = select_agent(question)

    print("Final Selection:", selected)
