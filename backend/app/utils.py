"""Converts database rows into clean dictionaries (JSON) for the frontend."""
from . import models


def hcp_to_dict(h: models.HCP):
    return {"id": h.id, "name": h.name, "specialty": h.specialty,
            "hospital": h.hospital, "city": h.city,
            "email": h.email, "phone": h.phone}


def interaction_to_dict(i: models.Interaction):
    return {
        "id": i.id,
        "hcp_name": i.hcp_name or "",
        "interaction_type": i.interaction_type or "Meeting",
        "interaction_date": i.interaction_date.isoformat() if i.interaction_date else "",
        "topics_discussed": i.topics_discussed or "",
        "materials_shared": i.materials_shared or "",
        "samples_distributed": i.samples_distributed or "",
        "sentiment": i.sentiment or "",
        "outcomes": i.outcomes or "",
        "follow_up_actions": i.follow_up_actions or "",
    }