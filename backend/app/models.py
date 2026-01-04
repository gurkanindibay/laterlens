from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, Enum, Float
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from pgvector.sqlalchemy import Vector
import enum
from .database import Base

class SourceType(str, enum.Enum):
    YOUTUBE = "youtube"
    MEDIUM = "medium"
    SUBSTACK = "substack"

class ItemStatus(str, enum.Enum):
    PENDING = "pending"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"

class SummaryType(str, enum.Enum):
    SHORT = "short"
    MEDIUM = "medium"
    LONG = "long"

class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    items = relationship("Item", back_populates="user")

class Item(Base):
    __tablename__ = "items"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"))
    source_type = Column(Enum(SourceType), nullable=False)
    source_url = Column(String, nullable=False)
    source_id = Column(String, nullable=True) # External ID like YouTube Video ID
    title = Column(String, nullable=True)
    duration = Column(Integer, nullable=True) # In seconds
    author = Column(String, nullable=True)
    
    # Path to stored raw content (audio file path or HTML file path)
    content_path = Column(String, nullable=True)
    
    # Full transcript or text content
    transcript = Column(Text, nullable=True)

    status = Column(Enum(ItemStatus), default=ItemStatus.PENDING)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

    user = relationship("User", back_populates="items")
    summaries = relationship("Summary", back_populates="item")
    chunks = relationship("Chunk", back_populates="item")

class Summary(Base):
    __tablename__ = "summaries"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"))
    summary_type = Column(Enum(SummaryType), nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

    item = relationship("Item", back_populates="summaries")

class Chunk(Base):
    __tablename__ = "chunks"

    id = Column(Integer, primary_key=True, index=True)
    item_id = Column(Integer, ForeignKey("items.id"))
    content = Column(Text, nullable=False)
    
    # For video/audio
    start_time = Column(Float, nullable=True)
    end_time = Column(Float, nullable=True)
    
    # Embedding vector (assuming 1536 dimensions for OpenAI text-embedding-3-small)
    embedding = Column(Vector(1536))

    item = relationship("Item", back_populates="chunks")
