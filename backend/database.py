from sqlmodel import SQLModel, create_engine, Session, select
from .models import User

sqlite_file_name = "database.db"
sqlite_url = f"sqlite:///{sqlite_file_name}"

engine = create_engine(sqlite_url, echo=False)

# create database and tables
def create_db_and_tables():
    SQLModel.metadata.create_all(engine)

# seed data
def seed_data():
    with Session(engine) as session:
        users = session.exec(select(User)).all()
        if not users:
            # Seed users on startup - including the official admin used by the agent
            session.add(User(email="admin@company.com", role="admin", status="active", password="admin123"))
            session.add(User(email="alice@company.com", role="admin", status="active", password="password123"))
            session.add(User(email="bob@company.com", role="user", status="active", password="password123"))
            session.add(User(email="carol@company.com", role="viewer", status="inactive", password="password123"))
            session.commit()

def get_session():
    with Session(engine) as session:
        yield session
