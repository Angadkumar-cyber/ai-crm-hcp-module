"""Terminal chat to test the agent before building the UI."""
from app.agent.graph import run_agent

print("Chat with your CRM agent! Type 'exit' to quit.\n")
while True:
    msg = input("You: ")
    if msg.strip().lower() in ("exit", "quit"):
        break
    print("AI :", run_agent(msg), "\n")