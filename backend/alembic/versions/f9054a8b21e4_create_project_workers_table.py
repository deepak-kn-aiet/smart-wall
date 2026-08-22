"""create_project_workers_table

Revision ID: f9054a8b21e4
Revises: e8194f2b10a3
Create Date: 2026-08-22 22:18:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'f9054a8b21e4'
down_revision: Union[str, None] = 'e8194f2b10a3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'project_workers',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('project_id', sa.UUID(), nullable=False),
        sa.Column('labour_role_id', sa.UUID(), nullable=False),
        sa.Column('name', sa.String(length=255), nullable=False),
        sa.Column('phone', sa.String(length=30), nullable=False),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.ForeignKeyConstraint(['labour_role_id'], ['labour_roles.id'], ondelete='RESTRICT'),
        sa.PrimaryKeyConstraint('id')
    )
    op.create_index(op.f('ix_project_workers_id'), 'project_workers', ['id'], unique=False)
    op.create_index(op.f('ix_project_workers_project_id'), 'project_workers', ['project_id'], unique=False)
    op.create_index(op.f('ix_project_workers_labour_role_id'), 'project_workers', ['labour_role_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_project_workers_labour_role_id'), table_name='project_workers')
    op.drop_index(op.f('ix_project_workers_project_id'), table_name='project_workers')
    op.drop_index(op.f('ix_project_workers_id'), table_name='project_workers')
    op.drop_table('project_workers')
