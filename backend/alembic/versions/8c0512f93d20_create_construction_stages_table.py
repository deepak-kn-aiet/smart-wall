"""create_construction_stages_table

Revision ID: 8c0512f93d20
Revises: '7b9401f82c19'
Create Date: 2026-08-22 21:03:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '8c0512f93d20'
down_revision: Union[str, None] = '7b9401f82c19'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'construction_stages',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('project_id', sa.UUID(), nullable=False),
        sa.Column('stage', sa.Enum('PLANNING', 'SITE_PREPARATION', 'SURFACE_PRIMING', 'FIRST_COAT', 'SECOND_COAT', 'INSPECTION', 'COMPLETED', name='constructionstagetype'), nullable=False),
        sa.Column('sequence', sa.Integer(), nullable=False),
        sa.Column('status', sa.Enum('PENDING', 'IN_PROGRESS', 'COMPLETED', name='constructionstagestatus'), nullable=False),
        sa.Column('started_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('completed_at', sa.DateTime(timezone=True), nullable=True),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id', 'sequence', name='uq_project_stage_sequence'),
        sa.UniqueConstraint('project_id', 'stage', name='uq_project_stage_type')
    )
    op.create_index(op.f('ix_construction_stages_id'), 'construction_stages', ['id'], unique=False)
    op.create_index(op.f('ix_construction_stages_project_id'), 'construction_stages', ['project_id'], unique=False)
    op.create_index(op.f('ix_construction_stages_status'), 'construction_stages', ['status'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_construction_stages_status'), table_name='construction_stages')
    op.drop_index(op.f('ix_construction_stages_project_id'), table_name='construction_stages')
    op.drop_index(op.f('ix_construction_stages_id'), table_name='construction_stages')
    op.drop_table('construction_stages')
