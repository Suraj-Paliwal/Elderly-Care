"""Seed database with demo nurse."""
from sqlmodel import Session, select
from api.database import init_db, engine
from api.models import Nurse
from api.auth import get_password_hash


def main():
    init_db()
    with Session(engine) as session:
        nurse = session.exec(select(Nurse).where(Nurse.email == "nurse@example.com")).first()
        if not nurse:
            nurse = Nurse(name="Demo Nurse", email="nurse@example.com", role="admin", password_hash=get_password_hash("pass"))
            session.add(nurse)
            session.commit()
            print("Seeded nurse with email nurse@example.com and password pass")


if __name__ == "__main__":
    main()
