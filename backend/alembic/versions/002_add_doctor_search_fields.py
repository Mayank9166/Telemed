"""add doctor search fields

Revision ID: 002
Revises: 001
Create Date: 2025-12-31 12:00:00.000000

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = '002'
down_revision = '001'
branch_labels = None
depends_on = None


def upgrade() -> None:
    # Add new columns to doctors table
    op.add_column('doctors', sa.Column('years_of_experience', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('doctors', sa.Column('rating', sa.Float(), nullable=True, server_default='0.0'))
    op.add_column('doctors', sa.Column('total_reviews', sa.Integer(), nullable=True, server_default='0'))
    op.add_column('doctors', sa.Column('latitude', sa.Float(), nullable=True))
    op.add_column('doctors', sa.Column('longitude', sa.Float(), nullable=True))
    op.add_column('doctors', sa.Column('address', sa.String(), nullable=True))


def downgrade() -> None:
    # Remove columns
    op.drop_column('doctors', 'address')
    op.drop_column('doctors', 'longitude')
    op.drop_column('doctors', 'latitude')
    op.drop_column('doctors', 'total_reviews')
    op.drop_column('doctors', 'rating')
    op.drop_column('doctors', 'years_of_experience')
