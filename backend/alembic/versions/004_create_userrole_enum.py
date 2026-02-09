"""Create UserRole enum type for PostgreSQL

Revision ID: 004
Revises: 003
Create Date: 2026-02-02 15:30:00.000000

"""
from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = '004'
down_revision = '003'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Create the enum type
    userrole_enum = postgresql.ENUM('PATIENT', 'DOCTOR', 'ADMIN', name='userrole')
    userrole_enum.create(op.get_bind(), checkfirst=True)
    
    # Alter the role column to use the enum type with USING clause
    op.execute('ALTER TABLE users ALTER COLUMN role TYPE userrole USING role::userrole')


def downgrade() -> None:
    # Change back to String
    op.alter_column('users', 'role',
               existing_type=postgresql.ENUM('PATIENT', 'DOCTOR', 'ADMIN', name='userrole'),
               type_=sa.String(20),
               existing_nullable=False)
    
    # Drop the enum
    op.execute('DROP TYPE userrole')
