
from agents.supervisor import run_supervisor

question = "Which product generated the highest total revenue?"

print("\nUSER QUESTION:")
print(question)

answer = run_supervisor(question)

print("\nFINAL AI ANSWER:")
print(answer)
