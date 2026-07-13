"""The LangGraph agent — the brain that decides which tool to call."""
import os
from datetime import date
from dotenv import load_dotenv
from langchain_groq import ChatGroq
from langchain_core.messages import ToolMessage
from langgraph.prebuilt import create_react_agent

from .tools import TOOLS

load_dotenv()

llm = ChatGroq(
    model=os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile"),
    temperature=0,
)

# LangGraph wires LLM + tools into a ReAct graph: think -> act -> observe -> answer
agent = create_react_agent(llm, TOOLS)

# short-term memory so the chat understands follow-up messages
chat_history = []

# tools whose output must ALWAYS be shown to the user
DATA_TOOLS = {"list_interactions", "get_hcp_details"}


def _system_prompt() -> str:
    return f"""You are the AI Assistant of an AI-first pharma CRM, helping a field \
representative log interactions with doctors (HCPs).
Today's date is {date.today().isoformat()} — use it when the user says 'today', \
'yesterday' etc. All dates passed to tools must be YYYY-MM-DD.
Rules:
- When the user describes a meeting/call/visit, call log_interaction and extract \
every field you can from their words.
- When the user corrects or adds details, call edit_interaction with ONLY the \
fields that change.
- Use the other tools when asked about doctors, past interactions or follow-ups.
- Sentiment must be Positive, Neutral or Negative.
- When a tool returns data (lists, profiles, details), include that data FULLY \
and clearly in your reply — never just say you displayed or retrieved it.
- After acting, briefly confirm what you did. Be concise and professional."""


def run_agent(user_message: str) -> str:
    """Send one user message through the agent, keeping conversation memory."""
    chat_history.append(("user", user_message))
    messages = [("system", _system_prompt())] + chat_history[-6:]

    result = agent.invoke({"messages": messages})
    out_messages = result["messages"]
    reply = str(out_messages[-1].content)

    # Guard: if a data tool ran this turn, make sure its output reaches the user,
    # even when the LLM lazily replies "I have displayed it".
    for m in reversed(out_messages):
        if isinstance(m, ToolMessage) and getattr(m, "name", "") in DATA_TOOLS:
            data = str(m.content)
            if data and data[:40] not in reply:
                reply = f"{reply}\n\n{data}"
            break

    chat_history.append(("assistant", reply))
    return reply