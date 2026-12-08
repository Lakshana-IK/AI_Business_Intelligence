
from agents.prediction_agent import run_prediction_agent

question = "Explain the sales forecast for the next 30 days."

answer = run_prediction_agent(question)

print("\nAI PREDICTION AGENT ANSWER:")
print(answer)
