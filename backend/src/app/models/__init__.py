"""
Database Models for Telemedicine Platform

This module defines all SQLAlchemy ORM models that represent the database schema.
Models include User, Doctor, Patient, Appointment, Availability, Notification.

Key Concepts:
- User: Account for both doctors and patients (distinguished by role)
- Doctor: Extends User with medical credentials and consultation info
- Patient: Extends User with medical history info
- Appointment: Booking between a doctor and patient at a specific time
- DoctorAvailability: Time slots when doctor is available for appointments
- Notification: Messages sent to users (email/SMS/push)

Database Schema:
users (email, role, password)
├── doctors (specialty, license, clinic)
├── patients (DOB, medical_notes)
└── notifications

doctors
└── doctor_availability (slots when available)
└── appointments (bookings with patients)
"""
import enum
from datetime import datetime
from sqlalchemy import (
    Column,
    Integer,
    String,
    Boolean,
    DateTime,
    ForeignKey,
    Text,
    Enum,
    JSON,
    UniqueConstraint,
    Index,
)
from sqlalchemy.orm import relationship
from app.core.database import Base


class UserRole(str, enum.Enum):
    """
    User role enumeration.
    Determines what features and endpoints user can access.
    
    PATIENT: Can search doctors, book appointments, join video calls
    DOCTOR: Can manage availability, see appointments, join video calls
    ADMIN: Full system access (future use)
    """
    PATIENT = "patient"
    DOCTOR = "doctor"
    ADMIN = "admin"


class AppointmentStatus(str, enum.Enum):
    """
    Appointment lifecycle status.
    
    BOOKED: Patient just booked, not yet confirmed
    CONFIRMED: Patient confirmed attendance
    COMPLETED: Appointment finished
    CANCELLED: Appointment was cancelled
    NO_SHOW: Patient didn't show up
    """
    BOOKED = "booked"
    CONFIRMED = "confirmed"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    NO_SHOW = "no_show"


class NotificationChannel(str, enum.Enum):
    """How notification is delivered."""
    EMAIL = "email"
    SMS = "sms"
    PUSH = "push"


class NotificationStatus(str, enum.Enum):
    """Notification delivery status."""
    QUEUED = "queued"      # Waiting to be sent
    SENT = "sent"          # Successfully sent
    FAILED = "failed"      # Failed to send


class User(Base):
    """
    User Model - Base user account for both doctors and patients.
    
    Doctors and patients register as users with different roles.
    Each user has either a Doctor profile OR a Patient profile (not both).
    
    Attributes:
        id: Primary key
        email: Unique email address, used for login
        role: PATIENT or DOCTOR (determines which profile they have)
        password_hash: Hashed password (never store plain text!)
        is_active: Can be deactivated without deletion
        created_at/updated_at: Audit timestamps
    """
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(255), nullable=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    phone = Column(String(20), nullable=True)
    role = Column(Enum(UserRole), nullable=False, default=UserRole.PATIENT)
    password_hash = Column(String(255), nullable=False)
    timezone = Column(String(50), default="UTC")
    preferences = Column(JSON, default=dict)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    doctor_profile = relationship("Doctor", back_populates="user", uselist=False)
    patient_profile = relationship("Patient", back_populates="user", uselist=False)
    notifications = relationship("Notification", back_populates="user")


class Doctor(Base):
    """Doctor profile model."""
    __tablename__ = "doctors"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    specialty = Column(String(100), nullable=False, index=True)
    clinic_name = Column(String(255), nullable=True)
    city = Column(String(100), nullable=False, index=True)
    license_no = Column(String(100), unique=True, nullable=False)
    telemedicine_enabled = Column(Boolean, default=True)
    video_provider = Column(String(20), default="twilio")  # 'twilio' or 'agora'
    bio = Column(Text, nullable=True)
    consultation_fee = Column(Integer, default=0)  # in cents
    years_of_experience = Column(Integer, default=0, index=True)
    rating = Column(Integer, default=0, index=True)  # 0-5 scale
    total_reviews = Column(Integer, default=0)
    latitude = Column(Integer, nullable=True)
    longitude = Column(Integer, nullable=True)
    address = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="doctor_profile")
    availability_slots = relationship("DoctorAvailability", back_populates="doctor")
    appointments = relationship("Appointment", back_populates="doctor")
    
    # Indexes
    __table_args__ = (
        Index('idx_doctor_specialty_city', 'specialty', 'city'),
    )


class Patient(Base):
    """Patient profile model."""
    __tablename__ = "patients"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, unique=True)
    date_of_birth = Column(DateTime, nullable=True)
    gender = Column(String(20), nullable=True)
    insurance_provider = Column(String(100), nullable=True)
    medical_notes = Column(Text, nullable=True)
    emergency_contact = Column(String(20), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="patient_profile")
    appointments = relationship("Appointment", back_populates="patient")


class DoctorAvailability(Base):
    """Doctor availability slots model."""
    __tablename__ = "doctor_availability"
    
    id = Column(Integer, primary_key=True, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False)
    is_blocked = Column(Boolean, default=False)
    recurrence_rule = Column(Text, nullable=True)  # iCalendar RRULE format
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    doctor = relationship("Doctor", back_populates="availability_slots")
    
    # Indexes
    __table_args__ = (
        Index('idx_availability_doctor_time', 'doctor_id', 'start_time', 'end_time'),
    )


class Appointment(Base):
    """Appointment model."""
    __tablename__ = "appointments"
    
    id = Column(Integer, primary_key=True, index=True)
    patient_id = Column(Integer, ForeignKey("patients.id"), nullable=False, index=True)
    doctor_id = Column(Integer, ForeignKey("doctors.id"), nullable=False, index=True)
    start_time = Column(DateTime, nullable=False, index=True)
    end_time = Column(DateTime, nullable=False)
    status = Column(
        Enum(AppointmentStatus),
        nullable=False,
        default=AppointmentStatus.BOOKED,
        index=True
    )
    video_room_id = Column(String(255), nullable=True)
    recording_url = Column(String(500), nullable=True)
    reminder_sent = Column(Boolean, default=False)
    confirmed_by_patient = Column(Boolean, default=False)
    notes = Column(Text, nullable=True)
    cancellation_reason = Column(Text, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    patient = relationship("Patient", back_populates="appointments")
    doctor = relationship("Doctor", back_populates="appointments")
    notifications = relationship("Notification", back_populates="appointment")
    
    # Unique constraint to prevent double booking
    __table_args__ = (
        UniqueConstraint('doctor_id', 'start_time', name='uix_doctor_start_time'),
        Index('idx_appointment_doctor_time', 'doctor_id', 'start_time'),
        Index('idx_appointment_patient_time', 'patient_id', 'start_time'),
    )


class Notification(Base):
    """Notification model."""
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    appointment_id = Column(Integer, ForeignKey("appointments.id"), nullable=True, index=True)
    channel = Column(Enum(NotificationChannel), nullable=False)
    status = Column(
        Enum(NotificationStatus),
        nullable=False,
        default=NotificationStatus.QUEUED
    )
    message_template = Column(String(50), nullable=False)
    message_data = Column(JSON, default=dict)
    error_message = Column(Text, nullable=True)
    sent_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Relationships
    user = relationship("User", back_populates="notifications")
    appointment = relationship("Appointment", back_populates="notifications")
    
    # Indexes
    __table_args__ = (
        Index('idx_notification_user_status', 'user_id', 'status'),
        Index('idx_notification_appointment', 'appointment_id'),
    )
