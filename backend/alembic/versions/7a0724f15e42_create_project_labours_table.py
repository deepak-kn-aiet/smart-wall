"""create_project_labours_table

Revision ID: 7a0724f15e42
Revises: '9d0623e04e31'
Create Date: 2026-08-22 21:49:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '7a0724f15e42'
down_revision: Union[str, None] = '9d0623e04e31'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'project_labours',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('project_id', sa.UUID(), nullable=False),
        sa.Column('labour_role_id', sa.UUID(), nullable=False),
        sa.Column('work_type_id', sa.UUID(), nullable=False),
        sa.Column('labour_rate_id', sa.UUID(), nullable=False),
        sa.Column('planned_quantity', sa.Float(), nullable=False, server_default='1.0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['labour_rate_id'], ['labour_rates.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['labour_role_id'], ['labour_roles.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['work_type_id'], ['labour_work_types.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id', 'labour_role_id', 'work_type_id', 'labour_rate_id', name='uq_project_labour')
    )
    op.create_index(op.f('ix_project_labours_id'), 'project_labours', ['id'], unique=False)
    op.create_index(op.f('ix_project_labours_labour_rate_id'), 'project_labours', ['labour_rate_id'], unique=False)
    op.create_index(op.f('ix_project_labours_labour_role_id'), 'project_labours', ['labour_role_id'], unique=False)
    op.create_index(op.f('ix_project_labours_project_id'), 'project_labours', ['project_id'], unique=False)
    op.create_index(op.f('ix_project_labours_work_type_id'), 'project_labours', ['work_type_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_project_labours_work_type_id'), table_name='project_labours')
    op.drop_index(op.f('ix_project_labours_project_id'), table_name='project_labours')
    op.drop_index(op.f('ix_project_labours_labour_role_id'), table_name='project_labours')
    op.drop_index(op.f('ix_project_labours_labour_rate_id'), table_name='project_labours')
    op.drop_index(op.f('ix_project_labours_id'), table_name='project_labours')
    op.drop_table('project_labours')
