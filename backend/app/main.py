from fastapi import FastAPI, Depends
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from sqlalchemy.orm import Session

from .database import get_db
from . import models
from .utils import hcp_to_dict, interaction_to_dict
from .agent.graph import run_agent
from .agent import tools as agent_tools

app = FastAPI(title="AI-First CRM — HCP Module")

# lets the React app (different port) talk to this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    message: str


@app.get("/")
def health():
    return {"status": "ok", "message": "CRM backend is running"}


@app.get("/hcps")
def list_hcps(db: Session = Depends(get_db)):
    return [hcp_to_dict(h) for h in db.query(models.HCP).all()]


@app.get("/interactions")
def list_interactions(db: Session = Depends(get_db)):
    rows = db.query(models.Interaction).order_by(models.Interaction.id.desc()).all()
    return [interaction_to_dict(i) for i in rows]


@app.post("/chat")
def chat(req: ChatRequest, db: Session = Depends(get_db)):
    """AI Assistant endpoint: message in -> agent picks tools -> reply + form data out."""
    try:
        reply = run_agent(req.message)
    except Exception as e:
        err = str(e)
        if "rate_limit" in err or "429" in err:
            reply = "⏳ Free AI quota for this minute is used up — please wait ~30 seconds and send again."
        else:
            reply = f"Sorry, something went wrong: {err[:200]}"

    form_data = None
    if agent_tools.current_interaction_id:
        row = db.get(models.Interaction, agent_tools.current_interaction_id)
        if row:
            form_data = interaction_to_dict(row)

    return {"reply": reply, "form_data": form_data}