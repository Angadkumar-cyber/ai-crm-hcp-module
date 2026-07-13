"""Run once to fill the hcps table with sample doctors."""
from app.database import SessionLocal
from app.models import HCP

doctors = [
    HCP(name="Dr. Smith", specialty="Cardiology", hospital="City Heart Institute",
        city="Mumbai", email="dr.smith@cityheart.com", phone="+91-98200-11111"),
    HCP(name="Dr. John", specialty="Oncology", hospital="Hope Cancer Center",
        city="Delhi", email="dr.john@hopecc.com", phone="+91-98100-22222"),
    HCP(name="Dr. Sharma", specialty="General Medicine", hospital="Apollo Clinic",
        city="Chandigarh", email="dr.sharma@apollo.com", phone="+91-98700-33333"),
    HCP(name="Dr. Mehta", specialty="Diabetology", hospital="Sugar Care Clinic",
        city="Ahmedabad", email="dr.mehta@sugarcare.com", phone="+91-98500-44444"),
    HCP(name="Dr. Patel", specialty="Neurology", hospital="Brain & Spine Center",
        city="Pune", email="dr.patel@bscenter.com", phone="+91-98300-55555"),
]

db = SessionLocal()
if db.query(HCP).count() == 0:      # only insert if table is empty
    db.add_all(doctors)
    db.commit()
    print(f"SEEDED {len(doctors)} DOCTORS!")
else:
    print("Doctors already exist, skipping.")
db.close()