from sqlalchemy import Column, Integer, String, Text, ForeignKey, DateTime
from sqlalchemy.orm import declarative_base
import datetime as dt
from database import engine

Base = declarative_base()

class PageContent(Base):
    __tablename__ = "pages"
    id = Column(Integer, primary_key=True)
    artist = Column(String, index=True)
    title = Column(String)
    url = Column(String, unique=True)
    content = Column(Text)

class AIInterpretation(Base):
    __tablename__ = "interpretations"
    id = Column(Integer, primary_key=True)
    page_id = Column(Integer, ForeignKey("pages.id"))
    created_at = Column(DateTime, default=dt.datetime.utcnow)
    gpt_response = Column(Text)

Base.metadata.create_all(engine)