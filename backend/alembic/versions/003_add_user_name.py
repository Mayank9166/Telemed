"""add user name

Revision ID: 003
Revises: 002
Create Date: 2025-12-31 14:30:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '003'
down_revision = '002'
branch_labels = None
depends_on = None


def upgrade():
    # Add name column to users table
    op.add_column('users', sa.Column('name', sa.String(255), nullable=True))


def downgrade():
    # Remove name column from users table
    op.drop_column('users', 'name')
