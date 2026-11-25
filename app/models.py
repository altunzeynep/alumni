import hashlib
import os
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from pydantic import BaseModel, EmailStr
from typing import Optional
from app.database import Base


def hash_password(password: str) -> str:
    salt = os.urandom(16).hex()
    dk = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("utf-8"), 100_000)
    return f"{salt}${dk.hex()}"


def verify_password(plain_password: str, stored_hash: str) -> bool:
    try:
        salt, key_hex = stored_hash.split("$", 1)
        dk = hashlib.pbkdf2_hmac("sha256", plain_password.encode("utf-8"), salt.encode("utf-8"), 100_000)
        return dk.hex() == key_hex
    except ValueError:
        return False


# --- SQLAlchemy Modelleri ---

class Graduate(Base):
    __tablename__ = "graduates"

    id = Column(Integer, primary_key=True, index=True)
    full_name = Column(String, nullable=False)
    contact_email = Column(String, unique=True, index=True, nullable=False)
    password_hash = Column(String, nullable=True)
    role = Column(String, default="alumni", nullable=False)
    graduation_year = Column(Integer, nullable=True)
    department = Column(String, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    applications = relationship("Application", back_populates="graduate", cascade="all, delete-orphan")


class Announcement(Base):
    __tablename__ = "announcements"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)


class JobPosting(Base):
    __tablename__ = "job_postings"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String, nullable=False)
    company = Column(String, nullable=False)
    city = Column(String, nullable=True)
    description = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

    applications = relationship("Application", back_populates="job_posting", cascade="all, delete-orphan")


class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True, index=True)
    job_posting_id = Column(Integer, ForeignKey("job_postings.id"), nullable=False)
    graduate_id = Column(Integer, ForeignKey("graduates.id"), nullable=False)
    status = Column(String, default="Pending")
    created_at = Column(DateTime, default=datetime.utcnow)

    job_posting = relationship("JobPosting", back_populates="applications")
    graduate = relationship("Graduate", back_populates="applications")


# --- Pydantic Şemaları ---

class GraduateInput(BaseModel):
    full_name: str
    contact_email: EmailStr


class GraduateRegisterInput(BaseModel):
    full_name: str
    contact_email: EmailStr
    password: str
    graduation_year: Optional[int] = None
    department: Optional[str] = None


class GraduatePartialUpdate(BaseModel):
    full_name: Optional[str] = None
    contact_email: Optional[EmailStr] = None


class GraduateProfile(BaseModel):
    id: int
    full_name: str
    contact_email: str
    role: str
    graduation_year: Optional[int] = None
    department: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class AnnouncementInput(BaseModel):
    title: str
    content: str


class AnnouncementProfile(BaseModel):
    id: int
    title: str
    content: str
    created_at: datetime

    class Config:
        from_attributes = True


class JobPostingInput(BaseModel):
    title: str
    company: str
    city: Optional[str] = None
    description: Optional[str] = None


class JobPostingProfile(BaseModel):
    id: int
    title: str
    company: str
    city: Optional[str] = None
    description: Optional[str] = None
    created_at: datetime

    class Config:
        from_attributes = True


class ApplicationInput(BaseModel):
    job_posting_id: int
    graduate_id: int
    status: Optional[str] = "Pending"