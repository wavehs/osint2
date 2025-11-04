import enum
from sqlalchemy import create_engine, Column, Integer, String, ForeignKey, DateTime, Enum
from sqlalchemy.orm import relationship, sessionmaker, declarative_base
from datetime import datetime

DATABASE_URL = "sqlite:///investigation.db"

Base = declarative_base()

class EntityStatus(enum.Enum):
    QUEUED = "QUEUED"
    PROCESSING = "PROCESSING"
    DONE = "DONE"
    ERROR = "ERROR"

class Entity(Base):
    __tablename__ = 'entities'

    id = Column(Integer, primary_key=True, index=True)
    type = Column(String, nullable=False)  # e.g., 'Domain', 'IPAddress'
    value = Column(String, nullable=False, unique=True)
    status = Column(Enum(EntityStatus), default=EntityStatus.QUEUED, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationship to see which transforms an entity was the source for
    source_for = relationship("TransformResult", back_populates="source_entity", foreign_keys="[TransformResult.source_entity_id]")

class Transform(Base):
    __tablename__ = 'transforms'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False) # e.g., 'NmapTransform'
    results = relationship("TransformResult", back_populates="transform")

class TransformResult(Base):
    __tablename__ = 'transform_results'

    id = Column(Integer, primary_key=True)
    source_entity_id = Column(Integer, ForeignKey('entities.id'), nullable=False)
    transform_id = Column(Integer, ForeignKey('transforms.id'), nullable=False)
    new_entity_id = Column(Integer, ForeignKey('entities.id'), nullable=True) # Can be null if transform yields data, not a new entity
    raw_output = Column(String, nullable=True) # Storing raw tool output for debugging
    created_at = Column(DateTime, default=datetime.utcnow)

    source_entity = relationship("Entity", back_populates="source_for", foreign_keys=[source_entity_id])
    new_entity = relationship("Entity", foreign_keys=[new_entity_id])
    transform = relationship("Transform", back_populates="results")


# --- Database Setup ---
engine = create_engine(DATABASE_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def init_db():
    """Initializes the database and creates tables."""
    Base.metadata.create_all(bind=engine)

if __name__ == "__main__":
    print("Initializing database...")
    init_db()
    print("Database initialized.")