"""The 5 LangGraph tools — the actions the AI agent can perform on the CRM."""
from typing import Optional
from datetime import datetime
from langchain_core.tools import tool

from ..database import SessionLocal
from ..models import HCP, Interaction, FollowUp

# remembers which interaction the chat is currently working on (shown in the form)
current_interaction_id = None


def _parse_date(text):
    """'2026-07-13' -> date object (None if missing/invalid)."""
    try:
        return datetime.strptime(text, "%Y-%m-%d").date()
    except (ValueError, TypeError):
        return None


@tool
def log_interaction(hcp_name: str,
                    interaction_date: Optional[str] = None,
                    interaction_type: Optional[str] = None,
                    topics_discussed: Optional[str] = None,
                    materials_shared: Optional[str] = None,
                    samples_distributed: Optional[str] = None,
                    sentiment: Optional[str] = None,
                    outcomes: Optional[str] = None,
                    follow_up_actions: Optional[str] = None) -> str:
    """Log a NEW interaction with a doctor (HCP). Use this when the user describes
    a meeting, call or visit they had. Extract as many fields as possible from the
    user's message. interaction_date must be YYYY-MM-DD format.
    sentiment must be exactly one of: Positive, Neutral, Negative.
    interaction_type is one of: Meeting, Call, Visit."""
    global current_interaction_id
    db = SessionLocal()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
        row = Interaction(
            hcp_id=hcp.id if hcp else None,
            hcp_name=hcp.name if hcp else hcp_name,
            interaction_type=interaction_type or "Meeting",
            interaction_date=_parse_date(interaction_date),
            topics_discussed=topics_discussed,
            materials_shared=materials_shared,
            samples_distributed=samples_distributed,
            sentiment=(sentiment or "").capitalize() or None,
            outcomes=outcomes,
            follow_up_actions=follow_up_actions,
        )
        db.add(row)
        db.commit()
        db.refresh(row)
        current_interaction_id = row.id
        known = "a known HCP" if hcp else "NOT in the HCP database (logged anyway)"
        return (f"Interaction #{row.id} logged for {row.hcp_name} ({known}). "
                f"Captured -> date: {row.interaction_date}, sentiment: {row.sentiment}, "
                f"materials: {row.materials_shared}, samples: {row.samples_distributed}.")
    finally:
        db.close()


@tool
def edit_interaction(interaction_id: Optional[int] = None,
                     hcp_name: Optional[str] = None,
                     interaction_date: Optional[str] = None,
                     interaction_type: Optional[str] = None,
                     topics_discussed: Optional[str] = None,
                     materials_shared: Optional[str] = None,
                     samples_distributed: Optional[str] = None,
                     sentiment: Optional[str] = None,
                     outcomes: Optional[str] = None,
                     follow_up_actions: Optional[str] = None) -> str:
    """Edit/correct an ALREADY logged interaction. Use when the user corrects a
    mistake or adds info (e.g. 'sorry, it was Dr. John, sentiment was negative').
    Pass ONLY the fields that must change. If interaction_id is not given,
    the current interaction is edited."""
    global current_interaction_id
    db = SessionLocal()
    try:
        target_id = interaction_id or current_interaction_id
        if not target_id:
            return "No interaction to edit yet. The user must log one first."
        row = db.get(Interaction, target_id)
        if not row:
            return f"Interaction #{target_id} does not exist."
        changed = []
        if hcp_name:
            hcp = db.query(HCP).filter(HCP.name.ilike(f"%{hcp_name}%")).first()
            row.hcp_name = hcp.name if hcp else hcp_name
            row.hcp_id = hcp.id if hcp else None
            changed.append("hcp_name")
        if interaction_date:
            row.interaction_date = _parse_date(interaction_date)
            changed.append("interaction_date")
        if sentiment:
            row.sentiment = sentiment.capitalize()
            changed.append("sentiment")
        simple_fields = {"interaction_type": interaction_type,
                         "topics_discussed": topics_discussed,
                         "materials_shared": materials_shared,
                         "samples_distributed": samples_distributed,
                         "outcomes": outcomes,
                         "follow_up_actions": follow_up_actions}
        for field, value in simple_fields.items():
            if value is not None:
                setattr(row, field, value)
                changed.append(field)
        db.commit()
        current_interaction_id = row.id
        return f"Interaction #{row.id} updated. Changed only: {', '.join(changed) or 'nothing'}."
    finally:
        db.close()


@tool
def get_hcp_details(name: str) -> str:
    """Look up a doctor's (HCP) profile from the database by name:
    specialty, hospital, city, contact info and interaction count."""
    db = SessionLocal()
    try:
        hcp = db.query(HCP).filter(HCP.name.ilike(f"%{name}%")).first()
        if not hcp:
            return f"No HCP matching '{name}' in the database."
        count = db.query(Interaction).filter(Interaction.hcp_id == hcp.id).count()
        return (f"{hcp.name} — {hcp.specialty} at {hcp.hospital}, {hcp.city}. "
                f"Email: {hcp.email} | Phone: {hcp.phone} | Logged interactions: {count}.")
    finally:
        db.close()


@tool
def list_interactions(hcp_name: Optional[str] = None, limit: int = 5) -> str:
    """List the most recent logged interactions, optionally filtered by doctor name.
    Use when the user asks to see/show previous or recent interactions."""
    db = SessionLocal()
    try:
        q = db.query(Interaction).order_by(Interaction.id.desc())
        if hcp_name:
            q = q.filter(Interaction.hcp_name.ilike(f"%{hcp_name}%"))
        rows = q.limit(limit).all()
        if not rows:
            return "No interactions logged yet."
        lines = [f"#{r.id} | {r.hcp_name} | {r.interaction_date} | "
                 f"{r.sentiment} | {r.topics_discussed or 'no topics'}" for r in rows]
        return "Recent interactions:\n" + "\n".join(lines)
    finally:
        db.close()


@tool
def schedule_followup(action: str,
                      due_date: Optional[str] = None,
                      hcp_name: Optional[str] = None) -> str:
    """Schedule a follow-up action/reminder (e.g. 'send samples', 'book meeting').
    due_date must be YYYY-MM-DD. Also updates the Follow-up Actions field of the
    current interaction form."""
    db = SessionLocal()
    try:
        row = db.get(Interaction, current_interaction_id) if current_interaction_id else None
        fu = FollowUp(
            interaction_id=row.id if row else None,
            hcp_name=hcp_name or (row.hcp_name if row else None),
            action=action,
            due_date=_parse_date(due_date),
        )
        db.add(fu)
        if row:  # make it visible on the form too
            existing = (row.follow_up_actions + "; ") if row.follow_up_actions else ""
            row.follow_up_actions = existing + action + (f" (due {due_date})" if due_date else "")
        db.commit()
        return (f"Follow-up scheduled: '{action}'"
                + (f" due {due_date}" if due_date else "")
                + (f" for {fu.hcp_name}." if fu.hcp_name else "."))
    finally:
        db.close()


TOOLS = [log_interaction, edit_interaction, get_hcp_details,
         list_interactions, schedule_followup]