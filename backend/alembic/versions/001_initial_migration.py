"""Initial migration - create all tables

Revision ID: 001
Revises: 
Create Date: 2024-01-01 00:00:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '001'
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    # SQLite doesn't support CREATE TYPE, so we use String columns with constraints
    
    # Users table
    op.create_table(
        'users',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('email', sa.String(255), nullable=False),
        sa.Column('phone', sa.String(20), nullable=True),
        sa.Column('role', sa.String(20), nullable=False),
        sa.Column('password_hash', sa.String(255), nullable=False),
        sa.Column('timezone', sa.String(50), default='UTC'),
        sa.Column('preferences', sa.JSON(), default={}),
        sa.Column('is_active', sa.Boolean(), default=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_users_email', 'users', ['email'], unique=True)
    op.create_index('ix_users_id', 'users', ['id'])
    
    # Doctors table
    op.create_table(
        'doctors',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('specialty', sa.String(100), nullable=False),
        sa.Column('clinic_name', sa.String(255), nullable=True),
        sa.Column('city', sa.String(100), nullable=False),
        sa.Column('license_no', sa.String(100), nullable=False),
        sa.Column('telemedicine_enabled', sa.Boolean(), default=True),
        sa.Column('video_provider', sa.String(20), default='twilio'),
        sa.Column('bio', sa.Text(), nullable=True),
        sa.Column('consultation_fee', sa.Integer(), default=0),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id'),
        sa.UniqueConstraint('license_no')
    )
    op.create_index('ix_doctors_id', 'doctors', ['id'])
    op.create_index('ix_doctors_specialty', 'doctors', ['specialty'])
    op.create_index('ix_doctors_city', 'doctors', ['city'])
    op.create_index('idx_doctor_specialty_city', 'doctors', ['specialty', 'city'])
    
    # Patients table
    op.create_table(
        'patients',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('date_of_birth', sa.DateTime(), nullable=True),
        sa.Column('gender', sa.String(20), nullable=True),
        sa.Column('insurance_provider', sa.String(100), nullable=True),
        sa.Column('medical_notes', sa.Text(), nullable=True),
        sa.Column('emergency_contact', sa.String(20), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('user_id')
    )
    op.create_index('ix_patients_id', 'patients', ['id'])
    
    # Doctor Availability table
    op.create_table(
        'doctor_availability',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('doctor_id', sa.Integer(), nullable=False),
        sa.Column('start_time', sa.DateTime(), nullable=False),
        sa.Column('end_time', sa.DateTime(), nullable=False),
        sa.Column('is_blocked', sa.Boolean(), default=False),
        sa.Column('recurrence_rule', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctors.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_doctor_availability_id', 'doctor_availability', ['id'])
    op.create_index('ix_doctor_availability_doctor_id', 'doctor_availability', ['doctor_id'])
    op.create_index('ix_doctor_availability_start_time', 'doctor_availability', ['start_time'])
    op.create_index('idx_availability_doctor_time', 'doctor_availability', ['doctor_id', 'start_time', 'end_time'])
    
    # Appointments table
    op.create_table(
        'appointments',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('patient_id', sa.Integer(), nullable=False),
        sa.Column('doctor_id', sa.Integer(), nullable=False),
        sa.Column('start_time', sa.DateTime(), nullable=False),
        sa.Column('end_time', sa.DateTime(), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('video_room_id', sa.String(255), nullable=True),
        sa.Column('recording_url', sa.String(500), nullable=True),
        sa.Column('reminder_sent', sa.Boolean(), default=False),
        sa.Column('confirmed_by_patient', sa.Boolean(), default=False),
        sa.Column('notes', sa.Text(), nullable=True),
        sa.Column('cancellation_reason', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.Column('updated_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.ForeignKeyConstraint(['patient_id'], ['patients.id']),
        sa.ForeignKeyConstraint(['doctor_id'], ['doctors.id']),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('doctor_id', 'start_time', name='uix_doctor_start_time')
    )
    op.create_index('ix_appointments_id', 'appointments', ['id'])
    op.create_index('ix_appointments_patient_id', 'appointments', ['patient_id'])
    op.create_index('ix_appointments_doctor_id', 'appointments', ['doctor_id'])
    op.create_index('ix_appointments_start_time', 'appointments', ['start_time'])
    op.create_index('ix_appointments_status', 'appointments', ['status'])
    op.create_index('idx_appointment_doctor_time', 'appointments', ['doctor_id', 'start_time'])
    op.create_index('idx_appointment_patient_time', 'appointments', ['patient_id', 'start_time'])
    
    # Notifications table
    op.create_table(
        'notifications',
        sa.Column('id', sa.Integer(), nullable=False),
        sa.Column('user_id', sa.Integer(), nullable=False),
        sa.Column('appointment_id', sa.Integer(), nullable=True),
        sa.Column('channel', sa.String(20), nullable=False),
        sa.Column('status', sa.String(20), nullable=False),
        sa.Column('message_template', sa.String(50), nullable=False),
        sa.Column('message_data', sa.JSON(), default={}),
        sa.Column('error_message', sa.Text(), nullable=True),
        sa.Column('sent_at', sa.DateTime(), nullable=True),
        sa.Column('created_at', sa.DateTime(), server_default=sa.text("(datetime('now'))")),
        sa.ForeignKeyConstraint(['user_id'], ['users.id']),
        sa.ForeignKeyConstraint(['appointment_id'], ['appointments.id']),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index('ix_notifications_id', 'notifications', ['id'])
    op.create_index('ix_notifications_user_id', 'notifications', ['user_id'])
    op.create_index('ix_notifications_appointment_id', 'notifications', ['appointment_id'])
    op.create_index('idx_notification_user_status', 'notifications', ['user_id', 'status'])
    op.create_index('idx_notification_appointment', 'notifications', ['appointment_id'])


def downgrade() -> None:
    op.drop_table('notifications')
    op.drop_table('appointments')
    op.drop_table('doctor_availability')
    op.drop_table('patients')
    op.drop_table('doctors')
    op.drop_table('users')
