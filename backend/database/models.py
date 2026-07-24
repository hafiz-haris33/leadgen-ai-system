"""
SQLAlchemy models mirroring the Supabase Postgres schema.
Run database/supabase_schema.sql once in the Supabase SQL editor to create these
tables (SQLAlchemy here is used for reads/writes, not migrations).
"""
from datetime import datetime
from sqlalchemy import (
    Column, Integer, String, Boolean, Text, DateTime, Float, ForeignKey, JSON
)
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class Business(Base):
    __tablename__ = "businesses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String, nullable=False)
    niche = Column(String, index=True)               # e.g. "Dentist", "Restaurant"
    location = Column(String, index=True)             # e.g. "New York, NY"
    address = Column(String)
    phone = Column(String)
    website = Column(String)
    email = Column(String, index=True)
    has_website = Column(Boolean, default=False)
    is_email_sent = Column(Boolean, default=False, index=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    audit = relationship("WebsiteAudit", back_populates="business", uselist=False)
    drafts = relationship("EmailDraft", back_populates="business")
    responses = relationship("Response", back_populates="business")


class WebsiteAudit(Base):
    __tablename__ = "website_audits"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer, ForeignKey("businesses.id"), unique=True)
    load_time_seconds = Column(Float, nullable=True)
    is_mobile_responsive = Column(Boolean, nullable=True)
    has_booking_feature = Column(Boolean, nullable=True)
    broken_links_count = Column(Integer, default=0)
    loopholes = Column(JSON, default=list)             # list[str] of issues found
    audited_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="audit")


class EmailDraft(Base):
    __tablename__ = "email_drafts"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    subject = Column(String)
    body = Column(Text)
    qa_score = Column(Integer, nullable=True)
    qa_feedback = Column(Text, nullable=True)
    rewrite_count = Column(Integer, default=0)
    approved = Column(Boolean, default=False)
    sent = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="drafts")


class Response(Base):
    __tablename__ = "responses"

    id = Column(Integer, primary_key=True, autoincrement=True)
    business_id = Column(Integer, ForeignKey("businesses.id"))
    status = Column(String, default="Pending")  # Pending/Positive/Negative/Interested/Closed
    notes = Column(Text, nullable=True)
    updated_at = Column(DateTime, default=datetime.utcnow)

    business = relationship("Business", back_populates="responses")


class WeeklyReport(Base):
    __tablename__ = "weekly_reports"

    id = Column(Integer, primary_key=True, autoincrement=True)
    week_start = Column(DateTime)
    week_end = Column(DateTime)
    total_emails_sent = Column(Integer, default=0)
    niche_breakdown = Column(JSON, default=dict)     # {"Dentist": 12, "Restaurant": 8, ...}
    response_breakdown = Column(JSON, default=dict)  # {"Positive": 3, "Negative": 5, ...}
    ai_insight_summary = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
