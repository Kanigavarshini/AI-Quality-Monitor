from pathlib import Path

from sqlalchemy import Boolean, Column, Float, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

BASE_DIR = Path(__file__).resolve().parent.parent
DATABASE_PATH = BASE_DIR / "data" / "ai_quality_monitor.db"
DATABASE_URL = f"sqlite:///{DATABASE_PATH}"

engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class AIRequest(Base):
    __tablename__ = "ai_requests"

    id = Column(Integer, primary_key=True, index=True)
    request_id = Column(String, unique=True, index=True)
    timestamp = Column(String)
    model = Column(String)
    user_prompt = Column(String)
    response = Column(String)
    latency_ms = Column(Integer, default=0)
    input_tokens = Column(Integer, default=0)
    output_tokens = Column(Integer, default=0)
    total_tokens = Column(Integer, default=0)
    cost = Column(Float, default=0.0)

    # evaluation scores (filled by evaluator)
    quality_score = Column(Float, default=0.0)
    relevance = Column(Float, default=0.0)
    correctness = Column(Float, default=0.0)
    faithfulness = Column(Float, default=0.0)
    hallucination = Column(Float, default=0.0)

    success = Column(Boolean, default=True)
    status = Column(String, default="success")


def create_tables():
    Base.metadata.create_all(bind=engine)


if __name__ == "__main__":
    create_tables()
    print("Database created successfully.")
    print(f"Database location: {DATABASE_PATH}")