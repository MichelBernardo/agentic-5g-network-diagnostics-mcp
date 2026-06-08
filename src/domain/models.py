from sqlalchemy import Column, Integer, String, Text, DateTime, JSON
from sqlalchemy.orm import declarative_base
from pgvector.sqlalchemy import Vector
from datetime import datetime


Base = declarative_base()


class TelemetryLog(Base):
    __tablename__ = 'telemetry_logs'
    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=datetime.utcnow)
    component = Column(String(100), nullable=False)
    message = Column(Text, nullable=False)
    metrics = Column(JSON)


class Policy(Base):
    __tablename__ = 'policies'
    id = Column(Integer, primary_key=True, index=True)
    equipment_name = Column(String(100), nullable=False)
    section_title = Column(String(150))
    content = Column(Text, nullable=False)
    embedding = Column(Vector(1024))