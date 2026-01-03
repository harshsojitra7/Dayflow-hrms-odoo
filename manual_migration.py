"""Add login_id and needs_password_change to User model

Revision ID: add_login_id
Revises: 
Create Date: 2026-01-03

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'add_login_id'
down_revision = None
branch_labels = None
depends_on = None


def upgrade():
    # Add new columns to user table
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.add_column(sa.Column('login_id', sa.String(length=20), nullable=True))
        batch_op.add_column(sa.Column('needs_password_change', sa.Boolean(), nullable=True))
        batch_op.create_index(batch_op.f('ix_user_login_id'), ['login_id'], unique=True)

    # Set default value for existing rows
    op.execute("UPDATE user SET needs_password_change = 0 WHERE needs_password_change IS NULL")
    
    # For existing users, set login_id based on email (temporary, admin should update)
    op.execute("""
        UPDATE user 
        SET login_id = 'ADMIN001' 
        WHERE email = 'admin@dayflow.com' AND login_id IS NULL
    """)
    
    op.execute("""
        UPDATE user 
        SET login_id = 'OJDO20260001' 
        WHERE email = 'employee@dayflow.com' AND login_id IS NULL
    """)


def downgrade():
    with op.batch_alter_table('user', schema=None) as batch_op:
        batch_op.drop_index(batch_op.f('ix_user_login_id'))
        batch_op.drop_column('needs_password_change')
        batch_op.drop_column('login_id')
