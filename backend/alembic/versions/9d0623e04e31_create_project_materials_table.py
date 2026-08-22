"""create_project_materials_table

Revision ID: 9d0623e04e31
Revises: '8c0512f93d20'
Create Date: 2026-08-22 21:38:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '9d0623e04e31'
down_revision: Union[str, None] = '8c0512f93d20'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        'project_materials',
        sa.Column('id', sa.UUID(), nullable=False),
        sa.Column('project_id', sa.UUID(), nullable=False),
        sa.Column('material_id', sa.UUID(), nullable=False),
        sa.Column('delivered_quantity', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('consumed_quantity', sa.Float(), nullable=False, server_default='0.0'),
        sa.Column('created_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.Column('updated_at', sa.DateTime(timezone=True), server_default=sa.text('now()'), nullable=False),
        sa.ForeignKeyConstraint(['material_id'], ['materials.id'], ondelete='RESTRICT'),
        sa.ForeignKeyConstraint(['project_id'], ['projects.id'], ondelete='CASCADE'),
        sa.PrimaryKeyConstraint('id'),
        sa.UniqueConstraint('project_id', 'material_id', name='uq_project_material')
    )
    op.create_index(op.f('ix_project_materials_id'), 'project_materials', ['id'], unique=False)
    op.create_index(op.f('ix_project_materials_material_id'), 'project_materials', ['material_id'], unique=False)
    op.create_index(op.f('ix_project_materials_project_id'), 'project_materials', ['project_id'], unique=False)


def downgrade() -> None:
    op.drop_index(op.f('ix_project_materials_project_id'), table_name='project_materials')
    op.drop_index(op.f('ix_project_materials_material_id'), table_name='project_materials')
    op.drop_index(op.f('ix_project_materials_id'), table_name='project_materials')
    op.drop_table('project_materials')
