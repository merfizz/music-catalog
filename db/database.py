from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from db.models import Base


class Database:
    def __init__(self, db_url: str = "sqlite:///music.db"):
        self.engine = create_engine(db_url, echo=False)
        self.session_factory = sessionmaker(bind=self.engine, expire_on_commit=False)

    def init_db(self) -> None:
        Base.metadata.create_all(self.engine)

    def get_session(self) -> Session:
        return self.session_factory()